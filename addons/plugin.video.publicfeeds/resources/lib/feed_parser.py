# -*- coding: utf-8 -*-
"""Pure-Python parsers for Internet Archive metadata, RSS 2.0, Media RSS, Atom, and M3U."""

import hashlib
import html
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET


USER_AGENT = "KodiPublicFeeds/1.0 (+https://kodi.tv)"
VIDEO_EXTS = (".mp4", ".m4v", ".mkv", ".webm", ".ogv", ".mov", ".m3u8", ".avi", ".mpg", ".mpeg")
AUDIO_EXTS = (".mp3", ".ogg", ".flac", ".m4a", ".aac", ".opus", ".wav")
IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp")


def _is_image_media(url: str, mime: str = "") -> bool:
    if mime and mime.lower().startswith("image/"):
        return True
    path = urllib.parse.urlparse(url).path.lower()
    return path.endswith(IMAGE_EXTS)


def fetch_bytes(url: str, timeout: int = 15, max_bytes: int = 4 * 1024 * 1024, retries: int = 2) -> bytes:
    last_err = None
    for attempt in range(max(1, retries)):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read(max_bytes)
        except urllib.error.HTTPError as err:
            last_err = err
            if err.code < 500 or attempt + 1 >= retries:
                raise
        except Exception as err:
            last_err = err
            if attempt + 1 >= retries:
                raise
        time.sleep(0.6)
    raise last_err


def fetch_cached_text(url: str, cache_dir: str, ttl_sec: int = 900, timeout: int = 20) -> str:
    """Fetch UTF-8 text with short-lived disk cache and retry support."""
    key = hashlib.sha256(url.encode("utf-8")).hexdigest()[:24]
    os.makedirs(cache_dir, exist_ok=True)
    cache_path = os.path.join(cache_dir, f"{key}.cache")
    if os.path.isfile(cache_path) and (time.time() - os.path.getmtime(cache_path)) < ttl_sec:
        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception:
            pass
    text = fetch_bytes(url, timeout=timeout).decode("utf-8", errors="replace")
    try:
        with open(cache_path, "w", encoding="utf-8") as f:
            f.write(text)
    except Exception:
        pass
    return text


def parse_opml(opml_text: str) -> list:
    """Parse OPML outline xmlUrl entries into [{'title': ..., 'url': ...}]."""
    root = ET.fromstring(opml_text)
    feeds = []
    seen = set()
    for el in root.iter():
        if _local_name(el.tag) != "outline":
            continue
        url = (el.attrib.get("xmlUrl") or el.attrib.get("xmlurl") or "").strip()
        if not url or url in seen:
            continue
        seen.add(url)
        title = (el.attrib.get("title") or el.attrib.get("text") or url).strip()
        feeds.append({"title": title, "url": url})
    return feeds


def export_opml(feeds: list, title: str = "Public Feeds Export") -> str:
    """Export custom feeds list to an OPML 2.0 XML string."""
    opml = ET.Element("opml", version="2.0")
    head = ET.SubElement(opml, "head")
    ET.SubElement(head, "title").text = title
    body = ET.SubElement(opml, "body")
    for f in feeds:
        ET.SubElement(
            body,
            "outline",
            text=f.get("title") or f.get("url", ""),
            title=f.get("title") or f.get("url", ""),
            type="rss",
            xmlUrl=f.get("url", ""),
        )
    if hasattr(ET, "indent"):
        ET.indent(opml, space="  ")
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(opml, encoding="unicode") + "\n"


def strip_html(text: str) -> str:
    if not text:
        return ""
    cleaned = re.sub(r"<[^>]+>", " ", html.unescape(str(text)))
    return re.sub(r"\s+", " ", cleaned).strip()


def _local_name(tag: str) -> str:
    if "}" in tag:
        return tag.split("}", 1)[1].lower()
    return tag.lower()


def _extract_youtube_id(url: str) -> str:
    if not url:
        return ""
    m = re.search(r"(?:v=|youtu\.be/|/embed/|/shorts/)([A-Za-z0-9_-]{11})", url)
    return m.group(1) if m else ""


def parse_archive_search_json(raw_json: str) -> dict:
    data = json.loads(raw_json)
    response = data.get("response", {})
    docs = response.get("docs", [])
    items = []
    for doc in docs:
        ident = doc.get("identifier")
        if not ident:
            continue
        desc = doc.get("description")
        if isinstance(desc, list):
            desc = " ".join(str(x) for x in desc)
        year_raw = doc.get("year")
        try:
            year = int(str(year_raw)[:4]) if year_raw else 0
        except ValueError:
            year = 0
        items.append(
            {
                "identifier": ident,
                "title": doc.get("title") or ident,
                "plot": strip_html(desc or ""),
                "year": year,
                "mediatype": doc.get("mediatype") or "movies",
                "thumb": f"https://archive.org/services/img/{urllib.parse.quote(ident)}",
            }
        )
    return {
        "num_found": int(response.get("numFound", len(items)) or 0),
        "items": items,
    }


def parse_archive_metadata_json(raw_json: str, identifier: str, prefer_mp4: bool = True) -> list:
    """Resolve playable media files from https://archive.org/metadata/<identifier>."""
    data = json.loads(raw_json)
    files = data.get("files", [])
    playable = []
    for f in files:
        name = f.get("name") or ""
        lower = name.lower()
        is_video = lower.endswith(VIDEO_EXTS)
        is_audio = lower.endswith(AUDIO_EXTS)
        if not (is_video or is_audio):
            continue
        # Skip tiny metadata/thumbnail clips
        if lower.endswith(".thumbs/") or "_thumbs" in lower:
            continue
        try:
            dur = int(float(f.get("length", 0) or 0))
        except (TypeError, ValueError):
            dur = 0
        title = f.get("title") or name
        encoded = urllib.parse.quote(name, safe="/")
        url = f"https://archive.org/download/{urllib.parse.quote(identifier)}/{encoded}"
        rank = 0
        if is_video:
            if prefer_mp4 and lower.endswith(".mp4"):
                rank = 0
            elif lower.endswith((".mp4", ".m4v", ".mkv")):
                rank = 1
            else:
                rank = 2
        else:
            rank = 3 if lower.endswith(".mp3") else 4
        playable.append(
            {
                "title": title,
                "url": url,
                "format": f.get("format") or os.path.splitext_ext(lower),
                "duration": dur,
                "kind": "video" if is_video else "audio",
                "rank": rank,
            }
        )
    playable.sort(key=lambda x: (x["rank"], x["title"]))
    return playable


def parse_m3u(text: str, base_url: str = "") -> list:
    """Parse M3U / M3U8 playlists (supports #EXTINF titles)."""
    entries = []
    pending_title = ""
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("#EXTINF"):
            parts = line.split(",", 1)
            pending_title = parts[1].strip() if len(parts) > 1 else ""
        elif line.startswith("#"):
            continue
        else:
            resolved = urllib.parse.urljoin(base_url, line) if base_url else line
            title = pending_title or resolved.rstrip("/").split("/")[-1] or resolved
            entries.append(
                {
                    "title": title,
                    "url": resolved,
                    "plot": f"Stream: {resolved}",
                    "thumb": "",
                    "duration": 0,
                    "kind": "video",
                }
            )
            pending_title = ""
    return entries


def parse_feed_content(raw_text: str, feed_url: str = "") -> list:
    """Parse RSS 2.0, Media RSS, Atom (including YouTube), or M3U into playable entries."""
    stripped = raw_text.lstrip()
    if stripped.startswith("#EXTM3U") or (feed_url.lower().split("?")[0].endswith((".m3u", ".m3u8")) and "<" not in stripped[:20]):
        return parse_m3u(raw_text, base_url=feed_url)

    root = ET.fromstring(raw_text)
    entries = []
    root_name = _local_name(root.tag)

    if root_name == "feed":
        # Atom feed (e.g. YouTube channel feed)
        for entry in root:
            if _local_name(entry.tag) != "entry":
                continue
            title = ""
            link_url = ""
            plot = ""
            thumb = ""
            video_id = ""
            for child in entry:
                lname = _local_name(child.tag)
                if lname == "title" and child.text:
                    title = child.text.strip()
                elif lname == "link":
                    href = child.attrib.get("href", "")
                    rel = child.attrib.get("rel", "alternate")
                    if href and (rel == "alternate" or not link_url):
                        link_url = href
                elif lname == "videoid" and child.text:
                    video_id = child.text.strip()
                elif lname in ("summary", "content") and child.text:
                    plot = strip_html(child.text)
                elif lname == "group":
                    for sub in child:
                        sl = _local_name(sub.tag)
                        if sl == "description" and sub.text and not plot:
                            plot = strip_html(sub.text)
                        elif sl == "thumbnail" and sub.attrib.get("url"):
                            thumb = sub.attrib["url"]
                        elif sl == "content" and sub.attrib.get("url"):
                            link_url = sub.attrib["url"]
            yt_id = video_id or _extract_youtube_id(link_url)
            play_url = f"plugin://plugin.video.youtube/play/?video_id={yt_id}" if yt_id else link_url
            if play_url:
                entries.append(
                    {
                        "title": title or "Untitled Entry",
                        "url": play_url,
                        "plot": plot,
                        "thumb": thumb,
                        "duration": 0,
                        "kind": "video",
                        "badge": "YOUTUBE" if yt_id else "ATOM",
                    }
                )
        return entries

    # RSS 2.0
    channel = None
    for child in root:
        if _local_name(child.tag) == "channel":
            channel = child
            break
    container = channel if channel is not None else root

    for item in container:
        if _local_name(item.tag) != "item":
            continue
        title = ""
        plot = ""
        media_url = ""
        media_type = ""
        thumb = ""
        link_fallback = ""
        for child in item:
            lname = _local_name(child.tag)
            if lname == "title" and child.text:
                title = child.text.strip()
            elif lname in ("description", "summary") and child.text and not plot:
                plot = strip_html(child.text)
            elif lname == "link" and child.text:
                link_fallback = child.text.strip()
            elif lname == "enclosure":
                u = child.attrib.get("url", "")
                t = child.attrib.get("type", "")
                if u:
                    if _is_image_media(u, t):
                        thumb = thumb or u
                    else:
                        media_url = u
                        media_type = t
            elif lname == "content" and child.attrib.get("url"):
                u = child.attrib["url"]
                t = child.attrib.get("type", "")
                if _is_image_media(u, t):
                    thumb = thumb or u
                elif not media_url or t.startswith(("video/", "audio/")):
                    media_url = u
                    media_type = t
            elif lname == "thumbnail" and child.attrib.get("url"):
                thumb = child.attrib["url"]
            elif lname == "image" and child.attrib.get("href"):
                thumb = child.attrib["href"]
            elif lname == "group":
                for sub in child:
                    sl = _local_name(sub.tag)
                    if sl == "content" and sub.attrib.get("url"):
                        su = sub.attrib["url"]
                        st = sub.attrib.get("type", "")
                        if _is_image_media(su, st):
                            thumb = thumb or su
                        elif not media_url:
                            media_url = su
                            media_type = st
                    elif sl == "thumbnail" and sub.attrib.get("url") and not thumb:
                        thumb = sub.attrib["url"]

        final_url = media_url or link_fallback
        if not final_url:
            continue
        yt_id = _extract_youtube_id(final_url)
        if yt_id:
            final_url = f"plugin://plugin.video.youtube/play/?video_id={yt_id}"
        kind = "audio" if media_type.startswith("audio/") or final_url.lower().endswith(AUDIO_EXTS) else "video"
        entries.append(
            {
                "title": title or "Untitled Item",
                "url": final_url,
                "plot": plot,
                "thumb": thumb,
                "duration": 0,
                "kind": kind,
                "badge": "AUDIO" if kind == "audio" else "RSS",
            }
        )
    return entries


# Helper shim used above if os.path.splitext_ext wasn't imported
def _ext_name(lower_name: str) -> str:
    idx = lower_name.rfind(".")
    return lower_name[idx + 1:].upper() if idx != -1 else "MEDIA"


class _OsPathCompat:
    @staticmethod
    def splitext_ext(name: str) -> str:
        return _ext_name(name)


import os  # noqa: E402
os.path.splitext_ext = _OsPathCompat.splitext_ext
