# -*- coding: utf-8 -*-
"""Entry point for Remote Keymap Studio & Log Doctor."""

import os

import xbmcaddon
import xbmcgui

from resources.lib import doctor


ADDON = xbmcaddon.Addon()
DIALOG = xbmcgui.Dialog()


def _max_errors() -> int:
    try:
        idx = int(ADDON.getSetting("max_log_errors") or "1")
        return doctor.MAX_ERROR_CHOICES[idx]
    except (ValueError, IndexError):
        return 50


def _redact_enabled() -> bool:
    val = ADDON.getSetting("redact_sensitive_logs")
    return True if val == "" else val.lower() == "true"


def _apply_preset() -> None:
    keys = list(doctor.KEYMAP_PRESETS.keys())
    labels = [doctor.KEYMAP_PRESETS[k]["label"] for k in keys]
    idx = DIALOG.select("Choose Remote Keymap Preset", labels)
    if idx < 0:
        return
    preset = doctor.KEYMAP_PRESETS[keys[idx]]
    userdata = doctor.translate_path("special://userdata/")
    out_path = doctor.install_keymap(userdata, preset["bindings"])
    DIALOG.ok("Keymap Installed", f"Applied: {preset['label']}\nSaved & reloaded: {out_path}")


def _build_custom_keymap() -> None:
    options = [
        ("fullscreen_back_stops", "Fullscreen Back / Backspace -> Stop Video"),
        ("red_whattowatch", "Red / F1 -> Launch What to Watch Randomizer"),
        ("green_subtitles", "Green / F2 -> Cycle Subtitles"),
        ("yellow_audio", "Yellow / F3 -> Cycle Audio Language"),
        ("blue_skip85", "Blue / F4 -> Skip +85s (TV/Anime Intro)"),
    ]
    sel = DIALOG.multiselect("Select Keymap Bindings", [lbl for _, lbl in options])
    if sel is None:
        return
    bindings = {k: (i in sel) for i, (k, _) in enumerate(options)}
    userdata = doctor.translate_path("special://userdata/")
    out_path = doctor.install_keymap(userdata, bindings)
    DIALOG.ok("Custom Keymap Saved", f"Enabled {len(sel)} bindings and reloaded keymaps:\n{out_path}")


def _read_kodi_log() -> str:
    log_dir = doctor.translate_path("special://logpath/")
    for fname in ("kodi.log", "xbmc.log"):
        p = os.path.join(log_dir, fname)
        if os.path.isfile(p):
            with open(p, "r", encoding="utf-8", errors="replace") as f:
                return f.read()
    return ""


def _inspect_log() -> None:
    raw = _read_kodi_log()
    if not raw:
        DIALOG.ok("Kodi Log Not Found", "Could not locate kodi.log in special://logpath/.")
        return
    res = doctor.analyze_kodi_log(raw, max_entries=_max_errors(), redact=_redact_enabled())
    DIALOG.textviewer("Kodi Log Doctor", res["report"])


def _export_redacted_log() -> None:
    raw = _read_kodi_log()
    if not raw:
        DIALOG.ok("Kodi Log Not Found", "Could not locate kodi.log in special://logpath/.")
        return
    dest_dir = DIALOG.browse(3, "Choose folder to save redacted log summary", "files")
    if not dest_dir:
        return
    res = doctor.analyze_kodi_log(raw, max_entries=_max_errors(), redact=True)
    out_path = os.path.join(dest_dir, "kodi-log-doctor-report.txt")
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(res["report"])
    DIALOG.ok("Report Exported", f"Saved redacted diagnostic report:\n{out_path}")


def main() -> None:
    menu = [
        "Apply Remote Keymap Preset",
        "Build Custom Remote Keymap",
        "Remove Toolbox Keymap (Restore Default)",
        "Inspect Kodi Log Errors & Tracebacks",
        "Export Redacted Log Summary",
        "Addon Settings",
    ]
    idx = DIALOG.select("Remote Keymap Studio & Log Doctor", menu)
    if idx == 0:
        _apply_preset()
    elif idx == 1:
        _build_custom_keymap()
    elif idx == 2:
        userdata = doctor.translate_path("special://userdata/")
        if doctor.remove_keymap(userdata):
            DIALOG.ok("Keymap Removed", "Removed toolbox-keymap.xml and reloaded keymaps.")
        else:
            DIALOG.ok("No Keymap Found", "toolbox-keymap.xml is not currently installed.")
    elif idx == 3:
        _inspect_log()
    elif idx == 4:
        _export_redacted_log()
    elif idx == 5:
        ADDON.openSettings()


if __name__ == "__main__":
    main()
