# -*- coding: utf-8 -*-
"""Background Kodi service for Smart Home Webhooks and LAN Phone Remote."""

import json
import threading
import urllib.parse

import xbmc
import xbmcaddon
import xbmcgui

from resources.lib import bridge


def _jsonrpc(method: str, params: dict = None) -> dict:
    payload = {"jsonrpc": "2.0", "method": method, "id": 1}
    if params is not None:
        payload["params"] = params
    try:
        raw = xbmc.executeJSONRPC(json.dumps(payload))
        return json.loads(raw or "{}").get("result", {})
    except Exception:
        return {}


class BridgePlayer(xbmc.Player):
    def __init__(self, addon: xbmcaddon.Addon):
        super().__init__()
        self.addon = addon
        self.last_item = {}

    def _setting_bool(self, key: str, default: bool = False) -> bool:
        val = self.addon.getSetting(key)
        return default if val == "" else val.lower() == "true"

    def _timeout(self) -> int:
        try:
            idx = int(self.addon.getSetting("webhook_timeout_sec") or "1")
            return bridge.TIMEOUT_CHOICES[idx]
        except (ValueError, IndexError):
            return 5

    def _fire(self, event: str, item: dict = None) -> None:
        if not self._setting_bool("enable_webhooks", True):
            return
        urls = [self.addon.getSetting("webhook_url_1"), self.addon.getSetting("webhook_url_2")]
        if not any((u or "").strip() for u in urls):
            return
        item = item or self.last_item
        if self._setting_bool("movies_only_mode", False) and (item.get("type") or "").lower() != "movie":
            return
        dev = xbmc.getInfoLabel("System.FriendlyName") or "Kodi"
        payload = bridge.build_webhook_payload(event, item, device_name=dev)
        t = threading.Thread(
            target=bridge.dispatch_webhooks,
            args=(urls, payload, self._timeout()),
            daemon=True,
        )
        t.start()

    def _fetch_current_item(self) -> dict:
        players = _jsonrpc("Player.GetActivePlayers")
        if isinstance(players, list) and players:
            pid = players[0].get("playerid", 1)
            res = _jsonrpc(
                "Player.GetItem",
                {"playerid": pid, "properties": ["title", "showtitle", "season", "episode", "year"]},
            )
            return res.get("item", {})
        return {}

    def onAVStarted(self) -> None:
        self.last_item = self._fetch_current_item()
        self._fire("play", self.last_item)

    def onPlayBackPaused(self) -> None:
        self._fire("pause")

    def onPlayBackResumed(self) -> None:
        self._fire("resume")

    def onPlayBackStopped(self) -> None:
        self._fire("stop")

    def onPlayBackEnded(self) -> None:
        self._fire("stop")


def _handle_remote_action(path: str, data: dict) -> dict:
    if path == "/notify":
        msg = str(data.get("message") or "Hello from Phone Remote!")
        xbmcgui.Dialog().notification("Kodi Bridge", msg, xbmcgui.NOTIFICATION_INFO, 3500)
        return {"status": "notified", "message": msg}
    if path == "/random":
        xbmc.executebuiltin("RunScript(script.whattowatch)")
        return {"status": "launched_whattowatch"}
    if path == "/play":
        url = str(data.get("url") or "").strip()
        if not url:
            return {"status": "ignored", "error": "missing_url"}
        lower = urllib.parse.urlparse(url).path.lower()
        if lower.endswith((".mp4", ".mkv", ".webm", ".m3u8", ".mpd", ".mp3")):
            xbmc.Player().play(url)
            return {"status": "playing_stream", "url": url}
        q = urllib.parse.quote(url, safe="")
        xbmc.executebuiltin(f"ActivateWindow(Videos,plugin://plugin.video.fastbrowser/?action=inspect&url={q},return)")
        return {"status": "opened_in_fastbrowser", "url": url}
    return {"status": "ok"}


def run_service() -> None:
    addon = xbmcaddon.Addon()
    monitor = xbmc.Monitor()
    _player = BridgePlayer(addon)

    server = None
    if (addon.getSetting("enable_lan_receiver") or "false").lower() == "true":
        try:
            port = int(addon.getSetting("lan_port") or "8765")
        except ValueError:
            port = 8765
        pin = addon.getSetting("lan_pin_token") or ""
        try:
            server = bridge.create_lan_server("0.0.0.0", port, pin, _handle_remote_action)
            threading.Thread(target=server.serve_forever, daemon=True).start()
        except OSError:
            server = None

    try:
        while not monitor.abortRequested():
            if monitor.waitForAbort(2.0):
                break
    finally:
        if server is not None:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    run_service()
