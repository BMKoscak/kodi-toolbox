# -*- coding: utf-8 -*-
"""Context menu entry point for Per-Show Audio & Subtitle Memory."""

import os
import sys

import xbmc

ADDON_DIR = os.path.dirname(os.path.abspath(__file__))
if ADDON_DIR not in sys.path:
    sys.path.insert(0, ADDON_DIR)

from resources.lib import ui  # noqa: E402


def main() -> None:
    title = (
        xbmc.getInfoLabel("ListItem.TVShowTitle")
        or xbmc.getInfoLabel("ListItem.Title")
        or xbmc.getInfoLabel("ListItem.Label")
    )
    if title:
        ui.edit_show_rule(title)
    else:
        ui.run_main_menu()


if __name__ == "__main__":
    main()
