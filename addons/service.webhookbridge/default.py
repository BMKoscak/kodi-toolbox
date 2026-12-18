# -*- coding: utf-8 -*-
"""Interactive UI manager for Smart Home & Phone Remote Bridge."""

import xbmc
import xbmcaddon
import xbmcgui

from resources.lib import bridge


ADDON = xbmcaddon.Addon()
DIALOG = xbmcgui.Dialog()


def _send_test_webhook() -> None:
    urls = [ADDON.getSetting("webhook_url_1"), ADDON.getSetting("webhook_url_2")]
    if not any((u or "").strip() for u in urls):
        DIALOG.ok("No Webhooks Set", "Enter at least one Webhook URL in Add-on Settings first.")
        return
    dev = xbmc.getInfoLabel("System.FriendlyName") or "Kodi"
    payload = bridge.build_webhook_payload(
        "play",
        {"type": "movie", "title": "Kodi Toolbox Test Event", "year": 2026},
        device_name=dev,
    )
    res = bridge.dispatch_webhooks(urls, payload, timeout=5)
    summary = "\n".join(
        f"{'✓' if r['ok'] else '✗'} {r['url'][:45]} ({r.get('status') or r.get('error')})"
        for r in res
    )
    DIALOG.ok("Test Webhook Result", summary or "No valid http(s) URLs found.")


def _show_lan_info() -> None:
    enabled = (ADDON.getSetting("enable_lan_receiver") or "false").lower() == "true"
    port = ADDON.getSetting("lan_port") or "8765"
    ip = bridge.get_local_ip()
    pin = "Set" if (ADDON.getSetting("lan_pin_token") or "").strip() else "None"
    DIALOG.ok(
        "LAN Phone Remote",
        f"Status: {'Enabled' if enabled else 'Disabled (enable in Settings)'}\n"
        f"Open on Phone: http://{ip}:{port}/\n"
        f"PIN Protection: {pin}",
    )


def main() -> None:
    menu = [
        "Send Test Webhook Now",
        "Show LAN Phone Remote URL & Status",
        "Test On-Screen TV Notification",
        "Addon Settings",
    ]
    idx = DIALOG.select("Smart Home & Phone Remote Bridge", menu)
    if idx == 0:
        _send_test_webhook()
    elif idx == 1:
        _show_lan_info()
    elif idx == 2:
        DIALOG.notification("Kodi Bridge", "Smart Home Bridge notification OK!", xbmcgui.NOTIFICATION_INFO, 3000)
    elif idx == 3:
        ADDON.openSettings()


if __name__ == "__main__":
    main()
