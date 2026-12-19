# -*- coding: utf-8 -*-
"""Entry point for Quick Settings Backup & Restore."""

import os

import xbmc
import xbmcaddon
import xbmcgui

from resources.lib import backup_engine


ADDON = xbmcaddon.Addon()
DIALOG = xbmcgui.Dialog()


def _bool(key: str, default: bool = True) -> bool:
    val = ADDON.getSetting(key)
    if val == "":
        return default
    return val.lower() == "true"


def _get_backup_dir() -> str:
    configured = (ADDON.getSetting("backup_dir") or "").strip()
    if configured:
        return configured
    return backup_engine.translate_path("special://home/backups/")


def _get_max_backups() -> int:
    try:
        idx = int(ADDON.getSetting("max_backups") or "1")
        return backup_engine.MAX_BACKUPS_VALUES[idx]
    except (ValueError, IndexError):
        return 5


def _current_options() -> dict:
    return {
        "include_keymaps": _bool("include_keymaps", True),
        "include_sources": _bool("include_sources", True),
        "include_skin_settings": _bool("include_skin_settings", True),
        "include_guisettings": _bool("include_guisettings", True),
        "include_addon_data": _bool("include_addon_data", True),
        "include_addons_manifest": _bool("include_addons_manifest", True),
        "include_passwords": _bool("include_passwords", False),
    }


def _run_create_backup() -> None:
    dest_dir = _get_backup_dir()
    userdata_dir = backup_engine.translate_path("special://userdata/")
    progress = xbmcgui.DialogProgress()
    progress.create("Quick Settings Backup", "Collecting Kodi & Afterglow settings...")
    try:
        progress.update(45, f"Packaging archive to:\n{dest_dir}")
        res = backup_engine.create_backup(
            userdata_dir=userdata_dir,
            dest_dir=dest_dir,
            options=_current_options(),
            max_backups=_get_max_backups(),
        )
        progress.update(100, "Backup complete.")
    except Exception as exc:
        progress.close()
        DIALOG.ok("Backup Failed", f"Could not create backup:\n{exc}")
        return
    progress.close()

    m = res["manifest"]
    size_kb = max(1, res["zip_size"] // 1024)
    ag_line = "Afterglow skin settings: Included" if m.get("afterglow_detected") else "Afterglow skin: Not detected"
    DIALOG.ok(
        "Backup Complete",
        f"Saved: {res['zip_name']} ({size_kb} KB)\n"
        f"Files: {m['file_count']} · {ag_line}\n"
        f"Folder: {dest_dir}",
    )


def _run_restore_backup() -> None:
    dest_dir = _get_backup_dir()
    backups = backup_engine.list_backups(dest_dir)
    if not backups:
        DIALOG.ok("Restore Backup", f"No backup zips found in:\n{dest_dir}")
        return

    labels = [os.path.basename(p.rstrip("/")) for p in backups]
    idx = DIALOG.select("Choose Backup to Restore", labels)
    if idx < 0:
        return
    chosen = backups[idx]

    try:
        manifest = backup_engine.read_backup_manifest(chosen)
    except Exception as exc:
        DIALOG.ok("Invalid Backup", f"Could not read backup manifest:\n{exc}")
        return

    ag_note = "Yes" if manifest.get("afterglow_detected") else "No"
    summary = (
        f"Archive: {labels[idx]}\n"
        f"Created: {manifest.get('created_at', 'Unknown')}\n"
        f"Kodi: {manifest.get('kodi_version', 'Unknown')} · Files: {manifest.get('file_count', '?')}\n"
        f"Afterglow settings: {ag_note}\n\n"
        "Restore these files into userdata?"
    )
    if not DIALOG.yesno("Confirm Restore", summary):
        return

    userdata_dir = backup_engine.translate_path("special://userdata/")
    if DIALOG.yesno("Safety Snapshot", "Create a pre-restore safety backup first?"):
        try:
            backup_engine.create_backup(
                userdata_dir=userdata_dir,
                dest_dir=dest_dir,
                options=_current_options(),
                max_backups=0,
                prefix="kodi-pre-restore",
            )
        except Exception as exc:
            DIALOG.ok("Safety Backup Warning", f"Pre-restore backup failed:\n{exc}")

    progress = xbmcgui.DialogProgress()
    progress.create("Restoring Settings", "Extracting validated files safely...")
    try:
        result = backup_engine.restore_backup(chosen, userdata_dir)
        progress.update(100, "Restore complete.")
    except Exception as exc:
        progress.close()
        DIALOG.ok("Restore Failed", f"Restore aborted safely:\n{exc}")
        return
    progress.close()

    if DIALOG.yesno(
        "Restore Complete",
        f"Restored {result['restored_count']} files.\nReload skin now? (Restart Kodi for guisettings.)",
    ):
        xbmc.executebuiltin("ReloadSkin()")


def _run_manage_backups() -> None:
    dest_dir = _get_backup_dir()
    backups = backup_engine.list_backups(dest_dir)
    if not backups:
        DIALOG.ok("Saved Backups", f"No backups found in:\n{dest_dir}")
        return
    labels = [os.path.basename(p.rstrip("/")) for p in backups]
    idx = DIALOG.select("Inspect Saved Backups", labels)
    if idx < 0:
        return
    chosen = backups[idx]
    try:
        m = backup_engine.read_backup_manifest(chosen)
        DIALOG.ok(
            labels[idx],
            f"Created: {m.get('created_at', 'Unknown')}\n"
            f"Kodi: {m.get('kodi_version', 'Unknown')}\n"
            f"Files: {m.get('file_count', '?')} · Afterglow: {'Yes' if m.get('afterglow_detected') else 'No'}",
        )
    except Exception as exc:
        DIALOG.ok("Backup Error", str(exc))


def _run_afterglow_snapshot() -> None:
    dest_dir = _get_backup_dir()
    userdata_dir = backup_engine.translate_path("special://userdata/")
    pairs = backup_engine.collect_afterglow_snapshot_files(userdata_dir)
    if not pairs:
        DIALOG.ok("Afterglow Snapshot", "No Afterglow settings or keymaps found yet in userdata.")
        return
    res = backup_engine.create_backup(
        userdata_dir=userdata_dir,
        dest_dir=dest_dir,
        options={"include_skin_settings": True, "include_keymaps": True},
        max_backups=_get_max_backups(),
        prefix="afterglow-snapshot",
        file_pairs_override=pairs,
    )
    DIALOG.ok(
        "Afterglow Snapshot Saved",
        f"Saved {res['zip_name']} ({res['manifest']['file_count']} files)\nFolder: {dest_dir}",
    )


def _run_check_missing_addons() -> None:
    dest_dir = _get_backup_dir()
    backups = backup_engine.list_backups(dest_dir)
    if not backups:
        DIALOG.ok("Missing Add-ons", f"No backups found in:\n{dest_dir}")
        return
    labels = [os.path.basename(p.rstrip("/")) for p in backups]
    idx = DIALOG.select("Pick Backup to Compare", labels)
    if idx < 0:
        return
    backed_addons = backup_engine.read_backup_addons(backups[idx])
    missing = backup_engine.find_missing_addons(backed_addons)
    if not missing:
        DIALOG.ok("All Add-ons Present", "Every add-on recorded in that backup is already installed.")
        return
    if DIALOG.yesno(
        f"{len(missing)} Missing Add-ons Found",
        "Queue 1-click installation for all missing add-ons?\n"
        "(Choose No to pick a single add-on from the list.)",
    ):
        for m in missing:
            xbmc.executebuiltin(f"InstallAddon({m['addonid']})")
        DIALOG.notification("Quick Backup", f"Queued {len(missing)} add-on installs", xbmcgui.NOTIFICATION_INFO)
        return
    pick_labels = [f"{m.get('name') or m['addonid']} ({m['addonid']})" for m in missing]
    sel = DIALOG.select(f"{len(missing)} Missing Add-ons (Select to Install)", pick_labels)
    if sel >= 0:
        xbmc.executebuiltin(f"InstallAddon({missing[sel]['addonid']})")


def main() -> None:
    dest_dir = _get_backup_dir()
    menu = [
        "Create Backup Now",
        "Afterglow Theme & Keymap Quick Snapshot",
        "Restore from Backup (SHA-256 Verified)",
        "Inspect Saved Backups",
        "Check Missing Add-ons from Backup",
        f"Change Settings (Folder: {dest_dir})",
    ]
    idx = DIALOG.select("Quick Settings Backup", menu)
    if idx == 0:
        _run_create_backup()
    elif idx == 1:
        _run_afterglow_snapshot()
    elif idx == 2:
        _run_restore_backup()
    elif idx == 3:
        _run_manage_backups()
    elif idx == 4:
        _run_check_missing_addons()
    elif idx == 5:
        ADDON.openSettings()


if __name__ == "__main__":
    main()
