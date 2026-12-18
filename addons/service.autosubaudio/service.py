# -*- coding: utf-8 -*-
"""Background Kodi service for Per-Show Audio & Subtitle Memory."""

import json
import time

import xbmc
import xbmcaddon
import xbmcgui

from resources.lib import track_manager


def _jsonrpc(method: str, params: dict = None) -> dict:
    payload = {"jsonrpc": "2.0", "method": method, "id": 1}
    if params is not None:
        payload["params"] = params
    try:
        raw = xbmc.executeJSONRPC(json.dumps(payload))
        data = json.loads(raw or "{}")
        return data.get("result", {})
    except Exception:
        return {}


class AudioSubPlayer(xbmc.Player):
    def __init__(self, addon: xbmcaddon.Addon):
        super().__init__()
        self.addon = addon
        self.active_show_key = None
        self.active_show_title = ""
        self.grace_until = 0.0
        self.last_state = None

    def _setting_bool(self, key: str, default: bool = True) -> bool:
        val = self.addon.getSetting(key)
        if val == "":
            return default
        return val.lower() == "true"

    def _notify(self, message: str) -> None:
        if self._setting_bool("show_notifications", True):
            xbmcgui.Dialog().notification(
                "Audio & Sub Memory",
                message,
                xbmcgui.NOTIFICATION_INFO,
                3000,
            )

    def _get_player_snapshot(self):
        players = _jsonrpc("Player.GetActivePlayers")
        if not isinstance(players, list):
            players = players if isinstance(players, list) else []
        video_players = [p for p in players if p.get("type") == "video"]
        if not video_players:
            return None
        pid = video_players[0]["playerid"]
        item_res = _jsonrpc(
            "Player.GetItem",
            {"playerid": pid, "properties": ["showtitle", "tvshowid", "file", "title"]},
        )
        props = _jsonrpc(
            "Player.GetProperties",
            {
                "playerid": pid,
                "properties": [
                    "audiostreams",
                    "subtitles",
                    "currentaudiostream",
                    "currentsubtitle",
                    "subtitleenabled",
                ],
            },
        )
        return pid, item_res.get("item", {}), props

    def onAVStarted(self) -> None:
        if not self._setting_bool("enable_service", True):
            return
        snap = self._get_player_snapshot()
        if not snap:
            self.active_show_key = None
            self.last_state = None
            return

        pid, item, props = snap
        show_label = xbmc.getInfoLabel("VideoPlayer.TVShowTitle")
        filepath = item.get("file") or xbmc.getInfoLabel("Player.Filenameandpath")
        show_key, show_title = track_manager.derive_show_key(item, show_label, filepath)
        if not show_key:
            self.active_show_key = None
            self.last_state = None
            return

        self.active_show_key = show_key
        self.active_show_title = show_title
        self.grace_until = time.monotonic() + 4.0

        rules = track_manager.load_rules()
        rule = rules.get(show_key)
        if rule:
            audio_idx = track_manager.select_best_audio_stream(props.get("audiostreams", []), rule)
            if audio_idx is not None:
                cur_a = (props.get("currentaudiostream") or {}).get("index")
                if cur_a != audio_idx:
                    _jsonrpc("Player.SetAudioStream", {"playerid": pid, "stream": audio_idx})

            prefer_sdh = self._setting_bool("prefer_sdh", False)
            sub_choice = track_manager.select_best_subtitle_stream(
                props.get("subtitles", []), rule, prefer_sdh=prefer_sdh
            )
            if sub_choice["enabled"] and sub_choice["index"] is not None:
                _jsonrpc("Player.SetSubtitle", {"playerid": pid, "subtitle": sub_choice["index"], "enable": True})
            elif not sub_choice["enabled"]:
                _jsonrpc("Player.SetSubtitle", {"playerid": pid, "subtitle": "off"})

            self._notify(
                f"{show_title}: Audio {rule.get('audio_lang') or 'auto'} / Sub {rule.get('subtitle_mode')}"
            )
            # Re-read state after applying
            snap2 = self._get_player_snapshot()
            if snap2:
                props = snap2[2]

        self.last_state = self._extract_state(props)

    def _extract_state(self, props: dict) -> tuple:
        cur_audio = props.get("currentaudiostream") or {}
        cur_sub = props.get("currentsubtitle") or {}
        audio_lang = track_manager.normalize_lang(cur_audio.get("language", ""))
        sub_enabled = bool(props.get("subtitleenabled"))
        if not sub_enabled:
            return (audio_lang, "", "off")
        sub_lang = track_manager.normalize_lang(cur_sub.get("language", ""))
        sub_mode = "forced" if track_manager.is_forced_subtitle_stream(cur_sub) else "full"
        return (audio_lang, sub_lang, sub_mode)

    def check_auto_learn(self) -> None:
        if not self.active_show_key or not self._setting_bool("enable_service", True):
            return
        if not self._setting_bool("auto_learn", True):
            return
        if time.monotonic() < self.grace_until:
            return
        if not self.isPlayingVideo():
            self.active_show_key = None
            self.last_state = None
            return

        snap = self._get_player_snapshot()
        if not snap:
            return
        _, _, props = snap
        state = self._extract_state(props)
        if self.last_state is not None and state != self.last_state:
            audio_lang, sub_lang, sub_mode = state
            track_manager.upsert_rule(
                self.active_show_key,
                self.active_show_title,
                audio_lang=audio_lang,
                subtitle_lang=sub_lang,
                subtitle_mode=sub_mode,
            )
            self.last_state = state
            self._notify(
                f"Saved {self.active_show_title}: Audio {audio_lang or 'default'} / Sub {sub_lang or sub_mode}"
            )


def run_service() -> None:
    addon = xbmcaddon.Addon()
    monitor = xbmc.Monitor()
    player = AudioSubPlayer(addon)
    while not monitor.abortRequested():
        if monitor.waitForAbort(2.0):
            break
        player.check_auto_learn()


if __name__ == "__main__":
    run_service()
