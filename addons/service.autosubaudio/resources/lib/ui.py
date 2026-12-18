# -*- coding: utf-8 -*-
"""Shared interactive UI dialogs for Per-Show Audio & Subtitle Memory."""

import json

import xbmc
import xbmcaddon
import xbmcgui

from resources.lib import track_manager


def _pick_language(dialog, heading: str, allow_none: bool = False) -> str:
    items = [("__none__", "Leave / Off")] if allow_none else []
    items.extend(track_manager.COMMON_LANGUAGES)
    items.append(("__custom__", "Enter custom ISO language code (e.g. pol, tur)..."))
    labels = [lbl for _, lbl in items]
    idx = dialog.select(heading, labels)
    if idx < 0:
        return None
    code = items[idx][0]
    if code == "__none__":
        return ""
    if code == "__custom__":
        entered = dialog.input("Enter 2- or 3-letter language code")
        return track_manager.normalize_lang(entered)
    return code


def edit_show_rule(display_title: str, show_key: str = None) -> None:
    dialog = xbmcgui.Dialog()
    show_key = show_key or track_manager.normalize_show_key(display_title)
    if not show_key:
        return

    audio_lang = _pick_language(dialog, f"Preferred Audio for {display_title}", allow_none=True)
    if audio_lang is None:
        return

    sub_modes = [
        ("full", "Full Subtitles"),
        ("forced", "Forced / Signs Only"),
        ("off", "Subtitles Off"),
    ]
    m_idx = dialog.select(f"Subtitle Mode for {display_title}", [lbl for _, lbl in sub_modes])
    if m_idx < 0:
        return
    sub_mode = sub_modes[m_idx][0]

    sub_lang = ""
    if sub_mode != "off":
        sub_lang = _pick_language(dialog, f"Subtitle Language for {display_title}", allow_none=False)
        if sub_lang is None:
            return

    track_manager.upsert_rule(
        show_key,
        display_title,
        audio_lang=audio_lang,
        subtitle_lang=sub_lang,
        subtitle_mode=sub_mode,
    )
    dialog.ok(
        "Rule Saved",
        f"Show: {display_title}\nAudio: {audio_lang or 'Default'} · Subtitles: {sub_mode} ({sub_lang or 'none'})",
    )


def _manage_existing_rules(dialog) -> None:
    rules = track_manager.load_rules()
    if not rules:
        dialog.ok("Saved Show Rules", "No per-show rules saved yet.\nPlay a show and switch tracks, or add one manually.")
        return

    keys = sorted(rules.keys(), key=lambda k: rules[k].get("title", k).lower())
    labels = []
    for k in keys:
        r = rules[k]
        labels.append(
            f"{r.get('title', k)}  [Audio: {r.get('audio_lang') or 'auto'} | Sub: {r.get('subtitle_mode')} {r.get('subtitle_lang', '')}]"
        )
    idx = dialog.select("Saved Per-Show Rules", labels)
    if idx < 0:
        return
    key = keys[idx]
    rule = rules[key]
    action = dialog.select(
        rule.get("title", key),
        ["Edit Rule", "Delete Rule"],
    )
    if action == 0:
        edit_show_rule(rule.get("title", key), key)
    elif action == 1:
        track_manager.delete_rule(key)
        dialog.ok("Rule Deleted", f"Removed rule for {rule.get('title', key)}.")


def _add_from_library(dialog) -> None:
    try:
        raw = xbmc.executeJSONRPC(
            json.dumps(
                {
                    "jsonrpc": "2.0",
                    "method": "VideoLibrary.GetTVShows",
                    "params": {"properties": ["title"], "sort": {"method": "title"}},
                    "id": 1,
                }
            )
        )
        shows = json.loads(raw or "{}").get("result", {}).get("tvshows", [])
    except Exception:
        shows = []

    if not shows:
        dialog.ok("Library TV Shows", "No TV shows found in your Kodi library.")
        return
    titles = [s.get("title") or s.get("label") for s in shows]
    idx = dialog.select("Select TV Show", titles)
    if idx >= 0:
        edit_show_rule(titles[idx])


def _apply_quick_preset(dialog) -> None:
    presets = [
        ("Anime (Japanese Audio + English Full Subs)", "jpn", "eng", "full"),
        ("Original Foreign (No Audio Override + English Full Subs)", "", "eng", "full"),
        ("English + Forced Signs Only", "eng", "eng", "forced"),
        ("English + Subtitles Off", "eng", "", "off"),
    ]
    p_idx = dialog.select("Choose Quick Preset", [p[0] for p in presets])
    if p_idx < 0:
        return
    name = dialog.input("Enter TV Show Title for Preset")
    if not name:
        return
    _, a_lang, s_lang, s_mode = presets[p_idx]
    key = track_manager.normalize_show_key(name)
    track_manager.upsert_rule(key, name, audio_lang=a_lang, subtitle_lang=s_lang, subtitle_mode=s_mode)
    dialog.ok("Preset Applied", f"{name}\nAudio: {a_lang or 'auto'} · Sub: {s_mode} ({s_lang or 'none'})")


def _export_import_rules(dialog) -> None:
    import os
    import xbmcgui as _xg
    action = dialog.select("Export / Import Rules JSON", ["Export rules.json to folder", "Import rules.json from file"])
    if action == 0:
        dest_dir = dialog.browse(3, "Choose export folder", "files")
        if not dest_dir:
            return
        rules = track_manager.load_rules()
        out_path = os.path.join(dest_dir, "autosubaudio-rules.json")
        track_manager.save_rules(rules, out_path)
        dialog.ok("Export Complete", f"Exported {len(rules)} rules to:\n{out_path}")
    elif action == 1:
        src_file = dialog.browse(1, "Select rules JSON file", "files", ".json")
        if not src_file:
            return
        imported = track_manager.load_rules(src_file)
        if not imported:
            dialog.ok("Import Failed", "No valid rules found in that JSON file.")
            return
        merged = track_manager.load_rules()
        merged.update(imported)
        track_manager.save_rules(merged)
        dialog.ok("Import Complete", f"Imported {len(imported)} rules (total: {len(merged)}).")


def run_main_menu() -> None:
    addon = xbmcaddon.Addon()
    dialog = xbmcgui.Dialog()
    menu = [
        "View / Edit Saved Show Rules",
        "Add Rule from Library TV Shows",
        "Add Rule by Show Name",
        "Apply Quick Preset (Anime / Foreign / Forced)",
        "Export / Import Rules JSON",
        "Clear All Saved Rules",
        "Addon Settings",
    ]
    idx = dialog.select("Audio & Subtitle Memory", menu)
    if idx == 0:
        _manage_existing_rules(dialog)
    elif idx == 1:
        _add_from_library(dialog)
    elif idx == 2:
        name = dialog.input("Enter TV Show Title")
        if name:
            edit_show_rule(name)
    elif idx == 3:
        _apply_quick_preset(dialog)
    elif idx == 4:
        _export_import_rules(dialog)
    elif idx == 5:
        if dialog.yesno("Clear All Rules", "Delete all saved per-show audio & subtitle rules?"):
            track_manager.save_rules({})
            dialog.ok("Cleared", "All per-show rules have been cleared.")
    elif idx == 6:
        addon.openSettings()
