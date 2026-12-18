# -*- coding: utf-8 -*-
"""Entry point for Network & Cache Tuner."""

import os

import xbmc
import xbmcaddon
import xbmcgui

from resources.lib import cache_tuner


ADDON = xbmcaddon.Addon()
DIALOG = xbmcgui.Dialog()


def _cap_seconds() -> int:
    try:
        idx = int(ADDON.getSetting("test_duration_cap_sec") or "2")
        return cache_tuner.DURATION_CAPS[idx]
    except (ValueError, IndexError):
        return 12


def _ram_percent() -> int:
    try:
        idx = int(ADDON.getSetting("max_ram_percent") or "2")
        return cache_tuner.RAM_PERCENTS[idx]
    except (ValueError, IndexError):
        return 20


def _offer_apply_profile(measured_mbps: float, source_label: str) -> None:
    free_mb = cache_tuner.parse_memory_mb(xbmc.getInfoLabel("System.Memory(free)"), 1024)
    total_mb = cache_tuner.parse_memory_mb(xbmc.getInfoLabel("System.Memory(total)"), 2048)
    profile = cache_tuner.recommend_cache_profile(
        free_ram_mb=free_mb,
        total_ram_mb=total_mb,
        measured_mbps=measured_mbps,
        max_ram_percent=_ram_percent(),
    )

    build_ver = xbmc.getInfoLabel("System.BuildVersion")
    major = cache_tuner.parse_kodi_major_version(build_ver)
    mode_note = "Kodi 21+ Settings API" if major >= 21 else "advancedsettings.xml"

    summary = (
        f"{source_label}: {profile['measured_mbps']} Mbps ({profile['tier']})\n"
        f"RAM Free/Total: {free_mb} / {total_mb} MB\n"
        f"Recommended: {profile['memorysize_mb']} MB cache · buffermode={profile['buffermode']} · "
        f"readfactor={profile['readfactor']}\n"
        f"Apply via {mode_note}?"
    )
    if not DIALOG.yesno("Recommended Cache Profile", summary):
        return

    if major >= 21:
        res = cache_tuner.apply_kodi21_cache_settings(profile)
        if res["errors"]:
            DIALOG.ok("Partial Apply", "\n".join(res["errors"]))
        else:
            DIALOG.ok("Cache Updated", "Applied Kodi 21+ cache settings immediately.")
    else:
        xml_path = os.path.join(cache_tuner.translate_path("special://userdata/"), "advancedsettings.xml")
        cache_tuner.merge_advancedsettings_xml(xml_path, profile, make_backup=True)
        DIALOG.ok(
            "Cache Saved",
            f"Updated {xml_path}\nRestart Kodi for advancedsettings.xml changes to take effect.",
        )


def _run_http_benchmark() -> None:
    url = (ADDON.getSetting("http_test_url") or "").strip() or "https://speed.cloudflare.com/__down?bytes=26214400"
    cap = _cap_seconds()
    progress = xbmcgui.DialogProgress()
    progress.create("HTTP Speed Benchmark", f"Testing throughput to:\n{url}")

    def on_prog(pct, nbytes, elapsed):
        if progress.iscanceled():
            return False
        mbps = (nbytes * 8.0) / (max(0.1, elapsed) * 1_000_000.0)
        progress.update(pct, f"Downloaded {nbytes / (1024 * 1024):.1f} MB ({mbps:.1f} Mbps)")
        return True

    try:
        result = cache_tuner.benchmark_http(url, max_seconds=cap, progress_cb=on_prog)
    except Exception as exc:
        progress.close()
        DIALOG.ok("HTTP Test Failed", f"Could not complete speed test:\n{exc}")
        return
    progress.close()

    if result["cancelled"]:
        return
    _offer_apply_profile(result["mbps"], f"HTTP ({result['latency_ms']} ms)")


def _run_vfs_benchmark() -> None:
    file_path = DIALOG.browse(1, "Select a video file on your NAS / SMB / NFS share", "video")
    if not file_path:
        return
    cap = _cap_seconds()
    progress = xbmcgui.DialogProgress()
    progress.create("NAS / VFS Speed Test", "Reading test sample via Kodi VFS...")

    def on_prog(pct, nbytes, elapsed):
        if progress.iscanceled():
            return False
        mbps = (nbytes * 8.0) / (max(0.1, elapsed) * 1_000_000.0)
        progress.update(pct, f"Read {nbytes / (1024 * 1024):.1f} MB ({mbps:.1f} Mbps)")
        return True

    try:
        result = cache_tuner.benchmark_vfs(file_path, max_seconds=cap, progress_cb=on_prog)
    except Exception as exc:
        progress.close()
        DIALOG.ok("VFS Test Failed", f"Could not read file:\n{exc}")
        return
    progress.close()

    if result["cancelled"] or result["bytes"] == 0:
        return
    _offer_apply_profile(result["mbps"], "NAS / Share")


def _show_status() -> None:
    free_mb = cache_tuner.parse_memory_mb(xbmc.getInfoLabel("System.Memory(free)"), 0)
    total_mb = cache_tuner.parse_memory_mb(xbmc.getInfoLabel("System.Memory(total)"), 0)
    build_ver = xbmc.getInfoLabel("System.BuildVersion")
    major = cache_tuner.parse_kodi_major_version(build_ver)

    if major >= 21:
        meta = cache_tuner.get_kodi21_settings_meta()
        lines = [f"Kodi {major} · Free RAM: {free_mb} / {total_mb} MB"]
        for key in cache_tuner.KODI21_KEYS:
            val = (meta.get(key) or {}).get("value", "N/A")
            lines.append(f"• {key}: {val}")
        DIALOG.ok("Current Cache Status", "\n".join(lines))
    else:
        xml_path = os.path.join(cache_tuner.translate_path("special://userdata/"), "advancedsettings.xml")
        exists = "Present" if os.path.isfile(xml_path) else "Not created yet"
        DIALOG.ok(
            "Current Cache Status",
            f"Kodi {major} · Free RAM: {free_mb} / {total_mb} MB\n"
            f"advancedsettings.xml: {exists}\n{xml_path}",
        )


def main() -> None:
    menu = [
        "Run Internet / HTTP Speed Test & Tune",
        "Run NAS / SMB / NFS Share Speed Test & Tune",
        "View Current RAM & Cache Status",
        "Reset Cache Settings to Kodi Defaults",
        "Addon Settings",
    ]
    idx = DIALOG.select("Network & Cache Tuner", menu)
    if idx == 0:
        _run_http_benchmark()
    elif idx == 1:
        _run_vfs_benchmark()
    elif idx == 2:
        _show_status()
    elif idx == 3:
        if DIALOG.yesno("Reset Cache", "Reset Kodi video cache settings to defaults?"):
            major = cache_tuner.parse_kodi_major_version(xbmc.getInfoLabel("System.BuildVersion"))
            xml_path = os.path.join(cache_tuner.translate_path("special://userdata/"), "advancedsettings.xml")
            cache_tuner.reset_cache_defaults(major, xml_path)
            DIALOG.ok("Reset Complete", "Cache settings restored to defaults.")
    elif idx == 4:
        ADDON.openSettings()


if __name__ == "__main__":
    main()
