# -*- coding: utf-8 -*-
"""Core installer, zip verifier, bundle resolver & health report for Kodi Toolbox Hub."""

import io
import json
import os
import posixpath
import shutil
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

AFTERGLOW_REPO_ID = "repository.afterglow"
AFTERGLOW_SKIN_ID = "skin.afterglow"
AFTERGLOW_PRIMARY_ZIP = "https://thebenn.me/kodi-toolbox/repository.afterglow-1.0.0.zip"
AFTERGLOW_FALLBACK_ZIP = (
    "https://raw.githubusercontent.com/BMKoscak/afterglow/main/docs/kodi-repo/repository.afterglow-1.0.0.zip"
)

TOOLBOX_ADDONS = (
    ("script.koditoolbox", "Kodi Toolbox Hub & Afterglow Setup", "hub", "1-click Afterglow setup, bundles & launcher"),
    ("script.whattowatch", "What to Watch Randomizer", "playback", "Spotlight Card, Double Feature & PVR spinner"),
    ("script.quickbackup", "Quick Settings Backup & Restore", "maintenance", "SHA-256 backups, Afterglow snapshot & SMB/NFS"),
    ("service.autosubaudio", "Per-Show Audio & Subtitle Memory", "playback", "Auto-learn per-show audio & subtitle preferences"),
    ("service.introskipper", "Smart Intro & Credits Skipper", "playback", "EDL, chapters.xml & +85s anime skip + Binge Guard"),
    ("script.subtitlesync", "Subtitle Sync & SRT Cleaner", "playback", "Timing shift, FPS rescale, UTF-8/CP1250 & ad strip"),
    ("service.webhookbridge", "Smart Home & Phone Remote Bridge", "remote", "Home Assistant / Discord webhooks & LAN remote"),
    ("script.keymapdoctor", "Remote Keymap Studio & Log Doctor", "remote", "1-click CEC remote presets & redacted kodi.log"),
    ("script.netcachetuner", "Network & Cache Tuner", "maintenance", "NAS/HTTP jitter benchmark & Kodi 19-22 cache writer"),
    ("script.kodicleaner", "Storage & Thumbnail Cleaner", "maintenance", "Read-only Textures13.db orphan cleaner"),
    ("script.librarydoctor", "Library & Artwork Doctor", "maintenance", "NAS-safe dead file guard, dupes & artwork audit"),
    ("plugin.video.publicfeeds", "Public Feeds & Archive Browser", "media", "Internet Archive, NASA, TWiT HD & OPML feeds"),
    ("plugin.video.fastbrowser", "Fast In-Kodi Web & Video Browser", "media", "Search, HLS quality picker & Reader View"),
)

SERVICE_ADDONS = (
    "service.autosubaudio",
    "service.introskipper",
    "service.webhookbridge",
)

BUNDLE_PROFILES = {
    "afterglow_living_room": {
        "label": "Afterglow Living Room Pack",
        "description": "Afterglow Repository + Spotlight Randomizer, Backup, Keymaps & Subtitle Sync",
        "addons": [
            AFTERGLOW_REPO_ID,
            "script.whattowatch",
            "script.quickbackup",
            "script.keymapdoctor",
            "script.subtitlesync",
        ],
    },
    "binge_anime": {
        "label": "Anime & Series Binge Pack",
        "description": "Auto Audio/Sub Memory, Intro Skipper (+85s), Subtitle Sync & What to Watch",
        "addons": [
            "service.autosubaudio",
            "service.introskipper",
            "script.subtitlesync",
            "script.whattowatch",
        ],
    },
    "nas_performance": {
        "label": "4K NAS & Maintenance Pack",
        "description": "Cache Tuner, Storage Cleaner, Library & Artwork Doctor + Quick Backup",
        "addons": [
            "script.netcachetuner",
            "script.kodicleaner",
            "script.librarydoctor",
            "script.quickbackup",
        ],
    },
    "cord_cutter_smart": {
        "label": "Streaming, Web & Smart Home Pack",
        "description": "Public Feeds, Fast In-Kodi Browser & Smart Home Webhook / Phone Remote",
        "addons": [
            "plugin.video.publicfeeds",
            "plugin.video.fastbrowser",
            "service.webhookbridge",
        ],
    },
    "complete_suite": {
        "label": "Complete Kodi Toolbox Suite",
        "description": "All 12 sibling Toolbox add-ons + official Afterglow Repository",
        "addons": [AFTERGLOW_REPO_ID] + [spec[0] for spec in TOOLBOX_ADDONS if spec[0] != "script.koditoolbox"],
    },
}


def extract_addon_zip_safely(zip_bytes: bytes, addons_root: str, expected_addon_id: str) -> str:
    """Validate and extract a Kodi addon zip strictly into addons_root/<expected_addon_id>/."""
    if not expected_addon_id or "/" in expected_addon_id or "\\" in expected_addon_id or ".." in expected_addon_id:
        raise ValueError(f"Invalid addon id: {expected_addon_id!r}")

    prefix = f"{expected_addon_id}/"
    xml_member = f"{prefix}addon.xml"
    dest_root = os.path.abspath(addons_root)
    target_dir = os.path.abspath(os.path.join(dest_root, expected_addon_id))
    staging_dir = os.path.abspath(os.path.join(dest_root, f".{expected_addon_id}.staging"))

    if os.path.commonpath([dest_root, target_dir]) != dest_root:
        raise ValueError("Resolved target directory escapes addons root")

    with zipfile.ZipFile(io.BytesIO(zip_bytes), "r") as zf:
        infos = zf.infolist()
        if not infos:
            raise ValueError("Zip archive is empty")

        names = set()
        for info in infos:
            raw_name = info.filename
            if "\\" in raw_name or raw_name.startswith("/"):
                raise ValueError(f"Unsafe zip member path: {raw_name}")
            norm = posixpath.normpath(raw_name)
            if norm.startswith("../") or norm == ".." or norm.startswith("/"):
                raise ValueError(f"Zip-slip path rejected: {raw_name}")
            if not raw_name.startswith(prefix):
                raise ValueError(f"Unexpected zip root for {raw_name}; expected {prefix}")
            rel = norm[len(prefix):] if norm.startswith(prefix) else ""
            if ".." in rel.split("/"):
                raise ValueError(f"Path traversal rejected: {raw_name}")
            names.add(raw_name)

        if xml_member not in names:
            raise ValueError(f"Missing required {xml_member} in archive")

        addon_xml_bytes = zf.read(xml_member)
        root = ET.fromstring(addon_xml_bytes)
        found_id = root.attrib.get("id", "")
        if found_id != expected_addon_id:
            raise ValueError(f"addon.xml id '{found_id}' != expected '{expected_addon_id}'")

        if os.path.exists(staging_dir):
            shutil.rmtree(staging_dir)
        os.makedirs(staging_dir, exist_ok=True)
        try:
            for info in infos:
                if info.is_dir():
                    continue
                rel_path = info.filename[len(prefix):]
                if not rel_path:
                    continue
                out_path = os.path.abspath(os.path.join(staging_dir, *rel_path.split("/")))
                if os.path.commonpath([staging_dir, out_path]) != staging_dir:
                    raise ValueError(f"Extracted path escapes staging directory: {info.filename}")
                os.makedirs(os.path.dirname(out_path), exist_ok=True)
                with zf.open(info, "r") as src, open(out_path, "wb") as dst:
                    shutil.copyfileobj(src, dst)

            if os.path.exists(target_dir):
                shutil.rmtree(target_dir)
            os.makedirs(dest_root, exist_ok=True)
            shutil.move(staging_dir, target_dir)
        except Exception:
            if os.path.exists(staging_dir):
                shutil.rmtree(staging_dir, ignore_errors=True)
            raise

    return target_dir


def _jsonrpc_call(xbmc_mod, method: str, params: dict = None) -> dict:
    payload = {"jsonrpc": "2.0", "id": 1, "method": method}
    if params is not None:
        payload["params"] = params
    try:
        raw = xbmc_mod.executeJSONRPC(json.dumps(payload))
        return json.loads(raw) if raw else {}
    except Exception:
        return {}


def bootstrap_afterglow_repo_from_zip(
    addons_root: str,
    urls: list = None,
    opener=None,
    xbmc_mod=None,
    timeout: int = 15,
) -> dict:
    """Download, verify, extract, and enable repository.afterglow from hosted zip."""
    candidates = [u.strip() for u in (urls or [AFTERGLOW_PRIMARY_ZIP, AFTERGLOW_FALLBACK_ZIP]) if u and u.strip()]
    if AFTERGLOW_FALLBACK_ZIP not in candidates:
        candidates.append(AFTERGLOW_FALLBACK_ZIP)
    fetch = opener or urllib.request.urlopen

    last_error = "No URLs configured"
    for url in candidates:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Kodi-Toolbox-Hub/3.0.0"})
            with fetch(req, timeout=timeout) as resp:
                data = resp.read()
            extracted = extract_addon_zip_safely(data, addons_root, AFTERGLOW_REPO_ID)
            if xbmc_mod is not None:
                xbmc_mod.executebuiltin("UpdateLocalAddons")
                _jsonrpc_call(
                    xbmc_mod,
                    "Addons.SetAddonEnabled",
                    {"addonid": AFTERGLOW_REPO_ID, "enabled": True},
                )
                xbmc_mod.executebuiltin("UpdateAddonRepos")
            return {"ok": True, "url": url, "path": extracted, "error": ""}
        except Exception as exc:
            last_error = f"{url}: {exc}"

    return {"ok": False, "url": "", "path": "", "error": last_error}


def resolve_bundle_plan(profile_key: str, installed_ids: set) -> dict:
    """Return missing vs already-installed addon IDs for a curated bundle profile."""
    profile = BUNDLE_PROFILES.get(profile_key)
    if not profile:
        raise KeyError(f"Unknown bundle profile: {profile_key}")
    installed = set(installed_ids or ())
    to_install = [aid for aid in profile["addons"] if aid not in installed]
    already = [aid for aid in profile["addons"] if aid in installed]
    return {
        "key": profile_key,
        "label": profile["label"],
        "description": profile["description"],
        "to_install": to_install,
        "already_installed": already,
    }


def parse_kodi_major(build_version: str) -> int:
    """Extract major Kodi version integer from System.BuildVersion label."""
    text = str(build_version or "").strip()
    digits = []
    for ch in text:
        if ch.isdigit():
            digits.append(ch)
        elif digits:
            break
    return int("".join(digits)) if digits else 0


def install_afterglow_flow(
    dialog,
    addons_root: str,
    kodi_major: int,
    xbmc_mod,
    custom_zip_url: str = "",
    auto_prompt_skin_switch: bool = True,
) -> dict:
    """Guided 1-click flow to install repository.afterglow, skin.afterglow & optionally switch skin."""
    has_repo = bool(xbmc_mod.getCondVisibility(f"System.HasAddon({AFTERGLOW_REPO_ID})"))
    has_skin = bool(xbmc_mod.getCondVisibility(f"System.HasAddon({AFTERGLOW_SKIN_ID})"))
    actions_taken = []

    if not has_repo:
        choice = dialog.yesnocustom(
            "Install Afterglow Repository",
            "Afterglow Repository (repository.afterglow) is not installed yet.\n"
            "Choose how to install it now:",
            customlabel="Direct Zip Download",
            nolabel="Cancel",
            yeslabel="From Kodi Toolbox",
        )
        if choice == 1:
            xbmc_mod.executebuiltin(f"InstallAddon({AFTERGLOW_REPO_ID})")
            xbmc_mod.executebuiltin("UpdateAddonRepos")
            actions_taken.append("queued_repo_install")
        elif choice == 2:
            urls = [custom_zip_url, AFTERGLOW_PRIMARY_ZIP, AFTERGLOW_FALLBACK_ZIP]
            res = bootstrap_afterglow_repo_from_zip(addons_root, urls=urls, xbmc_mod=xbmc_mod)
            if not res["ok"]:
                dialog.ok("Could not install Afterglow Repository", res["error"])
                return {"ok": False, "actions": actions_taken, "error": res["error"]}
            actions_taken.append("bootstrapped_repo_zip")
            has_repo = True
        else:
            return {"ok": False, "actions": actions_taken, "error": "cancelled"}
    else:
        xbmc_mod.executebuiltin("UpdateAddonRepos")
        actions_taken.append("repo_already_installed")

    if kodi_major and kodi_major < 20:
        dialog.ok(
            "Afterglow Skin Requires Kodi 20+",
            f"Afterglow Repository is ready, but skin.afterglow requires Kodi 20 Nexus or newer (detected Kodi {kodi_major}).",
        )
        return {"ok": True, "actions": actions_taken, "error": ""}

    if not has_skin:
        if dialog.yesno(
            "Install Afterglow Skin?",
            "Afterglow Repository is ready!\n"
            "Queue installation of skin.afterglow (Late Show skin, screensaver, sounds & icons)?",
        ):
            xbmc_mod.executebuiltin(f"InstallAddon({AFTERGLOW_SKIN_ID})")
            actions_taken.append("queued_skin_install")
    else:
        actions_taken.append("skin_already_installed")
        if auto_prompt_skin_switch:
            active_skin = xbmc_mod.getInfoLabel("Skin.CurrentTheme") or ""
            is_active = bool(xbmc_mod.getCondVisibility("Skin.HasSetting(Afterglow.Installed)"))
            if not is_active and dialog.yesno(
                "Switch Active Skin to Afterglow?",
                f"skin.afterglow is already installed (current theme: {active_skin or 'default'}).\n"
                "Switch Kodi's active skin to Afterglow now?",
            ):
                _jsonrpc_call(
                    xbmc_mod,
                    "Settings.SetSettingValue",
                    {"setting": "lookandfeel.skin", "value": AFTERGLOW_SKIN_ID},
                )
                actions_taken.append("switched_skin")

    return {"ok": True, "actions": actions_taken, "error": ""}


def format_mb(num_bytes: int) -> str:
    return f"{(num_bytes or 0) / (1024 * 1024):.1f} MB"


def build_health_report(env_info: dict) -> str:
    """Format a concise diagnostic summary for Kodi Toolbox Hub."""
    installed = set(env_info.get("installed_ids") or ())
    toolbox_ids = [spec[0] for spec in TOOLBOX_ADDONS]
    installed_count = sum(1 for aid in toolbox_ids if aid in installed)
    repo_status = "Installed" if AFTERGLOW_REPO_ID in installed else "Not Installed"
    skin_status = "Installed" if AFTERGLOW_SKIN_ID in installed else "Not Installed"
    active_skin = env_info.get("active_skin") or "Unknown"

    svc_lines = []
    for svc in SERVICE_ADDONS:
        state = "Enabled/Installed" if svc in installed else "Not Installed"
        svc_lines.append(f"  • {svc}: {state}")

    lines = [
        "KODI TOOLBOX v3.0.0 — SYSTEM & AFTERGLOW HEALTH",
        "=" * 46,
        f"Kodi Build       : {env_info.get('build_version') or 'Unknown'}",
        f"Active Skin      : {active_skin}",
        f"Afterglow Repo   : {repo_status} ({AFTERGLOW_REPO_ID})",
        f"Afterglow Skin   : {skin_status} ({AFTERGLOW_SKIN_ID})",
        f"Toolbox Suite    : {installed_count} / {len(toolbox_ids)} installed",
        f"Free Memory      : {env_info.get('free_memory') or 'Unknown'}",
        f"Packages Cache   : {format_mb(env_info.get('packages_bytes', 0))}",
        f"Temp Directory   : {format_mb(env_info.get('temp_bytes', 0))}",
        "",
        "Background Services:",
        *svc_lines,
        "",
        "Tip: Use 'Afterglow Setup' to install/switch Afterglow,",
        "or 'Storage & Thumbnail Cleaner' to reclaim cache MB.",
    ]
    return "\n".join(lines)
