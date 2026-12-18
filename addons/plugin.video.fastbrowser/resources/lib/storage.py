# -*- coding: utf-8 -*-
"""Bookmarks and history persistence for Fast In-Kodi Web & Video Browser."""

import json
import os
import time

import xbmc
import xbmcvfs


DEFAULT_BOOKMARKS = [
    {"title": "Internet Archive — Feature Films", "url": "https://archive.org/details/feature_films"},
    {"title": "NASA Video & Image Gallery", "url": "https://images.nasa.gov/"},
    {"title": "Blender Open Movies", "url": "https://studio.blender.org/films/"},
    {"title": "Wikimedia Commons — Free Videos", "url": "https://commons.wikimedia.org/wiki/Category:Videos"},
]


def translate_path(path: str) -> str:
    fn = getattr(xbmcvfs, "translatePath", None) or getattr(xbmc, "translatePath", None)
    return fn(path) if fn else path


def get_data_dir(addon_id: str = "plugin.video.fastbrowser") -> str:
    return translate_path(f"special://profile/addon_data/{addon_id}/")


def _read_json(path: str, default):
    if not os.path.isfile(path):
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def _write_json(path: str, data) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def load_bookmarks(path: str = None) -> list:
    path = path or os.path.join(get_data_dir(), "bookmarks.json")
    data = _read_json(path, None)
    if data is None:
        _write_json(path, DEFAULT_BOOKMARKS)
        return list(DEFAULT_BOOKMARKS)
    return data if isinstance(data, list) else list(DEFAULT_BOOKMARKS)


def add_bookmark(title: str, url: str, path: str = None) -> list:
    path = path or os.path.join(get_data_dir(), "bookmarks.json")
    items = load_bookmarks(path)
    items = [b for b in items if b.get("url") != url]
    items.insert(0, {"title": title.strip() or url, "url": url.strip()})
    _write_json(path, items)
    return items


def remove_bookmark(url: str, path: str = None) -> list:
    path = path or os.path.join(get_data_dir(), "bookmarks.json")
    items = [b for b in load_bookmarks(path) if b.get("url") != url]
    _write_json(path, items)
    return items


def load_history(path: str = None) -> list:
    path = path or os.path.join(get_data_dir(), "history.json")
    data = _read_json(path, [])
    return data if isinstance(data, list) else []


def record_history(kind: str, label: str, target: str, path: str = None, max_items: int = 40) -> list:
    path = path or os.path.join(get_data_dir(), "history.json")
    items = load_history(path)
    items = [h for h in items if not (h.get("kind") == kind and h.get("target") == target)]
    items.insert(0, {"kind": kind, "label": label, "target": target, "ts": int(time.time())})
    items = items[:max_items]
    _write_json(path, items)
    return items


def clear_history(path: str = None) -> None:
    path = path or os.path.join(get_data_dir(), "history.json")
    _write_json(path, [])
