# -*- coding: utf-8 -*-
"""Entry point for Storage & Thumbnail Cleaner."""

import xbmcaddon
import xbmcgui

from resources.lib import cleaner


ADDON = xbmcaddon.Addon()
DIALOG = xbmcgui.Dialog()


def _bool(key: str, default: bool = True) -> bool:
    val = ADDON.getSetting(key)
    return default if val == "" else val.lower() == "true"


def _scan_now() -> dict:
    home_dir = cleaner.translate_path("special://home/")
    userdata_dir = cleaner.translate_path("special://userdata/")
    temp_dir = cleaner.translate_path("special://temp/")
    return cleaner.scan_storage(
        home_dir=home_dir,
        userdata_dir=userdata_dir,
        temp_dir=temp_dir,
        options={"keep_recent_logs": _bool("keep_recent_logs", True)},
    )


def _show_report() -> None:
    progress = xbmcgui.DialogProgress()
    progress.create("Storage Report", "Scanning packages, temp caches, and Thumbnails...")
    try:
        report = _scan_now()
    finally:
        progress.close()

    total_cleanable = (
        report["packages_bytes"]
        + report["temp_bytes"]
        + report["addon_caches_bytes"]
        + report["orphan_thumbnails_bytes"]
    )
    DIALOG.ok(
        "Kodi Storage Breakdown",
        f"Packages: {len(report['packages'])} zips ({cleaner.format_size(report['packages_bytes'])})\n"
        f"Temp Cache: {len(report['temp'])} files ({cleaner.format_size(report['temp_bytes'])})\n"
        f"Addon Caches: {len(report['addon_caches'])} files ({cleaner.format_size(report['addon_caches_bytes'])})\n"
        f"Thumbnails: {report['thumbnails_count']} files ({cleaner.format_size(report['thumbnails_bytes'])})\n"
        f"Orphaned Thumbnails: {len(report['orphan_thumbnails'])} ({cleaner.format_size(report['orphan_thumbnails_bytes'])})\n"
        f"Total Reclaimable: {cleaner.format_size(total_cleanable)}",
    )


def _quick_clean() -> None:
    report = _scan_now()
    targets = []
    if _bool("clean_packages", True):
        targets.extend(report["packages"])
    if _bool("clean_temp", True):
        targets.extend(report["temp"])
    if _bool("clean_addon_caches", True):
        targets.extend(report["addon_caches"])

    if not targets:
        DIALOG.ok("Safe Quick Clean", "Your Kodi packages, temp, and addon caches are already clean.")
        return

    est_bytes = sum(s for _, s in targets)
    if not DIALOG.yesno(
        "Confirm Quick Clean",
        f"Delete {len(targets)} leftover cache/package files?\n"
        f"Estimated space freed: {cleaner.format_size(est_bytes)}\n"
        "Thumbnails and active logs are kept untouched.",
    ):
        return

    res = cleaner.purge_targets(targets)
    DIALOG.ok(
        "Quick Clean Complete",
        f"Removed {res['deleted_count']} files.\n"
        f"Reclaimed: {cleaner.format_size(res['reclaimed_bytes'])}",
    )


def _clean_orphans() -> None:
    progress = xbmcgui.DialogProgress()
    progress.create("Orphaned Thumbnails", "Checking Textures13.db against Thumbnails/...")
    try:
        report = _scan_now()
    finally:
        progress.close()

    orphans = report["orphan_thumbnails"]
    if not orphans:
        DIALOG.ok(
            "Orphaned Thumbnails",
            "No orphaned thumbnails found (or Textures13.db is not present yet).",
        )
        return

    if not DIALOG.yesno(
        "Purge Orphaned Thumbnails?",
        f"Found {len(orphans)} unreferenced thumbnail files.\n"
        f"Space to reclaim: {cleaner.format_size(report['orphan_thumbnails_bytes'])}\n"
        "Only files missing from Textures13.db will be removed.",
    ):
        return

    res = cleaner.purge_targets(orphans)
    DIALOG.ok(
        "Orphan Cleanup Complete",
        f"Deleted {res['deleted_count']} orphaned thumbnails.\n"
        f"Reclaimed: {cleaner.format_size(res['reclaimed_bytes'])}",
    )


def main() -> None:
    menu = [
        "Storage Breakdown Report",
        "One-Click Safe Quick Clean (Packages + Temp + Addon Caches)",
        "Scan & Purge Orphaned Thumbnails (Textures13.db)",
        "Addon Settings",
    ]
    idx = DIALOG.select("Storage & Thumbnail Cleaner", menu)
    if idx == 0:
        _show_report()
    elif idx == 1:
        _quick_clean()
    elif idx == 2:
        _clean_orphans()
    elif idx == 3:
        ADDON.openSettings()


if __name__ == "__main__":
    main()
