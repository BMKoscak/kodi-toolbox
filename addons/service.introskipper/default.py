# -*- coding: utf-8 -*-
"""Interactive UI manager for Smart Intro & Credits Skipper."""

import xbmc
import xbmcaddon
import xbmcgui

from resources.lib import skip_engine


ADDON = xbmcaddon.Addon()
DIALOG = xbmcgui.Dialog()


def _default_intro_len() -> int:
    try:
        idx = int(ADDON.getSetting("default_intro_len_sec") or "1")
        return skip_engine.INTRO_LEN_CHOICES[idx]
    except (ValueError, IndexError):
        return 85


def _mark_current_or_named() -> None:
    player = xbmc.Player()
    playing_show = xbmc.getInfoLabel("VideoPlayer.TVShowTitle") if player.isPlayingVideo() else ""
    title = playing_show or DIALOG.input("Enter TV / Anime Show Title")
    if not title:
        return
    default_len = _default_intro_len()
    start_sec = 0.0
    if playing_show:
        try:
            start_sec = max(0.0, float(player.getTime()))
        except Exception:
            start_sec = 0.0
    end_raw = DIALOG.input(f"Intro end time in seconds (e.g. {int(start_sec + default_len)})", defaultt=str(int(start_sec + default_len)))
    if not end_raw:
        return
    try:
        end_sec = float(end_raw)
    except ValueError:
        DIALOG.ok("Invalid Time", "Please enter a numeric end time in seconds.")
        return
    key = skip_engine.normalize_show_key(title)
    skip_engine.save_show_intro(key, title, start_sec, end_sec)
    DIALOG.ok("Intro Rule Saved", f"Show: {title}\nSkip window: {int(start_sec)}s → {int(end_sec)}s")


def _quick_anime_rule() -> None:
    title = DIALOG.input("Enter Show Title for 0s → 85s Intro Rule")
    if not title:
        return
    key = skip_engine.normalize_show_key(title)
    skip_engine.save_show_intro(key, title, 0.0, 85.0)
    DIALOG.ok("Anime Intro Preset Saved", f"{title}: 0s → 85s")


def _manage_rules() -> None:
    rules = skip_engine.load_show_intros()
    if not rules:
        DIALOG.ok("Intro Skip Rules", "No per-show intro rules saved yet.")
        return
    keys = sorted(rules.keys(), key=lambda k: rules[k].get("title", k).lower())
    labels = [f"{rules[k]['title']} ({int(rules[k]['start'])}s → {int(rules[k]['end'])}s)" for k in keys]
    idx = DIALOG.select("Saved Intro Skip Rules", labels)
    if idx < 0:
        return
    key = keys[idx]
    if DIALOG.yesno("Delete Rule?", f"Remove intro rule for:\n{rules[key]['title']}?"):
        skip_engine.delete_show_intro(key)
        DIALOG.ok("Deleted", "Intro rule removed.")


def main() -> None:
    menu = [
        "Mark Intro Skip Window for Current / Named Show",
        "Quick +85s Anime Intro Rule for Show",
        "View / Delete Saved Intro Rules",
        "Addon Settings",
    ]
    idx = DIALOG.select("Smart Intro & Credits Skipper", menu)
    if idx == 0:
        _mark_current_or_named()
    elif idx == 1:
        _quick_anime_rule()
    elif idx == 2:
        _manage_rules()
    elif idx == 3:
        ADDON.openSettings()


if __name__ == "__main__":
    main()
