# -*- coding: utf-8 -*-
"""Kodi plugin router for Fast In-Kodi Web & Video Browser."""

import sys
import urllib.parse
import webbrowser

import xbmc
import xbmcaddon
import xbmcgui
import xbmcplugin

from resources.lib import search_providers, storage, video_extractor


ADDON = xbmcaddon.Addon()
HANDLE = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].lstrip("-").isdigit() else -1
BASE_URL = sys.argv[0] if sys.argv else "plugin://plugin.video.fastbrowser/"
TIMEOUT_CHOICES = [8, 12, 18, 25]


def _timeout() -> int:
    try:
        idx = int(ADDON.getSetting("request_timeout") or "1")
        return TIMEOUT_CHOICES[idx]
    except (ValueError, IndexError):
        return 12


def _bool_setting(key: str, default: bool = True) -> bool:
    val = ADDON.getSetting(key)
    return default if val == "" else val.lower() == "true"


def _search_settings() -> dict:
    return {
        "search_engine": ADDON.getSetting("search_engine") or "0",
        "google_api_key": ADDON.getSetting("google_api_key") or "",
        "google_cx": ADDON.getSetting("google_cx") or "",
        "searxng_url": ADDON.getSetting("searxng_url") or "",
        "safe_search": ADDON.getSetting("safe_search") or "1",
        "request_timeout": _timeout(),
    }


def _build_url(**params) -> str:
    return BASE_URL + "?" + urllib.parse.urlencode(params)


def _new_listitem(label: str, label2: str = ""):
    try:
        return xbmcgui.ListItem(label=label, label2=label2, offscreen=True)
    except TypeError:
        return xbmcgui.ListItem(label=label, label2=label2)


def set_video_info(li, title: str, plot: str = "") -> None:
    if hasattr(li, "getVideoInfoTag"):
        tag = li.getVideoInfoTag()
        tag.setTitle(title)
        if plot:
            tag.setPlot(plot)
    else:
        li.setInfo("video", {"title": title, "plot": plot})


def _attach_adaptive_props(li, kind: str) -> None:
    if not _bool_setting("use_inputstream_adaptive", True):
        return
    if kind == "HLS":
        li.setProperty("inputstream", "inputstream.adaptive")
        li.setProperty("inputstream.adaptive.manifest_type", "hls")
    elif kind == "DASH":
        li.setProperty("inputstream", "inputstream.adaptive")
        li.setProperty("inputstream.adaptive.manifest_type", "mpd")


def _show_root() -> None:
    items = [
        ("Search Web / Google", "SEARCH", _build_url(action="search_prompt"), "Fast search via Google API, DuckDuckGo Lite, or SearXNG."),
        ("Quick Video Search (Archive / Vimeo / Commons)", "VIDEO SEARCH", _build_url(action="video_search_prompt"), "Search open video portals directly inside Kodi."),
        ("Open URL Directly", "URL", _build_url(action="open_url_prompt"), "Enter any webpage or direct MP4/HLS (.m3u8) stream URL."),
        ("Bookmarks", "SAVED", _build_url(action="bookmarks"), "Saved video sites and quick-launch links."),
        ("Recent History", "HISTORY", _build_url(action="history"), "Recent searches and visited pages."),
        ("Browser Settings", "CONFIG", _build_url(action="settings"), "Configure Google Custom Search API key, SearXNG, and playback."),
    ]
    for label, badge, url, plot in items:
        li = _new_listitem(label, badge)
        set_video_info(li, label, plot=plot)
        is_folder = badge != "CONFIG"
        xbmcplugin.addDirectoryItem(HANDLE, url, li, is_folder)
    xbmcplugin.endOfDirectory(HANDLE)


def _handle_search(query: str = "") -> None:
    if not query:
        query = xbmcgui.Dialog().input("Search Web / Google")
    if not query:
        xbmcplugin.endOfDirectory(HANDLE)
        return

    storage.record_history("search", f"Search: {query}", query)
    res = search_providers.search_web(query, _search_settings())
    if res.get("error"):
        xbmcgui.Dialog().ok("Search Notice", res["error"])
        if not res["results"]:
            xbmcplugin.endOfDirectory(HANDLE)
            return

    for r in res["results"]:
        host = urllib.parse.urlparse(r["url"]).netloc or r.get("provider", "WEB")
        li = _new_listitem(r["title"], host)
        set_video_info(li, r["title"], plot=r.get("snippet") or r["url"])
        handoff = video_extractor.detect_platform_handoff(r["url"])
        if handoff and handoff.get("plugin_url"):
            li.addContextMenuItems(
                [("Open Page Inside Kodi", f"Container.Update({_build_url(action='inspect', url=r['url'])})")]
            )
        xbmcplugin.addDirectoryItem(
            HANDLE,
            _build_url(action="inspect", url=r["url"]),
            li,
            True,
        )
    xbmcplugin.endOfDirectory(HANDLE)


def _handle_open_url_prompt() -> None:
    url = xbmcgui.Dialog().input("Enter URL (https://...)")
    if not url:
        xbmcplugin.endOfDirectory(HANDLE)
        return
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    _handle_inspect(url)


def _handle_inspect(url: str) -> None:
    try:
        info = video_extractor.inspect_url(url, timeout=_timeout())
    except Exception as exc:
        xbmcgui.Dialog().ok("Page Load Error", f"Could not load:\n{url}\n\n{exc}")
        xbmcplugin.endOfDirectory(HANDLE, succeeded=False)
        return

    storage.record_history("page", info["title"], info["url"])

    if info.get("drm_detected"):
        notice = _new_listitem("DRM / Login Site Detected", "DRM")
        set_video_info(
            notice,
            "DRM / Login Protected",
            plot="This site uses Widevine DRM or login authentication that cannot play inside Kodi's built-in player.",
        )
        xbmcplugin.addDirectoryItem(HANDLE, _build_url(action="external_open", url=info["url"]), notice, False)

    if len(info["streams"]) >= 2:
        q_li = _new_listitem(f"Queue All {len(info['streams'])} Streams on This Page", "PLAYLIST")
        set_video_info(q_li, "Queue All Streams", plot=info["url"])
        xbmcplugin.addDirectoryItem(HANDLE, _build_url(action="queue_all", url=info["url"]), q_li, False)

    for stream in info["streams"]:
        li = _new_listitem(stream["title"], f"STREAM · {stream['kind']}")
        li.setProperty("IsPlayable", "true")
        if stream.get("is_adaptive"):
            _attach_adaptive_props(li, stream["kind"])
        if stream["kind"] == "HLS":
            li.addContextMenuItems(
                [
                    (
                        "Choose HLS Quality Variant",
                        f"RunPlugin({_build_url(action='hls_variants', stream_url=stream['url'], referer=info['url'])})",
                    )
                ]
            )
        set_video_info(li, stream["title"], plot=stream["url"])
        xbmcplugin.addDirectoryItem(HANDLE, stream["kodi_url"], li, False)

    for ho in info["handoffs"]:
        li = _new_listitem(ho["title"], ho["platform"])
        set_video_info(li, ho["title"], plot=ho["source_url"])
        if ho.get("plugin_url"):
            li.setProperty("IsPlayable", "true")
            xbmcplugin.addDirectoryItem(
                HANDLE,
                _build_url(
                    action="play_handoff",
                    plugin_url=ho["plugin_url"],
                    source_url=ho["source_url"],
                    addon_id=ho.get("addon_id", ""),
                ),
                li,
                False,
            )
        else:
            xbmcplugin.addDirectoryItem(HANDLE, _build_url(action="inspect", url=ho["source_url"]), li, True)

    if info.get("reader_text"):
        r_li = _new_listitem(f"Reader View: {info['title']}", "READER")
        set_video_info(r_li, "Reader View", plot=info["reader_text"][:400])
        xbmcplugin.addDirectoryItem(HANDLE, _build_url(action="reader", url=info["url"]), r_li, False)

    bm_li = _new_listitem(f"+ Bookmark: {info['title'][:50]}", "BOOKMARK")
    xbmcplugin.addDirectoryItem(
        HANDLE,
        _build_url(action="bookmark_add", title=info["title"], url=info["url"]),
        bm_li,
        False,
    )

    if _bool_setting("enable_external_browser_fallback", True):
        ext_li = _new_listitem("Open in External System Browser (PC / Android TV)", "EXTERNAL")
        xbmcplugin.addDirectoryItem(HANDLE, _build_url(action="external_open", url=info["url"]), ext_li, False)

    for link in info["links"]:
        host = urllib.parse.urlparse(link["url"]).netloc or "LINK"
        li = _new_listitem(link["title"], host)
        set_video_info(li, link["title"], plot=link["url"])
        xbmcplugin.addDirectoryItem(HANDLE, _build_url(action="inspect", url=link["url"]), li, True)

    xbmcplugin.endOfDirectory(HANDLE)


def _handle_play_handoff(plugin_url: str, source_url: str, addon_id: str) -> None:
    if addon_id and xbmc.getCondVisibility(f"System.HasAddon({addon_id})"):
        li = _new_listitem(source_url)
        li.setPath(plugin_url)
        xbmcplugin.setResolvedUrl(HANDLE, True, li)
        return

    direct = video_extractor.try_ytdlp_resolve(source_url)
    if direct:
        li = _new_listitem(source_url)
        li.setPath(video_extractor.build_kodi_stream_url(direct, referer=source_url))
        xbmcplugin.setResolvedUrl(HANDLE, True, li)
        return

    xbmcplugin.setResolvedUrl(HANDLE, False, _new_listitem("Unavailable"))
    xbmcgui.Dialog().ok(
        "Companion Addon Needed",
        f"Install {addon_id or 'the platform addon'} in Kodi (or yt-dlp on your OS) to play:\n{source_url}",
    )


def _handle_reader(url: str) -> None:
    try:
        info = video_extractor.inspect_url(url, timeout=_timeout())
        text = info.get("reader_text") or "No readable article text found on this page."
        xbmcgui.Dialog().textviewer(info.get("title", "Reader View"), text)
    except Exception as exc:
        xbmcgui.Dialog().ok("Reader Error", str(exc))


def _handle_external_open(url: str) -> None:
    if xbmc.getCondVisibility("System.Platform.Android"):
        xbmc.executebuiltin(f'StartAndroidActivity("","android.intent.action.VIEW","","{url}")')
        return
    if xbmc.getCondVisibility("System.Platform.Windows") or xbmc.getCondVisibility("System.Platform.OSX") or xbmc.getCondVisibility("System.Platform.Linux"):
        opened = webbrowser.open(url)
        if opened:
            return
    xbmcgui.Dialog().ok(
        "External Browser Unavailable",
        f"No external desktop/Android browser detected on this device.\nURL: {url}",
    )


def _show_bookmarks() -> None:
    for bm in storage.load_bookmarks():
        host = urllib.parse.urlparse(bm["url"]).netloc or "BOOKMARK"
        li = _new_listitem(bm["title"], host)
        set_video_info(li, bm["title"], plot=bm["url"])
        li.addContextMenuItems(
            [("Remove Bookmark", f"RunPlugin({_build_url(action='bookmark_remove', url=bm['url'])})")]
        )
        xbmcplugin.addDirectoryItem(HANDLE, _build_url(action="inspect", url=bm["url"]), li, True)
    xbmcplugin.endOfDirectory(HANDLE)


def _show_history() -> None:
    clear_li = _new_listitem("Clear Browsing & Search History", "CLEAR")
    xbmcplugin.addDirectoryItem(HANDLE, _build_url(action="history_clear"), clear_li, False)

    for entry in storage.load_history():
        badge = entry.get("kind", "PAGE").upper()
        li = _new_listitem(entry["label"], badge)
        set_video_info(li, entry["label"], plot=entry["target"])
        if entry.get("kind") == "search":
            url = _build_url(action="search_prompt", q=entry["target"])
        else:
            url = _build_url(action="inspect", url=entry["target"])
        xbmcplugin.addDirectoryItem(HANDLE, url, li, True)
    xbmcplugin.endOfDirectory(HANDLE)


def _handle_video_search() -> None:
    query = xbmcgui.Dialog().input("Video Search (Archive / Vimeo / Commons)")
    if not query:
        xbmcplugin.endOfDirectory(HANDLE)
        return
    _handle_search(f"{query} (site:archive.org OR site:vimeo.com OR site:commons.wikimedia.org)")


def _handle_queue_all(url: str) -> None:
    try:
        info = video_extractor.inspect_url(url, timeout=_timeout())
    except Exception as exc:
        xbmcgui.Dialog().ok("Queue Error", str(exc))
        return
    if not info.get("streams"):
        xbmcgui.Dialog().ok("No Streams", "No direct playable streams found on this page.")
        return
    playlist = xbmc.PlayList(xbmc.PLAYLIST_VIDEO)
    playlist.clear()
    for s in info["streams"]:
        playlist.add(s["kodi_url"], _new_listitem(s["title"]))
    if playlist.size() > 0:
        xbmc.Player().play(playlist)


def _handle_hls_variants(stream_url: str, referer: str) -> None:
    try:
        variants = video_extractor.fetch_hls_variants(stream_url, referer=referer, timeout=_timeout())
    except Exception as exc:
        xbmcgui.Dialog().ok("HLS Variants Error", str(exc))
        return
    if not variants:
        xbmcgui.Dialog().ok("HLS Quality", "This stream is a single-bitrate playlist (no master variants).")
        return
    idx = xbmcgui.Dialog().select("Choose HLS Quality", [v["label"] for v in variants])
    if idx >= 0:
        chosen = video_extractor.build_kodi_stream_url(variants[idx]["url"], referer=referer)
        xbmc.Player().play(chosen)


def router(param_str: str) -> None:
    params = dict(urllib.parse.parse_qsl(param_str.lstrip("?")))
    action = params.get("action")

    if not action:
        _show_root()
    elif action == "search_prompt":
        _handle_search(params.get("q", ""))
    elif action == "video_search_prompt":
        _handle_video_search()
    elif action == "open_url_prompt":
        _handle_open_url_prompt()
    elif action == "inspect":
        _handle_inspect(params.get("url", ""))
    elif action == "queue_all":
        _handle_queue_all(params.get("url", ""))
    elif action == "hls_variants":
        _handle_hls_variants(params.get("stream_url", ""), params.get("referer", ""))
    elif action == "play_handoff":
        _handle_play_handoff(params.get("plugin_url", ""), params.get("source_url", ""), params.get("addon_id", ""))
    elif action == "reader":
        _handle_reader(params.get("url", ""))
    elif action == "external_open":
        _handle_external_open(params.get("url", ""))
    elif action == "bookmarks":
        _show_bookmarks()
    elif action == "bookmark_add":
        storage.add_bookmark(params.get("title", ""), params.get("url", ""))
        xbmcgui.Dialog().notification("Fast Browser", "Bookmark saved.", xbmcgui.NOTIFICATION_INFO, 2000)
    elif action == "bookmark_remove":
        storage.remove_bookmark(params.get("url", ""))
        xbmc.executebuiltin("Container.Refresh")
    elif action == "history":
        _show_history()
    elif action == "history_clear":
        storage.clear_history()
        xbmc.executebuiltin("Container.Refresh")
    elif action == "settings":
        ADDON.openSettings()


if __name__ == "__main__":
    router(sys.argv[2] if len(sys.argv) > 2 else "")
