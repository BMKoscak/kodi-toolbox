# -*- coding: utf-8 -*-
"""Background Kodi service for Smart Intro & Credits Skipper + Idle Binge Guard."""

import os

import xbmc
import xbmcaddon
import xbmcgui
import xbmcvfs

from resources.lib import skip_engine


def _read_vfs_text(path: str) -> str:
    try:
        if not xbmcvfs.exists(path):
            return ""
        vf = xbmcvfs.File(path, "r")
        try:
            raw = vf.read()
            return raw.decode("utf-8", errors="replace") if isinstance(raw, bytes) else str(raw)
        finally:
            vf.close()
    except Exception:
        return ""


class SkipperPlayer(xbmc.Player):
    def __init__(self, addon: xbmcaddon.Addon):
        super().__init__()
        self.addon = addon
        self.segments = []
        self.handled_segments = set()
        self.binge_guard = skip_engine.BingeGuard(self._binge_threshold())

    def _setting_bool(self, key: str, default: bool = True) -> bool:
        val = self.addon.getSetting(key)
        return default if val == "" else val.lower() == "true"

    def _binge_threshold(self) -> int:
        try:
            idx = int(self.addon.getSetting("idle_binge_episodes") or "2")
            return skip_engine.BINGE_THRESHOLDS[idx]
        except (ValueError, IndexError):
            return 4

    def _auto_skip(self) -> bool:
        return (self.addon.getSetting("skip_behavior") or "0") == "1"

    def onAVStarted(self) -> None:
        self.segments = []
        self.handled_segments = set()
        self.binge_guard.threshold = self._binge_threshold()
        if not self._setting_bool("enable_skipper", True):
            return

        show_title = xbmc.getInfoLabel("VideoPlayer.TVShowTitle")
        if show_title and self.binge_guard.on_episode_started():
            if not xbmcgui.Dialog().yesno("Still Watching?", f"You've watched {self.binge_guard.consecutive} episodes in a row.\nContinue playback?"):
                self.pause()
                self.binge_guard.reset()
                return
            self.binge_guard.reset()

        filepath = xbmc.getInfoLabel("Player.Filenameandpath") or ""
        total_dur = 0.0
        try:
            total_dur = float(self.getTotalTime() or 0.0)
        except Exception:
            pass

        if filepath:
            stem = os.path.splitext(filepath)[0]
            edl_text = _read_vfs_text(stem + ".edl")
            if edl_text:
                self.segments.extend(skip_engine.parse_edl(edl_text, total_duration=total_dur))
            chap_text = _read_vfs_text(stem + ".chapters.xml")
            if chap_text:
                self.segments.extend(skip_engine.parse_chapters_xml(chap_text))

        if not self.segments and show_title:
            rules = skip_engine.load_show_intros()
            rule = rules.get(skip_engine.normalize_show_key(show_title))
            if rule:
                self.segments.append(
                    {
                        "start": float(rule.get("start", 0.0)),
                        "end": float(rule.get("end", 85.0)),
                        "kind": "intro",
                        "label": f"Skip {rule.get('title', show_title)} Intro",
                    }
                )

    def poll(self) -> None:
        if not self.segments or not self._setting_bool("enable_skipper", True):
            return
        if not self.isPlayingVideo():
            self.segments = []
            return
        try:
            pos = float(self.getTime())
        except Exception:
            return
        seg = skip_engine.find_active_segment(self.segments, pos)
        if not seg:
            return
        sig = (seg["start"], seg["end"])
        if sig in self.handled_segments:
            return
        self.handled_segments.add(sig)

        if self._auto_skip():
            self.seekTime(float(seg["end"]))
            xbmcgui.Dialog().notification("Intro Skipper", f"Skipped {seg['kind']}", xbmcgui.NOTIFICATION_INFO, 2000)
        else:
            dur = int(round(seg["end"] - pos))
            if xbmcgui.Dialog().yesno(seg.get("label", "Skip Segment"), f"Skip {seg['kind']} ({dur}s remaining)?"):
                self.seekTime(float(seg["end"]))


def run_service() -> None:
    addon = xbmcaddon.Addon()
    monitor = xbmc.Monitor()
    player = SkipperPlayer(addon)
    while not monitor.abortRequested():
        if monitor.waitForAbort(1.5):
            break
        player.poll()


if __name__ == "__main__":
    run_service()
