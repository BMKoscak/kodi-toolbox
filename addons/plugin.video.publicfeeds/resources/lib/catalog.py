# -*- coding: utf-8 -*-
"""Starter categories, Internet Archive queries, and custom RSS/M3U catalog."""

import json
import os
import urllib.parse

import xbmc
import xbmcvfs


ITEMS_PER_PAGE_CHOICES = [15, 25, 50, 75]
TIMEOUT_CHOICES = [10, 15, 20, 30]

STARTER_CATEGORIES = [
    {
        "id": "classic_cinema",
        "title": "Classic Movies, Sci-Fi & Cartoons",
        "badge": "ARCHIVE",
        "summary": "Public-domain feature films, sci-fi/horror classics, film noir, comedy, and vintage cartoons.",
        "entries": [
            {"type": "archive", "collection": "feature_films", "title": "Feature Films", "badge": "MOVIES", "mediatype": "movies"},
            {"type": "archive", "collection": "scifi_horror", "title": "Sci-Fi & Horror Classics", "badge": "SCI-FI", "mediatype": "movies"},
            {"type": "archive", "collection": "animationandcartoons", "title": "Classic Animation & Cartoons", "badge": "CARTOONS", "mediatype": "movies"},
            {"type": "archive", "collection": "Film_Noir", "title": "Film Noir", "badge": "NOIR", "mediatype": "movies"},
            {"type": "archive", "collection": "comedy_films", "title": "Classic Comedy Films", "badge": "COMEDY", "mediatype": "movies"},
        ],
    },
    {
        "id": "tech_nasa",
        "title": "Tech, Science & NASA Video Feeds",
        "badge": "SCIENCE",
        "summary": "NASA video collections, science podcasts, Blender open movies, and tech talks.",
        "entries": [
            {"type": "archive", "collection": "nasa", "title": "NASA Video & Space Archive", "badge": "NASA", "mediatype": "movies"},
            {"type": "archive", "collection": "computersandtechvideos", "title": "Computers & Tech Video Archive", "badge": "TECH", "mediatype": "movies"},
            {"type": "feed", "url": "https://feeds.twit.tv/twit_video_hd.xml", "title": "TWiT Tech Network (1080p HD Video)", "badge": "VIDEO RSS"},
            {"type": "feed", "url": "https://www.youtube.com/feeds/videos.xml?channel_id=UCLA_DiR1FfKNvjuUpBHmylQ", "title": "NASA YouTube Channel Feed", "badge": "ATOM"},
            {"type": "feed", "url": "https://www.youtube.com/feeds/videos.xml?channel_id=UCSMOQeBJ2RAnuFungnQOxLg", "title": "Blender Studio Open Movies", "badge": "ATOM"},
        ],
    },
    {
        "id": "news_docs",
        "title": "News & Documentary Video Feeds",
        "badge": "DOCS",
        "summary": "Independent news broadcasts, historical Prelinger reels, and documentary archives.",
        "entries": [
            {"type": "archive", "collection": "documentary_films", "title": "Documentary Films Archive", "badge": "DOCS", "mediatype": "movies"},
            {"type": "archive", "collection": "prelinger", "title": "Prelinger Ephemeral Films", "badge": "HISTORY", "mediatype": "movies"},
            {"type": "feed", "url": "https://www.democracynow.org/podcast-video.xml", "title": "Democracy Now! Daily Video", "badge": "VIDEO RSS"},
            {"type": "feed", "url": "https://www.youtube.com/feeds/videos.xml?channel_id=UCW39zufHfsuGgpLviKh297Q", "title": "DW Documentary Feed", "badge": "ATOM"},
            {"type": "feed", "url": "https://www.youtube.com/feeds/videos.xml?channel_id=UC6ZFN9Tx6xh-skXCuRHCDpQ", "title": "PBS NewsHour Feed", "badge": "ATOM"},
        ],
    },
    {
        "id": "music_radio",
        "title": "Music, Concerts & Old-Time Radio",
        "badge": "AUDIO",
        "summary": "Live Music Archive concerts, classic Old-Time Radio dramas, and open audio.",
        "entries": [
            {"type": "archive", "collection": "etree", "title": "Live Music Archive (Concerts)", "badge": "CONCERTS", "mediatype": "audio"},
            {"type": "archive", "collection": "oldtimeradio", "title": "Old-Time Radio (Sci-Fi, Mystery, Drama)", "badge": "RADIO", "mediatype": "audio"},
            {"type": "archive", "collection": "audio_music", "title": "Open Music & Audio Collection", "badge": "MUSIC", "mediatype": "audio"},
        ],
    },
]


def translate_path(path: str) -> str:
    fn = getattr(xbmcvfs, "translatePath", None) or getattr(xbmc, "translatePath", None)
    return fn(path) if fn else path


def get_custom_feeds_path(addon_id: str = "plugin.video.publicfeeds") -> str:
    base = translate_path(f"special://profile/addon_data/{addon_id}/")
    return os.path.join(base, "custom_feeds.json")


def load_custom_feeds(path: str = None) -> list:
    path = path or get_custom_feeds_path()
    if not os.path.isfile(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []


def save_custom_feeds(feeds: list, path: str = None) -> None:
    path = path or get_custom_feeds_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(feeds, f, indent=2)


def add_custom_feed(title: str, url: str, path: str = None) -> list:
    feeds = load_custom_feeds(path)
    feeds.append({"title": title.strip(), "url": url.strip()})
    save_custom_feeds(feeds, path)
    return feeds


def remove_custom_feed(index: int, path: str = None) -> list:
    feeds = load_custom_feeds(path)
    if 0 <= index < len(feeds):
        feeds.pop(index)
        save_custom_feeds(feeds, path)
    return feeds


def get_watchlist_path(addon_id: str = "plugin.video.publicfeeds") -> str:
    base = translate_path(f"special://profile/addon_data/{addon_id}/")
    return os.path.join(base, "watchlist.json")


def load_watchlist(path: str = None) -> list:
    path = path or get_watchlist_path()
    if not os.path.isfile(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []


def add_to_watchlist(entry: dict, path: str = None) -> list:
    path = path or get_watchlist_path()
    items = [w for w in load_watchlist(path) if w.get("url") != entry.get("url")]
    items.insert(0, entry)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2)
    return items


def remove_from_watchlist(url: str, path: str = None) -> list:
    path = path or get_watchlist_path()
    items = [w for w in load_watchlist(path) if w.get("url") != url]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2)
    return items


def get_cache_dir(addon_id: str = "plugin.video.publicfeeds") -> str:
    return os.path.join(translate_path(f"special://profile/addon_data/{addon_id}/"), "cache")


def build_collection_query(collection: str, mediatype: str = "movies") -> str:
    """Build an Archive.org query that filters out non-playable sub-collection containers."""
    if mediatype == "movies":
        return f'collection:({collection}) AND mediatype:(movies) AND format:("MPEG4" OR "h.264")'
    if mediatype == "audio":
        return f"collection:({collection}) AND mediatype:(audio)"
    return f"collection:({collection}) AND NOT mediatype:(collection)"


def build_archive_search_url(query_expr: str, page: int = 1, rows: int = 25) -> str:
    params = [
        ("q", query_expr),
        ("fl[]", "identifier"),
        ("fl[]", "title"),
        ("fl[]", "description"),
        ("fl[]", "year"),
        ("fl[]", "mediatype"),
        ("fl[]", "downloads"),
        ("sort[]", "downloads desc"),
        ("rows", str(rows)),
        ("page", str(page)),
        ("output", "json"),
    ]
    return "https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(params)
