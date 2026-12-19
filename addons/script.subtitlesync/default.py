# -*- coding: utf-8 -*-
"""Entry point for Subtitle Sync & SRT Cleaner (script.subtitlesync)."""

import os
import sys

import xbmc
import xbmcaddon
import xbmcgui
import xbmcvfs

_ADDON_DIR = os.path.dirname(os.path.abspath(__file__))
if _ADDON_DIR not in sys.path:
    sys.path.insert(0, _ADDON_DIR)

from resources.lib import sub_tools  # noqa: E402


def _discover_sidecar_subtitles() -> list:
    found = []
    player = xbmc.Player()
    if not player.isPlayingVideo():
        return found
    try:
        video_path = player.getPlayingFile()
    except Exception:
        return found
    if not video_path or video_path.startswith(("http://", "https://", "plugin://", "pvr://")):
        return found
    folder = os.path.dirname(video_path.replace("\\", "/"))
    stem = os.path.splitext(os.path.basename(video_path.replace("\\", "/")))[0].lower()
    if not folder:
        return found
    try:
        _, files = xbmcvfs.listdir(folder)
    except Exception:
        return found
    for fn in files or ():
        low = fn.lower()
        if low.endswith((".srt", ".vtt")) and (not stem or low.startswith(stem)):
            sep = "" if folder.endswith("/") else "/"
            found.append(f"{folder}{sep}{fn}")
    return found


def _pick_subtitle_path(dialog: xbmcgui.Dialog) -> str:
    sidecars = _discover_sidecar_subtitles()
    if sidecars:
        opts = [os.path.basename(p) for p in sidecars] + ["Browse for another subtitle file…"]
        idx = dialog.select("Select Subtitle File", opts)
        if idx < 0:
            return ""
        if idx < len(sidecars):
            return sidecars[idx]
    return dialog.browse(1, "Select .srt or .vtt Subtitle", "files", ".srt|.vtt") or ""


def main() -> None:
    addon = xbmcaddon.Addon()
    dialog = xbmcgui.Dialog()
    keep_bak = addon.getSetting("keep_bak_backup") != "false"
    strip_wm = addon.getSetting("strip_watermarks") != "false"
    strip_sdh = addon.getSetting("strip_sdh") == "true"
    fallback_enc = addon.getSetting("fallback_encoding") or "cp1250"

    action = dialog.select(
        "Subtitle Sync & SRT Cleaner",
        [
            "Shift Subtitle Timing (±0.5s, ±1.0s, ±2.5s, or Custom ms)",
            "Fix Progressive FPS Drift (23.976 ↔ 24 ↔ 25 fps)",
            "Fix Encoding to UTF-8 (Repair č/ć/ž/š/đ Mojibake)",
            "Clean Watermarks, Ads & Optional SDH Tags",
            "Restore Original Subtitle from .bak Backup",
        ],
    )
    if action < 0:
        return

    path = _pick_subtitle_path(dialog)
    if not path:
        return

    if action == 4:
        bak = path + ".bak"
        if not xbmcvfs.exists(bak):
            dialog.ok("No Backup Found", f"Could not find backup file:\n{bak}")
            return
        xbmcvfs.copy(bak, path)
        dialog.notification("Subtitle Sync", "Subtitle restored from .bak backup", xbmcgui.NOTIFICATION_INFO)
        return

    if action == 0:
        presets = [
            ("+500 ms (delay 0.5s)", 500),
            ("-500 ms (earlier 0.5s)", -500),
            ("+1000 ms (delay 1.0s)", 1000),
            ("-1000 ms (earlier 1.0s)", -1000),
            ("+2500 ms (delay 2.5s)", 2500),
            ("-2500 ms (earlier 2.5s)", -2500),
            ("Custom offset (ms)…", None),
        ]
        p_idx = dialog.select("Shift Subtitle Timing", [p[0] for p in presets])
        if p_idx < 0:
            return
        offset_ms = presets[p_idx][1]
        if offset_ms is None:
            raw = dialog.input("Enter offset in ms (e.g. -1250 or 750)")
            if not raw:
                return
            try:
                offset_ms = int(raw.strip())
            except ValueError:
                dialog.ok("Invalid Offset", f"Could not parse integer milliseconds: {raw}")
                return
        res = sub_tools.process_subtitle_file_vfs(
            xbmcvfs,
            path,
            lambda txt: sub_tools.shift_srt_timestamps(txt, offset_ms),
            keep_backup=keep_bak,
            fallback_encoding=fallback_enc,
        )
        dialog.ok(
            "Subtitle Shifted",
            f"Shifted by {offset_ms:+d} ms and saved UTF-8.\n"
            f"Source encoding: {res['detected_encoding']}\n"
            f"Backup: {res['backup_path'] or 'disabled'}",
        )
    elif action == 1:
        fps_presets = [
            ("23.976 → 25.000 fps (NTSC to PAL)", 23.976, 25.0),
            ("25.000 → 23.976 fps (PAL to NTSC)", 25.0, 23.976),
            ("24.000 → 25.000 fps (Film to PAL)", 24.0, 25.0),
            ("25.000 → 24.000 fps (PAL to Film)", 25.0, 24.0),
            ("23.976 → 24.000 fps", 23.976, 24.0),
            ("24.000 → 23.976 fps", 24.0, 23.976),
        ]
        f_idx = dialog.select("Rescale Subtitle FPS", [p[0] for p in fps_presets])
        if f_idx < 0:
            return
        _, src_fps, dst_fps = fps_presets[f_idx]
        res = sub_tools.process_subtitle_file_vfs(
            xbmcvfs,
            path,
            lambda txt: sub_tools.rescale_srt_fps(txt, src_fps, dst_fps),
            keep_backup=keep_bak,
            fallback_encoding=fallback_enc,
        )
        dialog.ok(
            "Subtitle FPS Rescaled",
            f"Rescaled {src_fps} → {dst_fps} fps.\n"
            f"Source encoding: {res['detected_encoding']}\n"
            f"Backup: {res['backup_path'] or 'disabled'}",
        )
    elif action == 2:
        res = sub_tools.process_subtitle_file_vfs(
            xbmcvfs,
            path,
            sub_tools.vtt_to_srt,
            keep_backup=keep_bak,
            fallback_encoding=fallback_enc,
        )
        dialog.ok(
            "Converted to UTF-8 SRT",
            f"Decoded from {res['detected_encoding']} and saved clean UTF-8.\n"
            f"Backup: {res['backup_path'] or 'disabled'}",
        )
    elif action == 3:
        res = sub_tools.process_subtitle_file_vfs(
            xbmcvfs,
            path,
            lambda txt: sub_tools.clean_srt_text(txt, strip_watermarks=strip_wm, strip_sdh=strip_sdh),
            keep_backup=keep_bak,
            fallback_encoding=fallback_enc,
        )
        dialog.ok(
            "Subtitle Cleaned",
            f"Removed {res.get('removed_cues', 0)} spam/ad/SDH cue(s) and renumbered.\n"
            f"Source encoding: {res['detected_encoding']}\n"
            f"Backup: {res['backup_path'] or 'disabled'}",
        )


if __name__ == "__main__":
    main()
