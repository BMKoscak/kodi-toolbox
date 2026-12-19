# -*- coding: utf-8 -*-
"""End-to-end test: build repo, extract every zip like Kodi, and execute every addon entry point."""

import hashlib
import importlib.util
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADDONS_DIR = os.path.join(ROOT_DIR, "addons")
TOOLS_DIR = os.path.join(ROOT_DIR, "tools")

sys.path.insert(0, os.path.join(ROOT_DIR, "tests"))
import mock_kodi  # noqa: E402


def _load_tool(name: str):
    p = os.path.join(TOOLS_DIR, f"{name}.py")
    spec = importlib.util.spec_from_file_location(f"e2e_{name}", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestZipInstallAndEntryPoints(unittest.TestCase):
    def test_full_zip_install_and_run_all_addons(self):
        mock_kodi.install_mock_kodi()
        import xbmc
        import xbmcgui
        import xbmcvfs

        build_repo = _load_tool("build_repo")
        with tempfile.TemporaryDirectory() as tmp:
            addons_copy = os.path.join(tmp, "src_addons")
            dist_dir = os.path.join(tmp, "dist")
            installed_dir = os.path.join(tmp, "kodi_addons")
            userdata_dir = os.path.join(tmp, "userdata")
            backups_dir = os.path.join(tmp, "backups")

            shutil.copytree(ADDONS_DIR, addons_copy)
            os.makedirs(installed_dir, exist_ok=True)
            os.makedirs(os.path.join(userdata_dir, "keymaps"), exist_ok=True)
            os.makedirs(os.path.join(userdata_dir, "addon_data", "skin.afterglow"), exist_ok=True)
            with open(os.path.join(userdata_dir, "sources.xml"), "w", encoding="utf-8") as f:
                f.write("<sources/>")
            with open(os.path.join(userdata_dir, "addon_data", "skin.afterglow", "settings.xml"), "w", encoding="utf-8") as f:
                f.write("<settings/>")

            res = build_repo.build_repository(
                config_path=os.path.join(ROOT_DIR, "repo_config.json"),
                addons_dir=addons_copy,
                dist_dir=dist_dir,
            )

            # 1. Verify index.html -> BOTH root repository zip links
            with open(os.path.join(dist_dir, "index.html"), "r", encoding="utf-8") as f:
                idx_html = f.read()
            found_zips = re.findall(r'href="(repository\.[^"]+\.zip)"', idx_html)
            self.assertEqual(
                sorted(found_zips),
                ["repository.afterglow-1.0.0.zip", "repository.koditoolbox-3.0.0.zip"],
            )
            for zname in found_zips:
                self.assertTrue(os.path.isfile(os.path.join(dist_dir, zname)))

            # 2. Verify addons.xml + addons.xml.md5 and extract every addon zip like Kodi
            with open(os.path.join(dist_dir, "zips", "addons.xml"), "rb") as f:
                xml_bytes = f.read()
            with open(os.path.join(dist_dir, "zips", "addons.xml.md5"), "r", encoding="utf-8") as f:
                self.assertEqual(f.read().strip(), hashlib.md5(xml_bytes).hexdigest())

            addons_root = ET.fromstring(xml_bytes)
            for addon_el in addons_root.findall("addon"):
                aid = addon_el.attrib["id"]
                ver = addon_el.attrib["version"]
                zip_path = os.path.join(dist_dir, "zips", aid, f"{aid}-{ver}.zip")
                self.assertTrue(os.path.isfile(zip_path), f"Missing zip {zip_path}")
                with zipfile.ZipFile(zip_path, "r") as zf:
                    zf.extractall(installed_dir)
                self.assertTrue(os.path.isdir(os.path.join(installed_dir, aid)))

            home_dir = os.path.join(tmp, "home")
            temp_dir = os.path.join(tmp, "temp")
            log_dir = os.path.join(tmp, "logs")
            os.makedirs(home_dir, exist_ok=True)
            os.makedirs(temp_dir, exist_ok=True)
            os.makedirs(log_dir, exist_ok=True)
            with open(os.path.join(log_dir, "kodi.log"), "w", encoding="utf-8") as f:
                f.write("2026-12-18 18:00:00 T:1 ERROR: test smb://u:p@host/share\n")

            # 3. Wire mock Kodi special:// paths to temp userdata
            def fake_translate(p):
                if p.startswith("special://userdata"):
                    return userdata_dir + p[len("special://userdata"):]
                if p.startswith("special://profile"):
                    return userdata_dir + p[len("special://profile"):]
                if p.startswith("special://home/backups"):
                    return backups_dir
                if p.startswith("special://home"):
                    return home_dir + p[len("special://home"):]
                if p.startswith("special://temp"):
                    return temp_dir + p[len("special://temp"):]
                if p.startswith("special://logpath"):
                    return log_dir + p[len("special://logpath"):]
                return p

            xbmcvfs.translatePath = fake_translate
            xbmc.translatePath = fake_translate

            def exec_extracted(addon_id, script_name="default.py", argv=None):
                adir = os.path.join(installed_dir, addon_id)
                old_path = list(sys.path)
                old_argv = list(sys.argv)
                for k in [k for k in sys.modules if k == "resources" or k.startswith("resources.") or k == "default"]:
                    del sys.modules[k]
                sys.path.insert(0, adir)
                sys.argv = argv if argv is not None else [script_name]
                try:
                    spec = importlib.util.spec_from_file_location("__main__", os.path.join(adir, script_name))
                    mod = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(mod)
                finally:
                    sys.path = old_path
                    sys.argv = old_argv

            # Test extracted script.whattowatch across all menu actions (including Continue & Double Feature)
            for choice in range(10):
                seq = iter([choice, 0, 0, 0, 0])
                xbmcgui.Dialog.select = lambda self, *a, **kw: next(seq, -1)
                xbmcgui.Dialog.yesnocustom = lambda self, *a, **kw: 1
                xbmcgui.Dialog.yesno = lambda self, *a, **kw: True
                xbmc.executeJSONRPC = lambda payload: json.dumps(
                    {
                        "result": {
                            "movies": [{"movieid": 1, "title": "Heat", "year": 1995, "runtime": 10200, "rating": 8.3, "genre": ["Crime"], "playcount": 0}],
                            "genres": [{"title": "Crime"}],
                            "episodes": [{"episodeid": 10, "tvshowid": 2, "showtitle": "Andor", "season": 1, "episode": 1, "title": "Kassa", "runtime": 2500, "playcount": 0, "file": "/tv/andor.mkv"}],
                            "favourites": [{"title": "NASA Live", "path": "https://example.org/live.m3u8"}],
                            "channelgroups": [{"channelgroupid": 1}],
                            "channels": [{"channelid": 5, "label": "Channel 1", "channelnumber": 1}],
                        }
                    }
                )
                exec_extracted("script.whattowatch")

            # Test extracted script.quickbackup create, snapshot, missing check, inspect & restore
            for step in (0, 1, 3, 4, 2):
                seq = iter([step, 0])
                xbmcgui.Dialog.select = lambda self, *a, **kw: next(seq, -1)
                xbmcgui.Dialog.yesno = lambda self, *a, **kw: True
                exec_extracted("script.quickbackup")
            self.assertGreaterEqual(len(os.listdir(backups_dir)), 1)

            # Test extracted service.autosubaudio service.py, default.py, and context.py
            xbmc.executeJSONRPC = lambda payload: (
                json.dumps({"result": [{"playerid": 1, "type": "video"}]})
                if "GetActivePlayers" in payload
                else json.dumps(
                    {
                        "result": {
                            "item": {"showtitle": "Frieren", "tvshowid": 7, "file": "/anime/frieren_01.mkv"},
                            "audiostreams": [{"index": 0, "language": "eng"}, {"index": 1, "language": "jpn"}],
                            "subtitles": [{"index": 0, "language": "eng", "name": "Full", "isforced": False}],
                            "currentaudiostream": {"index": 0, "language": "eng"},
                            "currentsubtitle": {"index": 0, "language": "eng", "name": "Full", "isforced": False},
                            "subtitleenabled": True,
                            "tvshows": [{"title": "Frieren"}],
                        }
                    }
                )
            )
            exec_extracted("service.autosubaudio", "service.py")
            seq = iter([1, 0, 2, 0, 0])
            xbmcgui.Dialog.select = lambda self, *a, **kw: next(seq, -1)
            exec_extracted("service.autosubaudio", "default.py")
            xbmc.getInfoLabel = lambda lbl: "Frieren" if "TVShowTitle" in lbl else "21.1 (21.1.0)"
            seq = iter([2, 0, 0])
            xbmcgui.Dialog.select = lambda self, *a, **kw: next(seq, -1)
            exec_extracted("service.autosubaudio", "context.py")

            # Test extracted script.netcachetuner status & reset
            for choice in (2, 3):
                seq = iter([choice])
                xbmcgui.Dialog.select = lambda self, *a, **kw: next(seq, -1)
                xbmcgui.Dialog.yesno = lambda self, *a, **kw: True
                xbmc.executeJSONRPC = lambda payload: json.dumps({"result": {"settings": [{"id": "filecache.memorysize", "value": 64}]}})
                exec_extracted("script.netcachetuner")

            # Test extracted script.kodicleaner storage report & quick clean
            for choice in (0, 1):
                seq = iter([choice])
                xbmcgui.Dialog.select = lambda self, *a, **kw: next(seq, -1)
                xbmcgui.Dialog.yesno = lambda self, *a, **kw: True
                exec_extracted("script.kodicleaner")

            # Test extracted service.introskipper service.py and default.py
            exec_extracted("service.introskipper", "service.py")
            seq = iter([2])
            xbmcgui.Dialog.select = lambda self, *a, **kw: next(seq, -1)
            exec_extracted("service.introskipper", "default.py")

            # Test extracted service.webhookbridge service.py and default.py
            exec_extracted("service.webhookbridge", "service.py")
            for choice in (1, 2):
                seq = iter([choice])
                xbmcgui.Dialog.select = lambda self, *a, **kw: next(seq, -1)
                exec_extracted("service.webhookbridge", "default.py")

            # Test extracted script.keymapdoctor preset, remove, and inspect log
            for choice in (0, 3, 2):
                seq = iter([choice, 0])
                xbmcgui.Dialog.select = lambda self, *a, **kw: next(seq, -1)
                exec_extracted("script.keymapdoctor")

            # Test extracted plugin.video.publicfeeds routes
            for qs in ("", "?action=category&id=classic_cinema", "?action=watchlist", "?action=custom_menu"):
                exec_extracted("plugin.video.publicfeeds", "default.py", ["plugin://plugin.video.publicfeeds/", "1", qs])

            # Test extracted script.koditoolbox (Hub WindowXML fallback & select actions)
            xbmcgui.WindowXMLDialog.doModal = lambda self: setattr(self, "selected_action", 3)
            exec_extracted("script.koditoolbox")

            # Test extracted script.librarydoctor menu actions (audit & clean guard)
            for choice in (0, 1, 2, 3, 4):
                seq = iter([choice])
                xbmcgui.Dialog.select = lambda self, *a, **kw: next(seq, -1)
                xbmcgui.Dialog.yesno = lambda self, *a, **kw: False
                xbmc.executeJSONRPC = lambda payload: json.dumps(
                    {
                        "result": {
                            "movies": [{"title": "Heat", "year": 1995, "file": "smb://nas/movies/Heat.mkv", "art": {}}],
                            "tvshows": [{"title": "Andor", "year": 2022, "art": {}}],
                            "episodes": [{"showtitle": "Andor", "tvshowid": 1, "season": 1, "episode": 1, "file": "smb://nas/tv/s1e1.mkv"}],
                        }
                    }
                )
                exec_extracted("script.librarydoctor")

            # Test extracted script.subtitlesync menu action with real temp .srt
            sub_path = os.path.join(temp_dir, "demo.srt")
            with open(sub_path, "w", encoding="utf-8") as f:
                f.write("1\n00:00:05,000 --> 00:00:07,000\nHello world\n")
            seq = iter([3])
            xbmcgui.Dialog.select = lambda self, *a, **kw: next(seq, -1)
            xbmcgui.Dialog.browse = lambda self, *a, **kw: sub_path
            exec_extracted("script.subtitlesync")

            # Test extracted plugin.video.fastbrowser routes
            for qs in ("", "?action=bookmarks", "?action=history", "?action=bookmark_add&title=Test&url=https%3A%2F%2Fexample.org"):
                exec_extracted("plugin.video.fastbrowser", "default.py", ["plugin://plugin.video.fastbrowser/", "1", qs])

            self.assertEqual(res["addon_count"], 15)


if __name__ == "__main__":
    unittest.main()
