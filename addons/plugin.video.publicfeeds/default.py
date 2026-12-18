# -*- coding: utf-8 -*-
"""Kodi plugin router for Public Feeds & Archive Browser."""

import sys
import urllib.parse

import xbmcaddon
import xbmcgui
import xbmcplugin

from resources.lib import catalog, feed_parser


ADDON = xbmcaddon.Addon()
HANDLE = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].lstrip("-").isdigit() else -1
BASE_URL = sys.argv[0] if sys.argv else "plugin://plugin.video.publicfeeds/"


def _per_page() -> int:
    try:
        idx = int(ADDON.getSetting("items_per_page") or "1")
        return catalog.ITEMS_PER_PAGE_CHOICES[idx]
    except (ValueError, IndexError):
        return 25


def _timeout() -> int:
    try:
        idx = int(ADDON.getSetting("request_timeout") or "1")
        return catalog.TIMEOUT_CHOICES[idx]
    except (ValueError, IndexError):
        return 15


def _prefer_mp4() -> bool:
    val = ADDON.getSetting("prefer_mp4")
    return True if val == "" else val.lower() == "true"


def _build_url(**params) -> str:
    return BASE_URL + "?" + urllib.parse.urlencode(params)


def _new_listitem(label: str, label2: str = ""):
    try:
        return xbmcgui.ListItem(label=label, label2=label2, offscreen=True)
    except TypeError:
        return xbmcgui.ListItem(label=label, label2=label2)


def set_video_info(li, title: str, plot: str = "", duration: int = 0, year: int = 0, mediatype: str = "video") -> None:
    if hasattr(li, "getVideoInfoTag"):
        tag = li.getVideoInfoTag()
        tag.setTitle(title)
        if plot:
            tag.setPlot(plot)
        if duration and duration > 0:
            tag.setDuration(int(duration))
        if year and year > 0:
            tag.setYear(int(year))
        if mediatype:
            tag.setMediaType(mediatype)
    else:
        info = {"title": title, "mediatype": mediatype}
        if plot:
            info["plot"] = plot
        if duration and duration > 0:
            info["duration"] = int(duration)
        if year and year > 0:
            info["year"] = int(year)
        li.setInfo("video", info)


def _show_root() -> None:
    for cat in catalog.STARTER_CATEGORIES:
        li = _new_listitem(cat["title"], cat["badge"])
        set_video_info(li, cat["title"], plot=cat["summary"])
        xbmcplugin.addDirectoryItem(HANDLE, _build_url(action="category", id=cat["id"]), li, True)

    search_li = _new_listitem("Search Internet Archive (Video & Audio)", "SEARCH")
    set_video_info(search_li, "Search Internet Archive", plot="Search movies, documentaries, concerts, and radio.")
    xbmcplugin.addDirectoryItem(HANDLE, _build_url(action="search_archive"), search_li, True)

    custom_li = _new_listitem("My Custom RSS / Atom / M3U Feeds", "CUSTOM")
    set_video_info(custom_li, "My Custom Feeds", plot="Add and play your own RSS, YouTube Atom, or M3U playlists.")
    xbmcplugin.addDirectoryItem(HANDLE, _build_url(action="custom_menu"), custom_li, True)

    xbmcplugin.endOfDirectory(HANDLE)


def _show_category(cat_id: str) -> None:
    cat = next((c for c in catalog.STARTER_CATEGORIES if c["id"] == cat_id), None)
    if not cat:
        xbmcplugin.endOfDirectory(HANDLE)
        return

    for entry in cat["entries"]:
        li = _new_listitem(entry["title"], entry.get("badge", ""))
        set_video_info(li, entry["title"], plot=cat["summary"])
        if entry["type"] == "archive":
            url = _build_url(
                action="archive_list",
                collection=entry["collection"],
                mediatype=entry.get("mediatype", "movies"),
                page=1,
            )
        else:
            url = _build_url(action="feed_list", url=entry["url"], title=entry["title"])
        xbmcplugin.addDirectoryItem(HANDLE, url, li, True)
    xbmcplugin.endOfDirectory(HANDLE)


def _show_archive_list(query_expr: str, mediatype: str = "movies", page: int = 1) -> None:
    per_page = _per_page()
    url = catalog.build_archive_search_url(query_expr, page=page, rows=per_page)
    try:
        raw = feed_parser.fetch_bytes(url, timeout=_timeout()).decode("utf-8", errors="replace")
        parsed = feed_parser.parse_archive_search_json(raw)
    except Exception as exc:
        xbmcgui.Dialog().ok("Archive Error", f"Could not load Internet Archive:\n{exc}")
        xbmcplugin.endOfDirectory(HANDLE, succeeded=False)
        return

    if mediatype == "movies":
        xbmcplugin.setContent(HANDLE, "movies")

    for item in parsed["items"]:
        badge = str(item["year"]) if item["year"] else item["mediatype"].upper()
        li = _new_listitem(item["title"], badge)
        li.setArt({"thumb": item["thumb"], "icon": item["thumb"], "poster": item["thumb"]})
        set_video_info(
            li,
            item["title"],
            plot=item["plot"],
            year=item["year"],
            mediatype="movie" if mediatype == "movies" else "video",
        )
        item_url = _build_url(action="archive_item", identifier=item["identifier"], title=item["title"], thumb=item["thumb"])
        xbmcplugin.addDirectoryItem(HANDLE, item_url, li, True)

    if page * per_page < parsed["num_found"]:
        next_li = _new_listitem(f"Next Page (Page {page + 1})", "MORE")
        next_url = _build_url(action="archive_list", query=query_expr, mediatype=mediatype, page=page + 1)
        xbmcplugin.addDirectoryItem(HANDLE, next_url, next_li, True)

    xbmcplugin.endOfDirectory(HANDLE)


def _show_archive_item(identifier: str, title: str, thumb: str = "") -> None:
    meta_url = f"https://archive.org/metadata/{urllib.parse.quote(identifier)}"
    try:
        raw = feed_parser.fetch_bytes(meta_url, timeout=_timeout()).decode("utf-8", errors="replace")
        files = feed_parser.parse_archive_metadata_json(raw, identifier, prefer_mp4=_prefer_mp4())
    except Exception as exc:
        xbmcgui.Dialog().ok("Archive Item Error", f"Could not load item files:\n{exc}")
        xbmcplugin.endOfDirectory(HANDLE, succeeded=False)
        return

    if not files:
        xbmcgui.Dialog().ok("No Playable Files", f"No supported video or audio files found for:\n{title}")
        xbmcplugin.endOfDirectory(HANDLE)
        return

    for f in files:
        li = _new_listitem(f["title"], f.get("format", "MEDIA"))
        li.setProperty("IsPlayable", "true")
        if thumb:
            li.setArt({"thumb": thumb, "icon": thumb})
        set_video_info(li, f["title"], duration=f.get("duration", 0))
        xbmcplugin.addDirectoryItem(HANDLE, f["url"], li, False)
    xbmcplugin.endOfDirectory(HANDLE)


def _show_feed_list(feed_url: str, feed_title: str) -> None:
    try:
        raw = feed_parser.fetch_bytes(feed_url, timeout=_timeout()).decode("utf-8", errors="replace")
        entries = feed_parser.parse_feed_content(raw, feed_url=feed_url)
    except Exception as exc:
        xbmcgui.Dialog().ok("Feed Error", f"Could not load {feed_title}:\n{exc}")
        xbmcplugin.endOfDirectory(HANDLE, succeeded=False)
        return

    xbmcplugin.setContent(HANDLE, "episodes")
    for entry in entries:
        li = _new_listitem(entry["title"], entry.get("badge", "FEED"))
        li.setProperty("IsPlayable", "true")
        if entry.get("thumb"):
            li.setArt({"thumb": entry["thumb"], "icon": entry["thumb"]})
        set_video_info(li, entry["title"], plot=entry.get("plot", ""), duration=entry.get("duration", 0), mediatype="episode")
        xbmcplugin.addDirectoryItem(HANDLE, entry["url"], li, False)
    xbmcplugin.endOfDirectory(HANDLE)


def _show_custom_menu() -> None:
    add_li = _new_listitem("+ Add Custom Feed (RSS / Atom / M3U)", "ADD")
    xbmcplugin.addDirectoryItem(HANDLE, _build_url(action="custom_add"), add_li, False)

    feeds = catalog.load_custom_feeds()
    for idx, feed in enumerate(feeds):
        li = _new_listitem(feed["title"], "FEED")
        set_video_info(li, feed["title"], plot=feed["url"])
        li.addContextMenuItems(
            [("Remove Feed", f"RunPlugin({_build_url(action='custom_remove', index=idx)})")]
        )
        xbmcplugin.addDirectoryItem(HANDLE, _build_url(action="feed_list", url=feed["url"], title=feed["title"]), li, True)
    xbmcplugin.endOfDirectory(HANDLE)


def _handle_custom_add() -> None:
    dlg = xbmcgui.Dialog()
    url = dlg.input("Enter RSS, YouTube Atom, or M3U URL")
    if not url:
        return
    title = dlg.input("Enter Feed Name", defaultt=urllib.parse.urlparse(url).netloc or "My Feed")
    if not title:
        title = url
    catalog.add_custom_feed(title, url)
    dlg.notification("Public Feeds", f"Added: {title}", xbmcgui.NOTIFICATION_INFO, 2500)
    import xbmc
    xbmc.executebuiltin("Container.Refresh")


def _handle_custom_remove(index: int) -> None:
    catalog.remove_custom_feed(index)
    import xbmc
    xbmc.executebuiltin("Container.Refresh")


def _handle_search_archive() -> None:
    query = xbmcgui.Dialog().input("Search Internet Archive")
    if not query:
        xbmcplugin.endOfDirectory(HANDLE)
        return
    expr = f"({query}) AND mediatype:(movies OR audio) AND NOT mediatype:(collection)"
    _show_archive_list(expr, mediatype="movies", page=1)


def router(param_str: str) -> None:
    params = dict(urllib.parse.parse_qsl(param_str.lstrip("?")))
    action = params.get("action")

    if not action:
        _show_root()
    elif action == "category":
        _show_category(params.get("id", ""))
    elif action == "archive_list":
        col = params.get("collection")
        mediatype = params.get("mediatype", "movies")
        query_expr = params.get("query") or catalog.build_collection_query(col, mediatype=mediatype)
        page = int(params.get("page", "1") or "1")
        _show_archive_list(query_expr, mediatype=mediatype, page=page)
    elif action == "archive_item":
        _show_archive_item(params.get("identifier", ""), params.get("title", ""), params.get("thumb", ""))
    elif action == "feed_list":
        _show_feed_list(params.get("url", ""), params.get("title", "Feed"))
    elif action == "search_archive":
        _handle_search_archive()
    elif action == "custom_menu":
        _show_custom_menu()
    elif action == "custom_add":
        _handle_custom_add()
    elif action == "custom_remove":
        _handle_custom_remove(int(params.get("index", "-1")))


if __name__ == "__main__":
    router(sys.argv[2] if len(sys.argv) > 2 else "")
