# -*- coding: utf-8 -*-
"""Custom Late Show WindowXMLDialog Spotlight Card for What to Watch."""

import xbmcgui


ACTION_PREVIOUS_MENU = 10
ACTION_NAV_BACK = 92

BTN_PLAY = 301
BTN_SPIN = 302
BTN_EXCLUDE = 303
BTN_CANCEL = 304


class SpotlightDialog(xbmcgui.WindowXMLDialog):
    def __init__(self, *args, **kwargs):
        self.pick_heading = kwargs.pop("heading", "")
        self.pick_meta = kwargs.pop("meta", "")
        self.pick_plot = kwargs.pop("plot", "")
        self.pick_poster = kwargs.pop("poster", "")
        self.outcome = "cancel"
        super().__init__(*args, **kwargs)

    def onInit(self) -> None:
        try:
            self.getControl(101).setLabel(self.pick_heading)
            self.getControl(102).setLabel(self.pick_meta)
            self.getControl(103).setText(self.pick_plot)
            if self.pick_poster:
                self.getControl(100).setImage(self.pick_poster)
        except Exception:
            pass

    def onClick(self, control_id: int) -> None:
        if control_id == BTN_PLAY:
            self.outcome = "play"
            self.close()
        elif control_id == BTN_SPIN:
            self.outcome = "spin"
            self.close()
        elif control_id == BTN_EXCLUDE:
            self.outcome = "exclude"
            self.close()
        elif control_id == BTN_CANCEL:
            self.outcome = "cancel"
            self.close()

    def onAction(self, action) -> None:
        if action.getId() in (ACTION_PREVIOUS_MENU, ACTION_NAV_BACK):
            self.outcome = "cancel"
            self.close()


def show_spotlight_pick(item: dict, heading: str, body: str, addon_path: str, dialog=None) -> str:
    """Display SpotlightDialog if XML + artwork available, else fallback to yesnocustom."""
    art = item.get("art") or {}
    poster = art.get("poster") or art.get("thumb") or art.get("fanart") or ""
    parts = body.split("\n\n", 1)
    meta = parts[0]
    plot = parts[1] if len(parts) > 1 else ""

    if addon_path and hasattr(xbmcgui, "WindowXMLDialog"):
        try:
            dlg = SpotlightDialog(
                "whattowatch_card.xml",
                addon_path,
                "Default",
                "1080i",
                heading=heading,
                meta=meta,
                plot=plot,
                poster=poster,
            )
            dlg.doModal()
            outcome = dlg.outcome
            del dlg
            if outcome in ("play", "spin", "exclude", "cancel"):
                return outcome
        except Exception:
            pass

    fallback = dialog or xbmcgui.Dialog()
    choice = fallback.yesnocustom(
        heading,
        body,
        customlabel="Spin Again",
        nolabel="Cancel",
        yeslabel="Play Now",
    )
    if choice == 1:
        return "play"
    if choice == 2:
        return "spin"
    return "cancel"
