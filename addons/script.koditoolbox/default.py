# -*- coding: utf-8 -*-
"""Entry point for Kodi Toolbox Hub & Afterglow Setup (script.koditoolbox)."""

import json
import os
import sys

import xbmc
import xbmcaddon
import xbmcgui
import xbmcvfs

_ADDON_DIR = os.path.dirname(os.path.abspath(__file__))
if _ADDON_DIR not in sys.path:
    sys.path.insert(0, _ADDON_DIR)

from resources.lib import installer  # noqa: E402

_translate = getattr(xbmcvfs, "translatePath", None) or getattr(xbmc, "translatePath", None)

ACTION_PREVIOUS_MENU = 10
ACTION_NAV_BACK = 92


def _get_installed_ids() -> set:
    try:
        raw = xbmc.executeJSONRPC(
            json.dumps(
                {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "Addons.GetAddons",
                    "params": {"enabled": "all"},
                }
            )
        )
        data = json.loads(raw) if raw else {}
        addons = (data.get("result") or {}).get("addons") or []
        return {a.get("addonid") for a in addons if a.get("addonid")}
    except Exception:
        return set()


def _get_active_skin() -> str:
    try:
        raw = xbmc.executeJSONRPC(
            json.dumps(
                {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "Settings.GetSettingValue",
                    "params": {"setting": "lookandfeel.skin"},
                }
            )
        )
        data = json.loads(raw) if raw else {}
        return str((data.get("result") or {}).get("value") or "")
    except Exception:
        return ""


def _dir_size_bytes(path: str) -> int:
    total = 0
    if not path or not os.path.isdir(path):
        return 0
    for root, _, files in os.walk(path):
        for fn in files:
            try:
                total += os.path.getsize(os.path.join(root, fn))
            except OSError:
                pass
    return total


def _collect_env_info() -> dict:
    installed = _get_installed_ids()
    for aid, _, _, _ in installer.TOOLBOX_ADDONS:
        if xbmc.getCondVisibility(f"System.HasAddon({aid})"):
            installed.add(aid)
    if xbmc.getCondVisibility(f"System.HasAddon({installer.AFTERGLOW_REPO_ID})"):
        installed.add(installer.AFTERGLOW_REPO_ID)
    if xbmc.getCondVisibility(f"System.HasAddon({installer.AFTERGLOW_SKIN_ID})"):
        installed.add(installer.AFTERGLOW_SKIN_ID)

    home_dir = _translate("special://home/") if _translate else ""
    temp_dir = _translate("special://temp/") if _translate else ""
    packages_dir = os.path.join(home_dir, "addons", "packages") if home_dir else ""
    return {
        "build_version": xbmc.getInfoLabel("System.BuildVersion") or "Unknown",
        "free_memory": xbmc.getInfoLabel("System.FreeMemory") or "Unknown",
        "active_skin": _get_active_skin() or xbmc.getInfoLabel("Skin.CurrentTheme") or "Unknown",
        "installed_ids": installed,
        "packages_bytes": _dir_size_bytes(packages_dir),
        "temp_bytes": _dir_size_bytes(temp_dir),
    }


class ToolboxHubDialog(xbmcgui.WindowXMLDialog):
    def __init__(self, *args, **kwargs):
        self.meta_line = kwargs.pop("meta_line", "")
        self.summary_text = kwargs.pop("summary_text", "")
        self.selected_action = -1
        super().__init__(*args, **kwargs)

    def onInit(self) -> None:
        try:
            self.getControl(102).setLabel(self.meta_line)
            self.getControl(103).setText(self.summary_text)
        except Exception:
            pass

    def onClick(self, control_id: int) -> None:
        mapping = {301: 0, 302: 1, 303: 2, 304: 3, 305: -1}
        if control_id in mapping:
            self.selected_action = mapping[control_id]
            self.close()

    def onAction(self, action) -> None:
        if action.getId() in (ACTION_PREVIOUS_MENU, ACTION_NAV_BACK):
            self.selected_action = -1
            self.close()


def _run_bundle_installer(dialog: xbmcgui.Dialog, installed: set) -> None:
    keys = list(installer.BUNDLE_PROFILES.keys())
    labels = [
        f"{installer.BUNDLE_PROFILES[k]['label']} — {installer.BUNDLE_PROFILES[k]['description']}"
        for k in keys
    ]
    idx = dialog.select("Install Curated Add-on Bundle", labels)
    if idx < 0:
        return
    plan = installer.resolve_bundle_plan(keys[idx], installed)
    if not plan["to_install"]:
        dialog.ok(plan["label"], "All add-ons in this bundle are already installed!")
        return
    msg = (
        f"Missing ({len(plan['to_install'])}): {', '.join(plan['to_install'])}\n"
        f"Already installed: {len(plan['already_installed'])}\n\n"
        "Queue Kodi installation for these add-ons now?"
    )
    if dialog.yesno(plan["label"], msg):
        for aid in plan["to_install"]:
            xbmc.executebuiltin(f"InstallAddon({aid})")
        dialog.notification("Kodi Toolbox Hub", f"Queued {len(plan['to_install'])} add-on installs", xbmcgui.NOTIFICATION_INFO)


def _run_launcher(dialog: xbmcgui.Dialog, installed: set) -> None:
    labels = []
    for aid, title, _, summary in installer.TOOLBOX_ADDONS:
        badge = "[Installed]" if aid in installed else "[Install]"
        labels.append(f"{badge} {title} — {summary}")
    idx = dialog.select("Kodi Toolbox Launcher (13 Add-ons)", labels)
    if idx < 0:
        return
    aid, title, _, _ = installer.TOOLBOX_ADDONS[idx]
    if aid not in installed:
        if dialog.yesno(title, f"{aid} is not installed yet.\nQueue installation now?"):
            xbmc.executebuiltin(f"InstallAddon({aid})")
        return
    if aid.startswith("plugin."):
        xbmc.executebuiltin(f"ActivateWindow(Videos,plugin://{aid}/,return)")
    else:
        xbmc.executebuiltin(f"RunScript({aid})")


def main() -> None:
    addon = xbmcaddon.Addon()
    dialog = xbmcgui.Dialog()
    env_info = _collect_env_info()
    installed = env_info["installed_ids"]

    prefer_card = addon.getSetting("prefer_custom_card") != "false"
    custom_zip_url = addon.getSetting("afterglow_zip_url") or ""
    auto_prompt_switch = addon.getSetting("auto_prompt_skin_switch") != "false"

    repo_badge = "Installed" if installer.AFTERGLOW_REPO_ID in installed else "Missing"
    skin_badge = "Installed" if installer.AFTERGLOW_SKIN_ID in installed else "Missing"
    tb_count = sum(1 for spec in installer.TOOLBOX_ADDONS if spec[0] in installed)
    meta_line = (
        f"Afterglow Repo: {repo_badge}   ·   Afterglow Skin: {skin_badge}   ·   "
        f"Toolbox Suite: {tb_count}/{len(installer.TOOLBOX_ADDONS)}"
    )
    summary_text = (
        "One-click setup for BMKoscak's Late Show ecosystem.\n"
        "• Install the official Afterglow Repository (repository.afterglow) & skin.afterglow\n"
        "• Deploy curated add-on bundles for Living Room, Anime, 4K NAS, or Smart Home\n"
        "• Launch or install any of the 13 pure-Python Kodi Toolbox utilities\n"
        "• Inspect Kodi build, free RAM, active skin, and reclaimable cache MB"
    )

    choice = -1
    xml_ok = False
    if prefer_card and hasattr(xbmcgui, "WindowXMLDialog"):
        try:
            dlg = ToolboxHubDialog(
                "toolbox_hub.xml",
                _ADDON_DIR,
                "Default",
                "1080i",
                meta_line=meta_line,
                summary_text=summary_text,
            )
            dlg.doModal()
            choice = dlg.selected_action
            xml_ok = True
            del dlg
        except Exception:
            xml_ok = False
            choice = -1

    if not xml_ok:
        choice = dialog.select(
            "Kodi Toolbox Hub & Afterglow Setup",
            [
                "Afterglow Setup: Install Afterglow Repository & Skin",
                "Install Curated Add-on Bundle (5 Profiles)",
                "Toolbox Launcher (Open or Install Any of the 13 Add-ons)",
                "System & Afterglow Health Check Report",
                "Hub Settings",
            ],
        )
    elif choice < 0:
        return

    if choice == 0:
        addons_root = os.path.join(_translate("special://home/") if _translate else "", "addons")
        kodi_major = installer.parse_kodi_major(env_info["build_version"])
        installer.install_afterglow_flow(
            dialog,
            addons_root=addons_root,
            kodi_major=kodi_major,
            xbmc_mod=xbmc,
            custom_zip_url=custom_zip_url,
            auto_prompt_skin_switch=auto_prompt_switch,
        )
    elif choice == 1:
        _run_bundle_installer(dialog, installed)
    elif choice == 2:
        _run_launcher(dialog, installed)
    elif choice == 3:
        dialog.textviewer("System & Afterglow Health Check", installer.build_health_report(env_info))
    elif choice == 4:
        addon.openSettings()


if __name__ == "__main__":
    main()
