# -*- coding: utf-8 -*-
"""Storage analyzer and orphaned thumbnail cleaner (pure Python 3 stdlib + sqlite3)."""

import os
import sqlite3
import urllib.parse

import xbmc
import xbmcvfs


PROTECTED_LOGS = {"kodi.log", "kodi.old.log"}
CACHE_DIR_NAMES = {"cache", "caches", ".cache", "tmp", "temp"}


def translate_path(path: str) -> str:
    fn = getattr(xbmcvfs, "translatePath", None) or getattr(xbmc, "translatePath", None)
    return fn(path) if fn else path


def format_size(num_bytes: int) -> str:
    val = float(max(0, num_bytes))
    for unit in ("B", "KB", "MB", "GB"):
        if val < 1024.0 or unit == "GB":
            return f"{val:.1f} {unit}" if unit != "B" else f"{int(val)} B"
        val /= 1024.0
    return f"{num_bytes} B"


def _walk_files(root_dir: str) -> list:
    items = []
    if not root_dir or not os.path.isdir(root_dir):
        return items
    for dirpath, _, filenames in os.walk(root_dir):
        for fname in filenames:
            full = os.path.join(dirpath, fname)
            try:
                size = os.path.getsize(full)
            except OSError:
                size = 0
            items.append((full, size))
    return items


def _normalize_cached_rel(cachedurl: str) -> str:
    if not cachedurl:
        return ""
    norm = str(cachedurl).replace("\\", "/").lstrip("/")
    if norm.lower().startswith("thumbnails/"):
        norm = norm[len("thumbnails/"):]
    return norm.lower()


def find_orphaned_thumbnails(userdata_dir: str) -> list:
    """Safely open Textures13.db read-only and list unreferenced files in Thumbnails/."""
    thumbs_dir = os.path.join(userdata_dir, "Thumbnails")
    if not os.path.isdir(thumbs_dir):
        return []

    db_dir = os.path.join(userdata_dir, "Database")
    db_path = ""
    if os.path.isdir(db_dir):
        # Prefer Textures13.db (Kodi 19-21+) or highest Textures*.db
        candidates = sorted(
            [f for f in os.listdir(db_dir) if f.lower().startswith("textures") and f.lower().endswith(".db")],
            reverse=True,
        )
        if candidates:
            db_path = os.path.join(db_dir, candidates[0])

    if not db_path or not os.path.isfile(db_path):
        return []

    referenced = set()
    try:
        uri_path = urllib.parse.quote(os.path.abspath(db_path).replace("\\", "/"), safe="/:")
        conn = sqlite3.connect(f"file:{uri_path}?mode=ro", uri=True, timeout=3.0)
        try:
            cur = conn.cursor()
            cur.execute("SELECT cachedurl FROM texture")
            for (cachedurl,) in cur.fetchall():
                rel = _normalize_cached_rel(cachedurl)
                if rel:
                    referenced.add(rel)
        finally:
            conn.close()
    except sqlite3.Error:
        return []

    orphans = []
    for full, size in _walk_files(thumbs_dir):
        rel = os.path.relpath(full, thumbs_dir).replace(os.sep, "/").lower()
        if rel not in referenced:
            orphans.append((full, size))
    return orphans


def scan_storage(home_dir: str, userdata_dir: str, temp_dir: str, options: dict = None) -> dict:
    """Scan Packages, Temp, Addon Caches, Thumbnails, and Orphaned Thumbnails."""
    options = options or {}
    keep_logs = options.get("keep_recent_logs", True)

    packages_dir = os.path.join(home_dir, "addons", "packages")
    packages = [(p, s) for p, s in _walk_files(packages_dir) if p.lower().endswith(".zip")]

    temp_files = []
    for p, s in _walk_files(temp_dir):
        if keep_logs and os.path.basename(p).lower() in PROTECTED_LOGS:
            continue
        temp_files.append((p, s))

    addon_cache_files = []
    addon_data_dir = os.path.join(userdata_dir, "addon_data")
    if os.path.isdir(addon_data_dir):
        for entry in os.listdir(addon_data_dir):
            sub_dir = os.path.join(addon_data_dir, entry)
            if not os.path.isdir(sub_dir):
                continue
            for dirpath, dirnames, _ in os.walk(sub_dir):
                for dname in list(dirnames):
                    if dname.lower() in CACHE_DIR_NAMES:
                        addon_cache_files.extend(_walk_files(os.path.join(dirpath, dname)))

    all_thumbs = _walk_files(os.path.join(userdata_dir, "Thumbnails"))
    orphan_thumbs = find_orphaned_thumbnails(userdata_dir)

    return {
        "packages": packages,
        "packages_bytes": sum(s for _, s in packages),
        "temp": temp_files,
        "temp_bytes": sum(s for _, s in temp_files),
        "addon_caches": addon_cache_files,
        "addon_caches_bytes": sum(s for _, s in addon_cache_files),
        "thumbnails_count": len(all_thumbs),
        "thumbnails_bytes": sum(s for _, s in all_thumbs),
        "orphan_thumbnails": orphan_thumbs,
        "orphan_thumbnails_bytes": sum(s for _, s in orphan_thumbs),
    }


def purge_targets(file_entries: list) -> dict:
    """Safely delete (path, size) entries, skipping any OS-locked files."""
    deleted = 0
    reclaimed = 0
    skipped = 0
    for item in file_entries:
        path = item[0] if isinstance(item, (tuple, list)) else item
        try:
            size = item[1] if isinstance(item, (tuple, list)) and len(item) > 1 else os.path.getsize(path)
        except OSError:
            size = 0
        try:
            if os.path.isfile(path):
                os.remove(path)
                deleted += 1
                reclaimed += size
        except OSError:
            skipped += 1
    return {"deleted_count": deleted, "reclaimed_bytes": reclaimed, "skipped_count": skipped}
