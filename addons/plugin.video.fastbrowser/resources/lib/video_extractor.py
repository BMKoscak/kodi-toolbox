# -*- coding: utf-8 -*-
"""HTML5/HLS/DASH video extractor, platform handoff, DRM detector, and reader view."""

import html
from html.parser import HTMLParser
import json
import re
import shutil
import urllib.error
import urllib.parse
import urllib.request


USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)

STREAM_EXTS = (".mp4", ".m4v", ".webm", ".mkv", ".ogv", ".mov", ".m3u8", ".mpd")
DIRECT_MIME_PREFIXES = ("video/", "audio/", "application/vnd.apple.mpegurl", "application/x-mpegurl", "application/dash+xml")
INLINE_STREAM_RE = re.compile(r'https?://[^\s"\'<>\\]+\.(?:m3u8|mpd|mp4|webm|mkv)(?:\?[^\s"\'<>\\]*)?', re.I)

DRM_HOST_MARKERS = (
    "netflix.com",
    "primevideo.com",
    "amazon.com/gp/video",
    "disneyplus.com",
    "max.com",
    "hbomax.com",
    "hulu.com",
    "tv.apple.com",
    "peacocktv.com",
    "paramountplus.com",
)
DRM_HTML_MARKERS = ("com.widevine.alpha", "requestmediakeysystemaccess", "encrypted-media", "fairplay")


def _is_html_file_page(url: str) -> bool:
    """Return True for MediaWiki/Wikimedia HTML file pages like /wiki/File:Clip.webm."""
    path = urllib.parse.urlparse(url).path.lower()
    return "/wiki/file:" in path or "/wiki/image:" in path


def _stream_kind(url: str) -> str:
    path = urllib.parse.urlparse(url).path.lower()
    if path.endswith(".m3u8"):
        return "HLS"
    if path.endswith(".mpd"):
        return "DASH"
    for ext in (".mp4", ".webm", ".mkv", ".mov", ".m4v", ".ogv"):
        if path.endswith(ext):
            return ext[1:].upper()
    return "STREAM"


def build_kodi_stream_url(stream_url: str, referer: str = "") -> str:
    """Attach Kodi VideoPlayer HTTP headers cleanly."""
    base = stream_url.split("|", 1)[0]
    params = [("User-Agent", USER_AGENT)]
    if referer:
        params.append(("Referer", referer))
    return base + "|" + urllib.parse.urlencode(params)


def detect_platform_handoff(url: str) -> dict:
    """Detect YouTube, Vimeo, Dailymotion, Twitch, or Internet Archive links."""
    parsed = urllib.parse.urlparse(url)
    host = parsed.netloc.lower()
    path = parsed.path

    # YouTube
    if any(d in host for d in ("youtube.com", "youtube-nocookie.com", "youtu.be")):
        m = re.search(r"(?:v=|youtu\.be/|/embed/|/shorts/)([A-Za-z0-9_-]{11})", url)
        if m:
            vid = m.group(1)
            return {
                "platform": "YOUTUBE",
                "title": f"YouTube Video ({vid})",
                "source_url": url,
                "plugin_url": f"plugin://plugin.video.youtube/play/?video_id={vid}",
                "addon_id": "plugin.video.youtube",
            }

    # Vimeo
    if "vimeo.com" in host:
        m = re.search(r"/(?:video/)?(\d{6,12})", path)
        if m:
            vid = m.group(1)
            return {
                "platform": "VIMEO",
                "title": f"Vimeo Video ({vid})",
                "source_url": url,
                "plugin_url": f"plugin://plugin.video.vimeo/play/?video_id={vid}",
                "addon_id": "plugin.video.vimeo",
            }

    # Dailymotion
    if "dailymotion.com" in host or "dai.ly" in host:
        m = re.search(r"(?:/video/|dai\.ly/)([A-Za-z0-9]+)", url)
        if m:
            vid = m.group(1)
            return {
                "platform": "DAILYMOTION",
                "title": f"Dailymotion ({vid})",
                "source_url": url,
                "plugin_url": f"plugin://plugin.video.dailymotion_com/?mode=playVideo&url={vid}",
                "addon_id": "plugin.video.dailymotion_com",
            }

    # Twitch
    if "twitch.tv" in host:
        parts = [p for p in path.split("/") if p]
        if parts:
            if parts[0] == "videos" and len(parts) > 1:
                return {
                    "platform": "TWITCH",
                    "title": f"Twitch VOD ({parts[1]})",
                    "source_url": url,
                    "plugin_url": f"plugin://plugin.video.twitch/?mode=play&video_id={parts[1]}",
                    "addon_id": "plugin.video.twitch",
                }
            return {
                "platform": "TWITCH",
                "title": f"Twitch Channel ({parts[0]})",
                "source_url": url,
                "plugin_url": f"plugin://plugin.video.twitch/?mode=play&channel_name={parts[0]}",
                "addon_id": "plugin.video.twitch",
            }

    # Internet Archive item page
    if "archive.org" in host and "/details/" in path:
        ident = path.split("/details/", 1)[1].split("/", 1)[0]
        if ident:
            return {
                "platform": "ARCHIVE",
                "title": f"Internet Archive: {ident}",
                "source_url": url,
                "identifier": ident,
                "addon_id": "",
            }

    return {}


class _PageHTMLParser(HTMLParser):
    def __init__(self, base_url: str):
        super().__init__()
        self.base_url = base_url
        self.title = ""
        self.raw_streams = []
        self.embeds = []
        self.links = []
        self.json_ld_blocks = []
        self.reader_chunks = []

        self._in_title = False
        self._in_json_ld = False
        self._skip_depth = 0
        self._in_reader_tag = False
        self._in_link = False
        self._cur_href = ""
        self._cur_link_text = []
        self._cur_json_ld = []

    def handle_starttag(self, tag, attrs):
        t = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}

        if t in ("script", "style", "noscript", "nav", "footer", "aside"):
            if t == "script" and attr_map.get("type", "").lower() == "application/ld+json":
                self._in_json_ld = True
                self._cur_json_ld = []
            self._skip_depth += 1
            return

        if t == "title":
            self._in_title = True

        if t in ("video", "source"):
            src = attr_map.get("src") or attr_map.get("data-src")
            if src:
                self.raw_streams.append(urllib.parse.urljoin(self.base_url, src))

        if t == "iframe":
            src = attr_map.get("src") or attr_map.get("data-src")
            if src:
                self.embeds.append(urllib.parse.urljoin(self.base_url, src))

        if t == "meta":
            prop = (attr_map.get("property") or attr_map.get("name") or "").lower()
            if prop in ("og:video", "og:video:url", "og:video:secure_url", "twitter:player:stream"):
                content = attr_map.get("content")
                if content:
                    self.raw_streams.append(urllib.parse.urljoin(self.base_url, content))

        if t == "a":
            href = attr_map.get("href", "").strip()
            if href and not href.startswith(("#", "javascript:", "mailto:", "tel:")):
                self._in_link = True
                self._cur_href = urllib.parse.urljoin(self.base_url, href)
                self._cur_link_text = []

        if t in ("h1", "h2", "h3", "p", "li", "blockquote") and self._skip_depth == 0:
            self._in_reader_tag = True

    def handle_endtag(self, tag):
        t = tag.lower()
        if t in ("script", "style", "noscript", "nav", "footer", "aside"):
            if self._in_json_ld and t == "script":
                self._in_json_ld = False
                self.json_ld_blocks.append("".join(self._cur_json_ld))
            self._skip_depth = max(0, self._skip_depth - 1)
            return

        if t == "title":
            self._in_title = False
        elif t == "a" and self._in_link:
            self._in_link = False
            label = re.sub(r"\s+", " ", html.unescape("".join(self._cur_link_text))).strip()
            href = self._cur_href
            if href.startswith(("http://", "https://")):
                path_lower = urllib.parse.urlparse(href).path.lower()
                if path_lower.endswith(STREAM_EXTS) and not _is_html_file_page(href):
                    self.raw_streams.append(href)
                elif label and len(label) >= 2:
                    self.links.append({"title": label[:90], "url": href})
        elif t in ("h1", "h2", "h3", "p", "li", "blockquote"):
            if self._in_reader_tag:
                self.reader_chunks.append("\n")
            self._in_reader_tag = False

    def handle_data(self, data):
        if self._in_json_ld:
            self._cur_json_ld.append(data)
            return
        if self._skip_depth > 0:
            return
        if self._in_title:
            self.title += data
        if self._in_link:
            self._cur_link_text.append(data)
        if self._in_reader_tag:
            cleaned = re.sub(r"\s+", " ", html.unescape(data))
            if cleaned.strip():
                self.reader_chunks.append(cleaned)


def _extract_json_ld_urls(blocks: list, base_url: str) -> list:
    found = []

    def walk(obj):
        if isinstance(obj, dict):
            for k in ("contentUrl", "embedUrl"):
                v = obj.get(k)
                if isinstance(v, str) and v:
                    found.append(urllib.parse.urljoin(base_url, v))
            for val in obj.values():
                walk(val)
        elif isinstance(obj, list):
            for item in obj:
                walk(item)

    for block in blocks:
        try:
            walk(json.loads(block))
        except Exception:
            continue
    return found


def extract_from_html(html_text: str, page_url: str) -> dict:
    """Parse HTML into playable streams, platform handoffs, reader text, DRM flag, and links."""
    parser = _PageHTMLParser(page_url)
    parser.feed(html_text)

    title = re.sub(r"\s+", " ", html.unescape(parser.title)).strip() or page_url
    candidate_urls = []
    candidate_urls.extend(parser.raw_streams)
    candidate_urls.extend(_extract_json_ld_urls(parser.json_ld_blocks, page_url))
    candidate_urls.extend(INLINE_STREAM_RE.findall(html_text))

    seen_streams = set()
    streams = []
    handoffs = []
    seen_handoffs = set()

    for u in candidate_urls:
        u_clean = u.replace("\\/", "/").strip()
        if not u_clean.startswith(("http://", "https://")) or _is_html_file_page(u_clean):
            continue
        handoff = detect_platform_handoff(u_clean)
        if handoff:
            key = handoff.get("plugin_url") or handoff.get("identifier") or u_clean
            if key not in seen_handoffs:
                seen_handoffs.add(key)
                handoffs.append(handoff)
            continue
        if u_clean not in seen_streams:
            seen_streams.add(u_clean)
            kind = _stream_kind(u_clean)
            streams.append(
                {
                    "title": f"Play {kind} Stream",
                    "url": u_clean,
                    "kodi_url": build_kodi_stream_url(u_clean, referer=page_url),
                    "kind": kind,
                    "is_adaptive": kind in ("HLS", "DASH"),
                }
            )

    for candidate in parser.embeds + [l["url"] for l in parser.links]:
        handoff = detect_platform_handoff(candidate)
        if handoff:
            key = handoff.get("plugin_url") or handoff.get("identifier") or candidate
            if key not in seen_handoffs:
                seen_handoffs.add(key)
                handoffs.append(handoff)

    # Deduplicate navigable links
    seen_links = set()
    links = []
    for l in parser.links:
        if l["url"] not in seen_links:
            seen_links.add(l["url"])
            links.append(l)

    reader_raw = "".join(parser.reader_chunks)
    reader_lines = [ln.strip() for ln in reader_raw.splitlines() if ln.strip()]
    reader_text = "\n\n".join(reader_lines)[:25000]

    lower_url = page_url.lower()
    lower_html = html_text[:20000].lower()
    drm_detected = any(m in lower_url for m in DRM_HOST_MARKERS) or any(
        m in lower_html for m in DRM_HTML_MARKERS
    )

    return {
        "title": title,
        "url": page_url,
        "is_direct_media": False,
        "drm_detected": drm_detected,
        "streams": streams[:60],
        "handoffs": handoffs,
        "reader_text": reader_text,
        "links": links[:80],
    }


def resolve_archive_mp4(identifier: str, timeout: int = 12) -> str:
    """Resolve best MP4 URL for an archive.org/details/<identifier> page."""
    meta_url = f"https://archive.org/metadata/{urllib.parse.quote(identifier)}"
    req = urllib.request.Request(meta_url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read(2 * 1024 * 1024).decode("utf-8", errors="replace"))
    files = data.get("files", [])
    mp4s = [f.get("name") for f in files if (f.get("name") or "").lower().endswith(".mp4")]
    if mp4s:
        return f"https://archive.org/download/{urllib.parse.quote(identifier)}/{urllib.parse.quote(mp4s[0], safe='/')}"
    return ""


def try_ytdlp_resolve(url: str) -> str:
    """Optional fast local yt-dlp resolution if yt-dlp binary is installed on host OS."""
    ytdlp = shutil.which("yt-dlp")
    if not ytdlp:
        return ""
    import subprocess
    try:
        out = subprocess.check_output(
            [ytdlp, "-g", "-f", "best[ext=mp4]/best", "--no-playlist", url],
            timeout=12,
            stderr=subprocess.DEVNULL,
        )
        line = out.decode("utf-8", errors="replace").strip().splitlines()[0]
        return line if line.startswith(("http://", "https://")) else ""
    except Exception:
        return ""


def inspect_url(url: str, timeout: int = 12) -> dict:
    """Inspect a URL (direct stream shortcut or max 2 MB HTML parse)."""
    handoff = detect_platform_handoff(url)
    if handoff and handoff.get("platform") == "ARCHIVE":
        mp4 = resolve_archive_mp4(handoff["identifier"], timeout=timeout)
        if mp4:
            return {
                "title": handoff["title"],
                "url": url,
                "is_direct_media": True,
                "drm_detected": False,
                "streams": [
                    {
                        "title": handoff["title"],
                        "url": mp4,
                        "kodi_url": build_kodi_stream_url(mp4, referer=url),
                        "kind": "MP4",
                        "is_adaptive": False,
                    }
                ],
                "handoffs": [],
                "reader_text": "",
                "links": [],
            }

    req = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept-Language": "en-US,en;q=0.9"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        final_url = getattr(resp, "url", url) or url
        ctype = (resp.headers.get("Content-Type") or "").split(";", 1)[0].strip().lower()
        if any(ctype.startswith(p) for p in DIRECT_MIME_PREFIXES) or urllib.parse.urlparse(final_url).path.lower().endswith(STREAM_EXTS):
            kind = _stream_kind(final_url)
            return {
                "title": final_url.rstrip("/").split("/")[-1] or final_url,
                "url": final_url,
                "is_direct_media": True,
                "drm_detected": False,
                "streams": [
                    {
                        "title": f"Direct {kind} Stream",
                        "url": final_url,
                        "kodi_url": build_kodi_stream_url(final_url, referer=url),
                        "kind": kind,
                        "is_adaptive": kind in ("HLS", "DASH"),
                    }
                ],
                "handoffs": [],
                "reader_text": "",
                "links": [],
            }
        html_bytes = resp.read(2 * 1024 * 1024)
        charset = "utf-8"
        raw_ct = resp.headers.get("Content-Type") or ""
        m = re.search(r"charset=([^\s;]+)", raw_ct, re.I)
        if m:
            charset = m.group(1).strip('"\'')
        html_text = html_bytes.decode(charset, errors="replace")

    result = extract_from_html(html_text, final_url)
    if handoff and handoff not in result["handoffs"]:
        result["handoffs"].insert(0, handoff)
    return result


def parse_hls_master_variants(m3u8_text: str, master_url: str) -> list:
    """Parse #EXT-X-STREAM-INF entries into sorted quality variant dicts."""
    variants = []
    lines = [ln.strip() for ln in m3u8_text.splitlines() if ln.strip()]
    i = 0
    while i < len(lines):
        if lines[i].startswith("#EXT-X-STREAM-INF:"):
            attrs = lines[i][len("#EXT-X-STREAM-INF:"):]
            bw_m = re.search(r"BANDWIDTH=(\d+)", attrs)
            res_m = re.search(r"RESOLUTION=(\d+x\d+)", attrs)
            bw = int(bw_m.group(1)) if bw_m else 0
            res = res_m.group(1) if res_m else ""
            if i + 1 < len(lines) and not lines[i + 1].startswith("#"):
                v_url = urllib.parse.urljoin(master_url, lines[i + 1])
                height = res.split("x")[1] + "p" if "x" in res else "Auto"
                mbps = f"{bw / 1_000_000:.1f} Mbps" if bw else ""
                label = f"{height} ({mbps})" if mbps else height
                variants.append({"label": label, "url": v_url, "bandwidth": bw, "resolution": res})
                i += 2
                continue
        i += 1
    variants.sort(key=lambda v: v["bandwidth"], reverse=True)
    return variants


def fetch_hls_variants(m3u8_url: str, referer: str = "", timeout: int = 10) -> list:
    req = urllib.request.Request(
        m3u8_url.split("|", 1)[0],
        headers={"User-Agent": USER_AGENT, **({"Referer": referer} if referer else {})},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        text = resp.read(512 * 1024).decode("utf-8", errors="replace")
    return parse_hls_master_variants(text, m3u8_url.split("|", 1)[0])
