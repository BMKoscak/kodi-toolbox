# -*- coding: utf-8 -*-
"""Entry point for Library & Artwork Doctor (script.librarydoctor)."""

import json
import os
import sys

import xbmc
import xbmcaddon
import xbmcgui
import xbmcvfs

_ADDON_DIR = os.path.dirname(os.path.abspath(__file__))
if _ADDON_DIR not in sys.path:
    sys.path.insert(0, _ADDON_DIR)

from resources.lib import library_audit  # noqa: E402

_translate = getattr(xbmcvfs, "translatePath", None) or getattr(xbmc, "translatePath", None)


def _rpc(method: str, params: dict = None) -> dict:
    payload = {"jsonrpc": "2.0", "id": 1, "method": method}
    if params is not None:
        payload["params"] = params
    try:
        raw = xbmc.executeJSONRPC(json.dumps(payload))
        return json.loads(raw) if raw else {}
    except Exception:
        return {}


def _fetch_library(include_episodes: bool = True) -> tuple:
    movies = (
        _rpc(
            "VideoLibrary.GetMovies",
            {"properties": ["title", "year", "file", "art", "plot", "uniqueid"]},
        ).get("result")
        or {}
    ).get("movies") or []
    tvshows = (
        _rpc(
            "VideoLibrary.GetTVShows",
            {"properties": ["title", "year", "art", "plot"]},
        ).get("result")
        or {}
    ).get("tvshows") or []
    episodes = []
    if include_episodes:
        episodes = (
            _rpc(
                "VideoLibrary.GetEpisodes",
                {"properties": ["title", "showtitle", "tvshowid", "season", "episode", "file"]},
            ).get("result")
            or {}
        ).get("episodes") or []
    return movies, tvshows, episodes


def _maybe_save_report(text: str) -> None:
    if not _translate:
        return
    out_dir = _translate("special://profile/addon_data/script.librarydoctor/")
    try:
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, "library_audit_report.txt")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(text)
    except OSError:
        pass


def main() -> None:
    addon = xbmcaddon.Addon()
    dialog = xbmcgui.Dialog()
    threshold = int(addon.getSetting("offline_share_threshold_pct") or "50")
    check_eps = addon.getSetting("check_episodes") != "false"
    export_report = addon.getSetting("export_report") == "true"

    idx = dialog.select(
        "Library & Artwork Doctor",
        [
            "Full Library Health & Artwork Audit (Dry-Run)",
            "NAS-Safe Dead File Check & Guarded Clean Library",
            "Find Duplicate Movies & TV Episodes",
            "Find Missing Posters & Fanart (Afterglow Wall Check)",
            "Scan Video Library for New Items",
        ],
    )
    if idx < 0:
        return

    if idx == 4:
        _rpc("VideoLibrary.Scan")
        dialog.notification("Library Doctor", "Started Video Library scan", xbmcgui.NOTIFICATION_INFO)
        return

    movies, tvshows, episodes = _fetch_library(include_episodes=check_eps)
    exists_fn = xbmcvfs.exists

    if idx == 0:
        miss = library_audit.audit_missing_files(movies, episodes, exists_fn, threshold)
        art = library_audit.audit_missing_artwork_and_meta(movies, tvshows)
        dups = library_audit.find_duplicates(movies, episodes)
        report = library_audit.format_audit_report(miss, art, dups)
        if export_report:
            _maybe_save_report(report)
        dialog.textviewer("Library & Artwork Audit", report)
    elif idx == 1:
        miss = library_audit.audit_missing_files(movies, episodes, exists_fn, threshold)
        report = library_audit.format_audit_report(miss, {"total_gaps": 0}, {"total_groups": 0})
        if export_report:
            _maybe_save_report(report)
        if not miss["safe_to_clean"]:
            shares = ", ".join(s["share"] for s in miss["offline_shares"])
            dialog.ok(
                "Offline Share Detected — Clean Blocked!",
                f"To protect your library, VideoLibrary.Clean was NOT run.\n"
                f"Offline/unmounted share(s): {shares}\n\n"
                "Reconnect your NAS/drive and re-run this check.",
            )
            return
        total_miss = len(miss["missing_movies"]) + len(miss["missing_episodes"])
        if total_miss == 0:
            dialog.ok("Library Clean Check", "All checked movie and episode files are reachable!")
            return
        if dialog.yesno(
            "Run Guarded Library Clean?",
            f"Found {total_miss} missing file(s) with no offline shares detected.\n"
            "Run Kodi VideoLibrary.Clean now?",
        ):
            _rpc("VideoLibrary.Clean")
            dialog.notification("Library Doctor", "Started VideoLibrary.Clean", xbmcgui.NOTIFICATION_INFO)
    elif idx == 2:
        dups = library_audit.find_duplicates(movies, episodes)
        report = library_audit.format_audit_report(
            {"checked_total": 0, "missing_movies": [], "missing_episodes": [], "offline_shares": [], "safe_to_clean": True},
            {"total_gaps": 0},
            dups,
        )
        dialog.textviewer("Duplicate Movies & Episodes", report)
    elif idx == 3:
        art = library_audit.audit_missing_artwork_and_meta(movies, tvshows)
        report = library_audit.format_audit_report(
            {"checked_total": 0, "missing_movies": [], "missing_episodes": [], "offline_shares": [], "safe_to_clean": True},
            art,
            {"total_groups": 0},
        )
        dialog.textviewer("Missing Artwork (Afterglow Wall Check)", report)


if __name__ == "__main__":
    main()
