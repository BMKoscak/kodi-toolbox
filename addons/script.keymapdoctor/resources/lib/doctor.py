# -*- coding: utf-8 -*-
"""TV remote keymap XML studio and credential-redacting kodi.log diagnostic analyzer."""

import os
import re
import xml.etree.ElementTree as ET

import xbmc
import xbmcvfs


MAX_ERROR_CHOICES = [25, 50, 100]

KEYMAP_PRESETS = {
    "living_room_pro": {
        "label": "Living Room Pro (Back=Stop + Colour Shortcuts)",
        "bindings": {
            "fullscreen_back_stops": True,
            "red_whattowatch": True,
            "green_subtitles": True,
            "yellow_audio": True,
            "blue_skip85": True,
        },
    },
    "minimal_back_stop": {
        "label": "Minimal (Fullscreen Back/Backspace Stops Video Only)",
        "bindings": {
            "fullscreen_back_stops": True,
            "red_whattowatch": False,
            "green_subtitles": False,
            "yellow_audio": False,
            "blue_skip85": False,
        },
    },
    "anime_colour_keys": {
        "label": "Anime Couch Mode (Subs + Audio + Skip 85s Intro)",
        "bindings": {
            "fullscreen_back_stops": False,
            "red_whattowatch": True,
            "green_subtitles": True,
            "yellow_audio": True,
            "blue_skip85": True,
        },
    },
    "afterglow_master": {
        "label": "Afterglow + Toolbox Master Remote (Hub, Picker, SubSync, Skip85)",
        "bindings": {
            "fullscreen_back_stops": True,
            "red_toolbox_hub": True,
            "yellow_global_whattowatch": True,
            "green_subtitlesync": True,
            "blue_skip85": True,
        },
    },
}


def translate_path(path: str) -> str:
    fn = getattr(xbmcvfs, "translatePath", None) or getattr(xbmc, "translatePath", None)
    return fn(path) if fn else path


def generate_keymap_xml(bindings: dict) -> str:
    """Build valid Kodi keymap XML for global & FullscreenVideo contexts."""
    root = ET.Element("keymap")

    glob_remote = {}
    glob_kbd = {}
    if bindings.get("red_toolbox_hub"):
        glob_remote["red"] = "RunScript(script.koditoolbox)"
        glob_kbd["f1"] = "RunScript(script.koditoolbox)"
    elif bindings.get("red_whattowatch"):
        glob_remote["red"] = "RunScript(script.whattowatch)"
        glob_kbd["f1"] = "RunScript(script.whattowatch)"
    if bindings.get("yellow_global_whattowatch"):
        glob_remote["yellow"] = "RunScript(script.whattowatch)"
        glob_kbd["f2"] = "RunScript(script.whattowatch)"

    if glob_remote or glob_kbd:
        glob = ET.SubElement(root, "global")
        if glob_remote:
            r_el = ET.SubElement(glob, "remote")
            for k, v in glob_remote.items():
                ET.SubElement(r_el, k).text = v
        if glob_kbd:
            k_el = ET.SubElement(glob, "keyboard")
            for k, v in glob_kbd.items():
                ET.SubElement(k_el, k).text = v

    fs_remote = {}
    fs_kbd = {}
    if bindings.get("fullscreen_back_stops"):
        fs_remote["back"] = "Stop"
        fs_kbd["backspace"] = "Stop"
    if bindings.get("green_subtitlesync"):
        fs_remote["green"] = "RunScript(script.subtitlesync)"
        fs_kbd["f3"] = "RunScript(script.subtitlesync)"
    elif bindings.get("green_subtitles"):
        fs_remote["green"] = "NextSubtitle"
        fs_kbd["f2"] = "NextSubtitle"
    if bindings.get("yellow_audio"):
        fs_remote["yellow"] = "AudioNextLanguage"
        fs_kbd["f3"] = "AudioNextLanguage"
    if bindings.get("blue_skip85"):
        fs_remote["blue"] = "Seek(85)"
        fs_kbd["f4"] = "Seek(85)"

    if fs_remote or fs_kbd:
        fs = ET.SubElement(root, "FullscreenVideo")
        if fs_remote:
            r_el = ET.SubElement(fs, "remote")
            for k, v in fs_remote.items():
                ET.SubElement(r_el, k).text = v
        if fs_kbd:
            k_el = ET.SubElement(fs, "keyboard")
            for k, v in fs_kbd.items():
                ET.SubElement(k_el, k).text = v

    if hasattr(ET, "indent"):
        ET.indent(root, space="  ")
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n"


def install_keymap(userdata_dir: str, bindings: dict) -> str:
    keymaps_dir = os.path.join(userdata_dir, "keymaps")
    os.makedirs(keymaps_dir, exist_ok=True)
    out_path = os.path.join(keymaps_dir, "toolbox-keymap.xml")
    xml_text = generate_keymap_xml(bindings)
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(xml_text)
    xbmc.executebuiltin("Action(reloadkeymaps)")
    return out_path


def remove_keymap(userdata_dir: str) -> bool:
    out_path = os.path.join(userdata_dir, "keymaps", "toolbox-keymap.xml")
    if os.path.isfile(out_path):
        os.remove(out_path)
        xbmc.executebuiltin("Action(reloadkeymaps)")
        return True
    return False


_CRED_URL_RE = re.compile(r"([a-zA-Z][a-zA-Z0-9+.\-]*://)([^:@/\s]+):([^@/\s]+)@")
_QUERY_SECRET_RE = re.compile(r"((?:api_key|apikey|token|password|passwd|secret|auth)=)([^&\s\"']+)", re.I)


def redact_log_text(text: str) -> str:
    """Scrub embedded credentials, passwords, API keys, and tokens from log text."""
    scrubbed = _CRED_URL_RE.sub(r"\1<redacted>@", text or "")
    scrubbed = _QUERY_SECRET_RE.sub(r"\1<redacted>", scrubbed)
    return scrubbed


def analyze_kodi_log(log_text: str, max_entries: int = 50, redact: bool = True) -> dict:
    """Extract errors, tracebacks, and category counts from kodi.log text."""
    cleaned = redact_log_text(log_text) if redact else (log_text or "")
    lines = cleaned.splitlines()
    entries = []
    categories = {"python_addon": 0, "network": 0, "database": 0, "playback": 0, "other": 0}

    i = 0
    while i < len(lines):
        ln = lines[i]
        upper = ln.upper()
        is_err = (" ERROR:" in upper or " CRITICAL:" in upper or "EXCEPTION" in upper or "TRACEBACK (MOST RECENT CALL LAST)" in upper)
        if is_err:
            block = [ln]
            if "TRACEBACK" in upper:
                j = i + 1
                while j < len(lines) and (lines[j].startswith(" ") or lines[j].startswith("\t") or "Error:" in lines[j]):
                    block.append(lines[j])
                    j += 1
                i = j - 1
            joined = "\n".join(block)
            low = joined.lower()
            if "python" in low or "traceback" in low or ".py" in low:
                categories["python_addon"] += 1
            elif any(w in low for w in ("ccurl", "http", "ssl", "dns", "timed out", "smb", "nfs")):
                categories["network"] += 1
            elif any(w in low for w in ("sqlite", "database", "textures")):
                categories["database"] += 1
            elif any(w in low for w in ("videoplayer", "ffmpeg", "audio", "decoder", "dvdplayer")):
                categories["playback"] += 1
            else:
                categories["other"] += 1
            entries.append(joined)
        i += 1

    tail_entries = entries[-max_entries:] if max_entries > 0 else entries
    summary_header = (
        f"Total errors/tracebacks: {len(entries)} (showing latest {len(tail_entries)})\n"
        f"Python/Addon: {categories['python_addon']} · Network: {categories['network']} · "
        f"Database: {categories['database']} · Playback: {categories['playback']} · Other: {categories['other']}"
    )
    report = summary_header + ("\n\n" + "\n---\n".join(tail_entries) if tail_entries else "\n\nNo errors found in kodi.log!")
    return {
        "total_errors": len(entries),
        "categories": categories,
        "entries": tail_entries,
        "report": report,
    }
