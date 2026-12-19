# -*- coding: utf-8 -*-
"""Comprehensive test suite for Kodi Toolbox Repository & all 6 addons."""

import hashlib
import importlib.util
import json
import os
import py_compile
import re
import sqlite3
import struct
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

mock_kodi.install_mock_kodi()


def load_addon_module(addon_id: str, rel_module_path: str, module_alias: str):
    full_path = os.path.join(ADDONS_DIR, addon_id, *rel_module_path.split("/"))
    spec = importlib.util.spec_from_file_location(module_alias, full_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_tool_module(name: str):
    full_path = os.path.join(TOOLS_DIR, f"{name}.py")
    spec = importlib.util.spec_from_file_location(f"tool_{name}", full_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestRepoStructureAndBuild(unittest.TestCase):
    def test_all_python_and_xml_valid(self):
        expected_addons = [
            "repository.koditoolbox",
            "repository.afterglow",
            "script.koditoolbox",
            "script.whattowatch",
            "script.quickbackup",
            "service.autosubaudio",
            "service.introskipper",
            "script.subtitlesync",
            "service.webhookbridge",
            "script.keymapdoctor",
            "script.netcachetuner",
            "script.kodicleaner",
            "script.librarydoctor",
            "plugin.video.publicfeeds",
            "plugin.video.fastbrowser",
        ]
        for aid in expected_addons:
            adir = os.path.join(ADDONS_DIR, aid)
            self.assertTrue(os.path.isdir(adir), f"Missing addon dir: {aid}")
            addon_xml = os.path.join(adir, "addon.xml")
            self.assertTrue(os.path.isfile(addon_xml), f"Missing addon.xml in {aid}")
            root = ET.parse(addon_xml).getroot()
            self.assertEqual(root.attrib["id"], aid)

            icon_path = os.path.join(adir, "icon.png")
            self.assertTrue(os.path.isfile(icon_path), f"Missing icon.png in {aid}")
            with open(icon_path, "rb") as f:
                hdr = f.read(24)
            self.assertEqual(hdr[:8], b"\x89PNG\r\n\x1a\n")
            w, h = struct.unpack(">II", hdr[16:24])
            if aid == "repository.afterglow":
                self.assertEqual(root.attrib["version"], "1.0.0")
                self.assertIn((w, h), {(256, 256), (512, 512)})
                continue

            self.assertEqual(root.attrib["version"], "3.0.0")
            self.assertEqual((w, h), (256, 256))

            fanart_path = os.path.join(adir, "fanart.png")
            self.assertTrue(os.path.isfile(fanart_path), f"Missing fanart.png in {aid}")
            with open(fanart_path, "rb") as f:
                fhdr = f.read(24)
            self.assertEqual(fhdr[:8], b"\x89PNG\r\n\x1a\n")
            fw, fh = struct.unpack(">II", fhdr[16:24])
            self.assertEqual((fw, fh), (1280, 720))

        # Syntax check every .py file & parse every .xml and .svg file
        for dirpath, _, filenames in os.walk(ROOT_DIR):
            if any(skip in dirpath for skip in (".git", "dist", "__pycache__")):
                continue
            for fname in filenames:
                full = os.path.join(dirpath, fname)
                if fname.endswith(".py"):
                    py_compile.compile(full, doraise=True)
                elif fname.endswith((".xml", ".svg")):
                    ET.parse(full)

    def test_build_repo_outputs(self):
        build_repo = load_tool_module("build_repo")
        with tempfile.TemporaryDirectory() as tmp:
            dist_dir = os.path.join(tmp, "dist")
            addons_copy = os.path.join(tmp, "addons")
            import shutil

            shutil.copytree(ADDONS_DIR, addons_copy)
            res = build_repo.build_repository(
                config_path=os.path.join(ROOT_DIR, "repo_config.json"),
                addons_dir=addons_copy,
                dist_dir=dist_dir,
                github_repo="exampleuser/kodi-addon-repo",
            )
            self.assertEqual(res["addon_count"], 15)
            self.assertEqual(res["base_url"], "https://exampleuser.github.io/kodi-addon-repo")

            self.assertTrue(os.path.isfile(os.path.join(dist_dir, ".nojekyll")))
            self.assertTrue(os.path.isfile(os.path.join(dist_dir, "repository.koditoolbox-3.0.0.zip")))
            self.assertTrue(os.path.isfile(os.path.join(dist_dir, "repository.koditoolbox-3.0.0.zip.sha256")))
            self.assertTrue(os.path.isfile(os.path.join(dist_dir, "repository.afterglow-1.0.0.zip")))
            self.assertTrue(os.path.isfile(os.path.join(dist_dir, "repository.afterglow-1.0.0.zip.sha256")))
            self.assertTrue(os.path.isfile(os.path.join(dist_dir, "catalog.json")))
            self.assertTrue(os.path.isfile(os.path.join(dist_dir, "sitemap.xml")))
            self.assertTrue(os.path.isfile(os.path.join(dist_dir, "robots.txt")))
            self.assertTrue(os.path.isfile(os.path.join(dist_dir, "llms.txt")))
            self.assertTrue(os.path.isfile(os.path.join(dist_dir, "social-preview.png")))
            self.assertTrue(os.path.isfile(os.path.join(dist_dir, "screens", "screen-hub.svg")))

            with open(os.path.join(dist_dir, "catalog.json"), "r", encoding="utf-8") as f:
                catalog = json.load(f)
            self.assertEqual(catalog["package_count"], 15)
            self.assertEqual(len(catalog["repositories"]), 2)
            self.assertEqual(len(catalog["bundles"]), 5)

            addons_xml_path = os.path.join(dist_dir, "zips", "addons.xml")
            md5_path = os.path.join(dist_dir, "zips", "addons.xml.md5")
            with open(addons_xml_path, "rb") as f:
                xml_bytes = f.read()
            with open(md5_path, "r", encoding="utf-8") as f:
                md5_text = f.read()
            self.assertEqual(len(md5_text), 32)
            self.assertEqual(md5_text, hashlib.md5(xml_bytes).hexdigest())

            # Check index.html SEO tags + Kodi CHTTPDirectory link safety
            with open(os.path.join(dist_dir, "index.html"), "r", encoding="utf-8") as f:
                html_str = f.read()
            self.assertIn('href="repository.koditoolbox-3.0.0.zip">repository.koditoolbox-3.0.0.zip</a>', html_str)
            self.assertIn('href="repository.afterglow-1.0.0.zip">repository.afterglow-1.0.0.zip</a>', html_str)
            self.assertIn('property="og:image"', html_str)
            self.assertIn('application/ld+json', html_str)
            self.assertIn('updateCacheCalc()', html_str)
            self.assertIn('updateKeymap()', html_str)
            self.assertIn('applyBundle(', html_str)
            self.assertIn('openModal(', html_str)

            # Ensure the TWO root repository zips are the ONLY relative non-# <a href> so CHTTPDirectory stays clean
            hrefs = re.findall(r'<a[^>]+href="([^"]+)"', html_str)
            relative_hrefs = [h for h in hrefs if not h.startswith(("#", "http://", "https://"))]
            self.assertEqual(
                sorted(relative_hrefs),
                ["repository.afterglow-1.0.0.zip", "repository.koditoolbox-3.0.0.zip"],
            )

            # Check zip POSIX paths, .sha256 sidecars, and copied assets
            for aid in res["addons"]:
                zdir = os.path.join(dist_dir, "zips", aid)
                expected_ver = "1.0.0" if aid == "repository.afterglow" else "3.0.0"
                self.assertTrue(os.path.isfile(os.path.join(zdir, "addon.xml")))
                self.assertTrue(os.path.isfile(os.path.join(zdir, "icon.png")))
                if aid != "repository.afterglow":
                    self.assertTrue(os.path.isfile(os.path.join(zdir, "fanart.png")))
                zpath = os.path.join(zdir, f"{aid}-{expected_ver}.zip")
                self.assertTrue(os.path.isfile(zpath))
                self.assertTrue(os.path.isfile(zpath + ".sha256"))
                with open(zpath, "rb") as f:
                    actual_sha = hashlib.sha256(f.read()).hexdigest()
                with open(zpath + ".sha256", "r", encoding="utf-8") as f:
                    self.assertTrue(f.read().startswith(actual_sha + "  "))
                with zipfile.ZipFile(zpath, "r") as zf:
                    names = zf.namelist()
                    self.assertTrue(all(n.startswith(f"{aid}/") for n in names))
                    self.assertTrue(all("\\" not in n for n in names))

    def test_static_linter_passes(self):
        linter = load_tool_module("lint_addons")
        errs = linter.lint_all()
        self.assertEqual(errs, [])


class TestWhatToWatch(unittest.TestCase):
    def setUp(self):
        self.mod = load_addon_module("script.whattowatch", "resources/lib/randomizer.py", "wtw_rand")

    def test_filter_and_next_unwatched(self):
        movies = [
            {"title": "Short Sci-Fi", "year": 1995, "runtime": 5100, "rating": 7.8, "genre": ["Sci-Fi"], "playcount": 0},
            {"title": "Long Drama", "year": 2015, "runtime": 9600, "rating": 8.5, "genre": ["Drama"], "playcount": 0},
            {"title": "Watched Sci-Fi", "year": 1998, "runtime": 4800, "rating": 8.0, "genre": ["Sci-Fi"], "playcount": 1},
        ]
        filtered = self.mod.filter_items(movies, genre="sci-fi", max_minutes=90, min_rating=7.0, decade=1990, unwatched_only=True)
        self.assertEqual([m["title"] for m in filtered], ["Short Sci-Fi"])

        episodes = [
            {"tvshowid": 1, "showtitle": "ShowA", "season": 0, "episode": 1, "playcount": 0, "title": "Special"},
            {"tvshowid": 1, "showtitle": "ShowA", "season": 1, "episode": 2, "playcount": 0, "title": "Ep2"},
            {"tvshowid": 1, "showtitle": "ShowA", "season": 1, "episode": 1, "playcount": 1, "title": "Ep1"},
            {"tvshowid": 2, "showtitle": "ShowB", "season": 2, "episode": 1, "playcount": 0, "title": "S2E1"},
            {"tvshowid": 2, "showtitle": "ShowB", "season": 1, "episode": 3, "playcount": 0, "title": "S1E3"},
        ]
        nxt = self.mod.get_next_unwatched_episodes(episodes)
        picks = {e["showtitle"]: e["title"] for e in nxt}
        self.assertEqual(picks, {"ShowA": "Ep2", "ShowB": "S1E3"})
        marathon = self.mod.build_marathon_queue(episodes, count=2, show_title="ShowB")
        self.assertEqual(len(marathon), 2)


class TestQuickBackup(unittest.TestCase):
    def setUp(self):
        self.mod = load_addon_module("script.quickbackup", "resources/lib/backup_engine.py", "qb_engine")

    def test_backup_excludes_thumbnails_includes_afterglow_and_blocks_zip_slip(self):
        with tempfile.TemporaryDirectory() as tmp:
            userdata = os.path.join(tmp, "userdata")
            backups = os.path.join(tmp, "backups")
            os.makedirs(os.path.join(userdata, "keymaps"))
            os.makedirs(os.path.join(userdata, "Thumbnails"))
            os.makedirs(os.path.join(userdata, "addon_data", "skin.afterglow"))
            os.makedirs(os.path.join(userdata, "addon_data", "plugin.example", "cache"))

            with open(os.path.join(userdata, "keymaps", "remote.xml"), "w", encoding="utf-8") as f:
                f.write("<keymap/>")
            with open(os.path.join(userdata, "sources.xml"), "w", encoding="utf-8") as f:
                f.write("<sources/>")
            with open(os.path.join(userdata, "Thumbnails", "huge.jpg"), "wb") as f:
                f.write(b"JUNK")
            with open(os.path.join(userdata, "addon_data", "skin.afterglow", "settings.xml"), "w", encoding="utf-8") as f:
                f.write("<settings><setting id='accent'>Signal</setting></settings>")
            with open(os.path.join(userdata, "addon_data", "plugin.example", "cache", "tmp.bin"), "wb") as f:
                f.write(b"CACHE")

            res = self.mod.create_backup(
                userdata_dir=userdata,
                dest_dir=backups,
                options={
                    "include_keymaps": True,
                    "include_sources": True,
                    "include_skin_settings": True,
                    "include_addon_data": False,
                    "include_passwords": False,
                    "include_guisettings": False,
                    "include_addons_manifest": True,
                },
                max_backups=3,
                installed_addons=[{"addonid": "skin.afterglow", "version": "1.5.0"}],
            )
            self.assertTrue(res["manifest"]["afterglow_detected"])

            with zipfile.ZipFile(res["dest_path"], "r") as zf:
                names = zf.namelist()
                self.assertIn("userdata/keymaps/remote.xml", names)
                self.assertIn("userdata/addon_data/skin.afterglow/settings.xml", names)
                self.assertFalse(any("Thumbnails" in n or "huge.jpg" in n for n in names))
                self.assertFalse(any("tmp.bin" in n for n in names))

            # Test restore to fresh directory
            restore_target = os.path.join(tmp, "restored")
            os.makedirs(restore_target)
            r_res = self.mod.restore_backup(res["dest_path"], restore_target)
            self.assertGreaterEqual(r_res["restored_count"], 3)
            self.assertTrue(os.path.isfile(os.path.join(restore_target, "addon_data", "skin.afterglow", "settings.xml")))

            # Test zip-slip detection
            bad_zip = os.path.join(tmp, "evil.zip")
            with zipfile.ZipFile(bad_zip, "w") as zf:
                zf.writestr("userdata/../../evil.txt", "pwn")
            with self.assertRaises(ValueError):
                self.mod.restore_backup(bad_zip, restore_target)


class TestAutoSubAudio(unittest.TestCase):
    def setUp(self):
        self.mod = load_addon_module("service.autosubaudio", "resources/lib/track_manager.py", "asa_tm")

    def test_show_key_and_stream_matching(self):
        key, title = self.mod.derive_show_key({"type": "movie", "title": "Inception"})
        self.assertIsNone(key)

        key, title = self.mod.derive_show_key({}, "", "smb://nas/Anime/Attack.on.Titan.S01E04.1080p.mkv")
        self.assertEqual(key, "attack on titan")
        self.assertEqual(title, "Attack on Titan")

        audio_streams = [
            {"index": 0, "language": "en", "name": "English 5.1", "isdefault": True},
            {"index": 1, "language": "ja", "name": "Japanese Commentary", "isdefault": False},
            {"index": 2, "language": "jpn", "name": "Japanese Stereo", "isdefault": False},
        ]
        self.assertEqual(self.mod.select_best_audio_stream(audio_streams, {"audio_lang": "ja"}), 2)

        sub_streams = [
            {"index": 0, "language": "eng", "name": "English Signs/Songs", "isforced": True},
            {"index": 1, "language": "eng", "name": "English Full", "isforced": False},
        ]
        self.assertEqual(
            self.mod.select_best_subtitle_stream(sub_streams, {"subtitle_lang": "en", "subtitle_mode": "full"}),
            {"enabled": True, "index": 1},
        )
        self.assertEqual(
            self.mod.select_best_subtitle_stream(sub_streams, {"subtitle_lang": "en", "subtitle_mode": "forced"}),
            {"enabled": True, "index": 0},
        )
        self.assertEqual(
            self.mod.select_best_subtitle_stream(sub_streams, {"subtitle_mode": "off"}),
            {"enabled": False, "index": None},
        )


class TestNetCacheTuner(unittest.TestCase):
    def setUp(self):
        self.mod = load_addon_module("script.netcachetuner", "resources/lib/cache_tuner.py", "nct_tuner")

    def test_ram_budget_and_dual_kodi_writers(self):
        self.assertEqual(self.mod.parse_memory_mb("2.0 GB"), 2048)
        low_ram = self.mod.recommend_cache_profile(free_ram_mb=700, total_ram_mb=1024, measured_mbps=60.0, max_ram_percent=20)
        self.assertLessEqual(low_ram["memorysize_mb"], 256)
        self.assertGreaterEqual(low_ram["memorysize_mb"], 20)

        high_ram = self.mod.recommend_cache_profile(free_ram_mb=6000, total_ram_mb=8192, measured_mbps=250.0, max_ram_percent=20)
        self.assertEqual(high_ram["memorysize_mb"], 1024)
        self.assertEqual(high_ram["chunksize"], 131072)

        with tempfile.TemporaryDirectory() as tmp:
            xml_path = os.path.join(tmp, "advancedsettings.xml")
            with open(xml_path, "w", encoding="utf-8") as f:
                f.write("<advancedsettings><loglevel>1</loglevel></advancedsettings>")
            self.mod.merge_advancedsettings_xml(xml_path, low_ram, make_backup=True)
            self.assertTrue(os.path.isfile(xml_path + ".bak"))
            root = ET.parse(xml_path).getroot()
            self.assertEqual(root.find("loglevel").text, "1")
            self.assertEqual(root.find("cache/buffermode").text, "1")

        # Kodi 21+ payload coercion with enum options
        meta = {
            "filecache.memorysize": {"id": "filecache.memorysize", "options": [{"value": 20}, {"value": 64}, {"value": 128}]},
            "filecache.readfactor": {"id": "filecache.readfactor", "value": 4.0},
        }
        payloads = dict(self.mod.build_kodi21_payloads(low_ram, meta))
        self.assertEqual(payloads["filecache.memorysize"], 128)
        self.assertIsInstance(payloads["filecache.readfactor"], float)


class TestPublicFeeds(unittest.TestCase):
    def setUp(self):
        self.parser = load_addon_module("plugin.video.publicfeeds", "resources/lib/feed_parser.py", "pf_parser")
        self.catalog = load_addon_module("plugin.video.publicfeeds", "resources/lib/catalog.py", "pf_cat")

    def test_archive_rss_atom_m3u_and_custom_feeds(self):
        arch_json = json.dumps(
            {
                "response": {
                    "numFound": 1,
                    "docs": [{"identifier": "night_of_the_living_dead", "title": "Night of the Living Dead", "year": 1968, "description": "<p>Classic</p>"}],
                }
            }
        )
        parsed = self.parser.parse_archive_search_json(arch_json)
        self.assertEqual(parsed["items"][0]["year"], 1968)
        self.assertEqual(parsed["items"][0]["plot"], "Classic")

        meta_json = json.dumps(
            {"files": [{"name": "movie.ogv", "length": "5700"}, {"name": "movie.mp4", "length": "5700"}]}
        )
        files = self.parser.parse_archive_metadata_json(meta_json, "night_of_the_living_dead", prefer_mp4=True)
        self.assertTrue(files[0]["url"].endswith("movie.mp4"))

        rss_xml = """<?xml version="1.0"?><rss version="2.0"><channel><item>
        <title>Daily Show</title><description>News</description>
        <enclosure url="https://example.org/ep1.mp4" type="video/mp4"/>
        </item></channel></rss>"""
        rss_items = self.parser.parse_feed_content(rss_xml)
        self.assertEqual(rss_items[0]["url"], "https://example.org/ep1.mp4")

        atom_xml = """<?xml version="1.0"?>
        <feed xmlns="http://www.w3.org/2005/Atom" xmlns:yt="http://www.youtube.com/xml/schemas/2015">
          <entry><title>NASA Launch</title><yt:videoId>dQw4w9WgXcQ</yt:videoId>
          <link rel="alternate" href="https://www.youtube.com/watch?v=dQw4w9WgXcQ"/></entry>
        </feed>"""
        atom_items = self.parser.parse_feed_content(atom_xml)
        self.assertEqual(atom_items[0]["url"], "plugin://plugin.video.youtube/play/?video_id=dQw4w9WgXcQ")

        m3u_txt = "#EXTM3U\n#EXTINF:-1,NASA TV\nhttps://example.org/nasa.m3u8\n"
        m3u_items = self.parser.parse_feed_content(m3u_txt, "https://example.org/list.m3u")
        self.assertEqual(m3u_items[0]["title"], "NASA TV")

        with tempfile.TemporaryDirectory() as tmp:
            cf_path = os.path.join(tmp, "custom.json")
            self.catalog.add_custom_feed("My Feed", "https://example.org/rss.xml", cf_path)
            self.assertEqual(len(self.catalog.load_custom_feeds(cf_path)), 1)
            self.catalog.remove_custom_feed(0, cf_path)
            self.assertEqual(len(self.catalog.load_custom_feeds(cf_path)), 0)

        # Regression: Archive collection query filters out non-playable sub-collections for movies
        q_movies = self.catalog.build_collection_query("feature_films", "movies")
        self.assertIn("mediatype:(movies)", q_movies)
        self.assertIn('format:("MPEG4" OR "h.264")', q_movies)

        # Regression: Image-only RSS enclosures become thumbnails, not playable media
        img_rss = """<?xml version="1.0"?><rss version="2.0"><channel><item>
        <title>Photo Only</title><link>https://example.org/post</link>
        <enclosure url="https://example.org/cover.jpg" type="image/jpeg"/>
        </item></channel></rss>"""
        img_items = self.parser.parse_feed_content(img_rss)
        self.assertEqual(img_items[0]["url"], "https://example.org/post")
        self.assertEqual(img_items[0]["thumb"], "https://example.org/cover.jpg")


class TestFastBrowser(unittest.TestCase):
    def setUp(self):
        self.ext = load_addon_module("plugin.video.fastbrowser", "resources/lib/video_extractor.py", "fb_ext")
        self.srch = load_addon_module("plugin.video.fastbrowser", "resources/lib/search_providers.py", "fb_srch")
        self.stor = load_addon_module("plugin.video.fastbrowser", "resources/lib/storage.py", "fb_stor")

    def test_html_stream_extraction_reader_and_drm(self):
        sample_html = """<!doctype html>
        <html><head><title>Sample Video Page</title>
        <meta property="og:video" content="/streams/master.m3u8">
        <script type="application/ld+json">{"contentUrl": "https://cdn.example.org/movie.mp4"}</script>
        </head><body>
        <h1>Big Buck Bunny</h1>
        <p>An open movie by Blender Foundation.</p>
        <video controls><source src="https://cdn.example.org/clip.webm" type="video/webm"></video>
        <iframe src="https://www.youtube.com/embed/aqz-KE-bpKQ"></iframe>
        <a href="https://example.org/next">Next Page</a>
        </body></html>"""
        parsed = self.ext.extract_from_html(sample_html, "https://example.org/watch")
        urls = [s["url"] for s in parsed["streams"]]
        self.assertIn("https://example.org/streams/master.m3u8", urls)
        self.assertIn("https://cdn.example.org/movie.mp4", urls)
        self.assertIn("https://cdn.example.org/clip.webm", urls)
        self.assertEqual(parsed["handoffs"][0]["platform"], "YOUTUBE")
        self.assertIn("Big Buck Bunny", parsed["reader_text"])
        self.assertFalse(parsed["drm_detected"])

        drm_parsed = self.ext.extract_from_html("<html><body>com.widevine.alpha</body></html>", "https://www.netflix.com/title/1")
        self.assertTrue(drm_parsed["drm_detected"])

        ddg_html = '<table><tr><td><a class="result-link" href="//duckduckgo.com/l/?uddg=https%3A%2F%2Farchive.org%2F">Internet Archive</a></td></tr><tr><td class="result-snippet">Free movies and books.</td></tr></table>'
        ddg_res = self.srch.parse_ddg_html(ddg_html)
        self.assertEqual(ddg_res[0]["url"], "https://archive.org/")

        with tempfile.TemporaryDirectory() as tmp:
            bm_path = os.path.join(tmp, "bookmarks.json")
            bms = self.stor.load_bookmarks(bm_path)
            self.assertGreaterEqual(len(bms), 3)
            self.stor.add_bookmark("Test", "https://example.org", bm_path)
            self.assertEqual(self.stor.load_bookmarks(bm_path)[0]["title"], "Test")

        # Regression: MediaWiki /wiki/File:*.webm pages stay navigable links, and streams cap at 60
        wiki_links = "".join(f'<a href="https://cdn.example.org/v{i}.mp4">V{i}</a>' for i in range(75))
        wiki_html = (
            '<html><body>'
            '<a href="https://commons.wikimedia.org/wiki/File:Demo_Clip.webm">Demo Clip Page</a>'
            + wiki_links
            + "</body></html>"
        )
        wiki_parsed = self.ext.extract_from_html(wiki_html, "https://commons.wikimedia.org/wiki/Category:Videos")
        wiki_stream_urls = [s["url"] for s in wiki_parsed["streams"]]
        wiki_link_urls = [l["url"] for l in wiki_parsed["links"]]
        self.assertNotIn("https://commons.wikimedia.org/wiki/File:Demo_Clip.webm", wiki_stream_urls)
        self.assertIn("https://commons.wikimedia.org/wiki/File:Demo_Clip.webm", wiki_link_urls)
        self.assertEqual(len(wiki_parsed["streams"]), 60)

        # v1.1.0 HLS master variant parser
        hls_master = (
            "#EXTM3U\n"
            "#EXT-X-STREAM-INF:BANDWIDTH=1200000,RESOLUTION=1280x720\n"
            "720p/index.m3u8\n"
            "#EXT-X-STREAM-INF:BANDWIDTH=4500000,RESOLUTION=1920x1080\n"
            "1080p/index.m3u8\n"
        )
        variants = self.ext.parse_hls_master_variants(hls_master, "https://cdn.example.org/video/master.m3u8")
        self.assertEqual(len(variants), 2)
        self.assertIn("1080p", variants[0]["label"])
        self.assertEqual(variants[0]["url"], "https://cdn.example.org/video/1080p/index.m3u8")


class TestKodiCleanerAndV11Features(unittest.TestCase):
    def test_storage_cleaner_and_orphan_detection(self):
        cleaner = load_addon_module("script.kodicleaner", "resources/lib/cleaner.py", "kc_cleaner")
        with tempfile.TemporaryDirectory() as tmp:
            home = os.path.join(tmp, "home")
            userdata = os.path.join(tmp, "userdata")
            temp = os.path.join(tmp, "temp")
            os.makedirs(os.path.join(home, "addons", "packages"))
            os.makedirs(os.path.join(userdata, "Database"))
            os.makedirs(os.path.join(userdata, "Thumbnails", "0"))
            os.makedirs(os.path.join(userdata, "addon_data", "plugin.test", "cache"))
            os.makedirs(temp)

            with open(os.path.join(home, "addons", "packages", "old-1.0.zip"), "wb") as f:
                f.write(b"0" * 1024)
            with open(os.path.join(temp, "kodi.log"), "w", encoding="utf-8") as f:
                f.write("active log")
            with open(os.path.join(temp, "junk.tmp"), "wb") as f:
                f.write(b"1" * 512)
            with open(os.path.join(userdata, "addon_data", "plugin.test", "cache", "c.bin"), "wb") as f:
                f.write(b"2" * 256)

            keep_thumb = os.path.join(userdata, "Thumbnails", "0", "keep.jpg")
            orphan_thumb = os.path.join(userdata, "Thumbnails", "0", "orphan.jpg")
            with open(keep_thumb, "wb") as f:
                f.write(b"K" * 100)
            with open(orphan_thumb, "wb") as f:
                f.write(b"O" * 300)

            db_path = os.path.join(userdata, "Database", "Textures13.db")
            conn = sqlite3.connect(db_path)
            conn.execute("CREATE TABLE texture (id INTEGER PRIMARY KEY, cachedurl TEXT)")
            conn.execute("INSERT INTO texture (cachedurl) VALUES ('0/keep.jpg')")
            conn.commit()
            conn.close()

            rep = cleaner.scan_storage(home, userdata, temp, {"keep_recent_logs": True})
            self.assertEqual(rep["packages_bytes"], 1024)
            self.assertEqual(rep["temp_bytes"], 512)
            self.assertEqual(rep["addon_caches_bytes"], 256)
            self.assertEqual(rep["orphan_thumbnails_bytes"], 300)

            purged = cleaner.purge_targets(rep["orphan_thumbnails"])
            self.assertEqual(purged["deleted_count"], 1)
            self.assertTrue(os.path.isfile(keep_thumb))
            self.assertFalse(os.path.isfile(orphan_thumb))

    def test_v11_addons_new_helpers(self):
        wtw = load_addon_module("script.whattowatch", "resources/lib/randomizer.py", "wtw_v11")
        movies = [
            {"movieid": 1, "title": "M1", "runtime": 5400, "playcount": 0, "resume": {"position": 120}},
            {"movieid": 2, "title": "M2", "runtime": 6000, "playcount": 0, "resume": {"position": 0}},
        ]
        self.assertEqual(len(wtw.get_in_progress_items(movies, [])), 1)
        self.assertEqual(len(wtw.build_double_feature(movies, max_total_minutes=200)), 2)

        qb = load_addon_module("script.quickbackup", "resources/lib/backup_engine.py", "qb_v11")
        with tempfile.TemporaryDirectory() as tmp:
            ud = os.path.join(tmp, "ud")
            bk = os.path.join(tmp, "bk")
            os.makedirs(os.path.join(ud, "keymaps"))
            with open(os.path.join(ud, "keymaps", "k.xml"), "w", encoding="utf-8") as f:
                f.write("<keymap/>")
            snap = qb.create_backup(ud, bk, file_pairs_override=qb.collect_afterglow_snapshot_files(ud), prefix="afterglow-snapshot")
            self.assertIn("userdata/keymaps/k.xml", snap["manifest"]["sha256"])

            # Corrupt zip content and verify SHA-256 tamper check rejects restore
            bad_zip = os.path.join(tmp, "tampered.zip")
            with zipfile.ZipFile(snap["dest_path"], "r") as zin, zipfile.ZipFile(bad_zip, "w") as zout:
                for item in zin.infolist():
                    data = b"<keymap><tampered/></keymap>" if item.filename == "userdata/keymaps/k.xml" else zin.read(item)
                    zout.writestr(item, data)
            with self.assertRaises(ValueError):
                qb.restore_backup(bad_zip, os.path.join(tmp, "out"))

        asa = load_addon_module("service.autosubaudio", "resources/lib/track_manager.py", "asa_v11")
        self.assertEqual(
            asa.select_best_audio_stream(
                [{"index": 0, "language": "jpn", "channels": 2}, {"index": 1, "language": "jpn", "channels": 6}],
                {"audio_lang": "jpn"},
            ),
            1,
        )

        pf = load_addon_module("plugin.video.publicfeeds", "resources/lib/feed_parser.py", "pf_v11")
        opml_xml = pf.export_opml([{"title": "NASA", "url": "https://example.org/nasa.xml"}])
        self.assertEqual(pf.parse_opml(opml_xml)[0]["url"], "https://example.org/nasa.xml")

        ui_dlg = load_addon_module("script.whattowatch", "resources/lib/ui_dialog.py", "wtw_uidlg")
        outcome = ui_dlg.show_spotlight_pick(
            {"title": "Heat", "art": {"poster": "p.jpg"}},
            "Heat (1995)",
            "170 min\n\nCrime epic.",
            os.path.join(ADDONS_DIR, "script.whattowatch"),
        )
        self.assertEqual(outcome, "cancel")


class TestV20NewAddons(unittest.TestCase):
    def test_intro_skipper_edl_chapters_and_binge_guard(self):
        eng = load_addon_module("service.introskipper", "resources/lib/skip_engine.py", "is_eng")
        edl_segs = eng.parse_edl("0.0 85.5 0\n1320.0 1410.0 3\n", total_duration=1420.0)
        self.assertEqual(edl_segs[0]["kind"], "intro")
        self.assertEqual(edl_segs[1]["kind"], "credits")
        self.assertEqual(eng.find_active_segment(edl_segs, 12.0)["kind"], "intro")
        self.assertIsNone(eng.find_active_segment(edl_segs, 84.5))

        chap_xml = """<Chapters><EditionEntry>
          <ChapterAtom><ChapterTimeStart>00:00:10.000</ChapterTimeStart><ChapterTimeEnd>00:01:35.000</ChapterTimeEnd>
            <ChapterDisplay><ChapterString>Opening Credits</ChapterString></ChapterDisplay></ChapterAtom>
          <ChapterAtom><ChapterTimeStart>00:21:00.000</ChapterTimeStart><ChapterTimeEnd>00:22:30.000</ChapterTimeEnd>
            <ChapterDisplay><ChapterString>Ending</ChapterString></ChapterDisplay></ChapterAtom>
        </EditionEntry></Chapters>"""
        c_segs = eng.parse_chapters_xml(chap_xml)
        self.assertEqual([s["kind"] for s in c_segs], ["intro", "credits"])

        guard = eng.BingeGuard(threshold=3)
        self.assertFalse(guard.on_episode_started())
        self.assertFalse(guard.on_episode_started())
        self.assertTrue(guard.on_episode_started())

    def test_webhook_bridge_payloads_and_lan_server(self):
        import threading
        import urllib.error
        import urllib.request

        br = load_addon_module("service.webhookbridge", "resources/lib/bridge.py", "wb_br")
        payload = br.build_webhook_payload("play", {"type": "movie", "title": "Dune", "year": 2021}, device_name="LivingRoom")
        self.assertEqual(payload["event"], "play")
        self.assertEqual(payload["title"], "Dune")
        discord_body = json.loads(br.format_target_body("https://discord.com/api/webhooks/1/abc", payload).decode("utf-8"))
        self.assertIn("Dune", discord_body["content"])

        events = []

        def handler(path, data):
            events.append((path, data))
            return {"status": "ok", "handled": path}

        server = br.create_lan_server("127.0.0.1", 0, "1234", handler)
        port = server.server_address[1]
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/ping", timeout=3) as r:
                self.assertEqual(r.status, 200)
                self.assertEqual(json.loads(r.read().decode("utf-8"))["status"], "ok")

            # Missing/wrong PIN must return 403
            bad_req = urllib.request.Request(
                f"http://127.0.0.1:{port}/play",
                data=json.dumps({"url": "https://example.org/v.mp4"}).encode("utf-8"),
                headers={"Content-Type": "application/json", "X-Kodi-Token": "wrong"},
                method="POST",
            )
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                urllib.request.urlopen(bad_req, timeout=3)
            self.assertEqual(ctx.exception.code, 403)
            ctx.exception.close()

            # Valid PIN succeeds
            ok_req = urllib.request.Request(
                f"http://127.0.0.1:{port}/notify",
                data=json.dumps({"message": "Hi TV"}).encode("utf-8"),
                headers={"Content-Type": "application/json", "X-Kodi-Token": "1234"},
                method="POST",
            )
            with urllib.request.urlopen(ok_req, timeout=3) as r:
                self.assertEqual(r.status, 200)
            self.assertEqual(events[0][0], "/notify")
        finally:
            server.shutdown()
            server.server_close()

    def test_keymap_doctor_xml_redaction_and_log_analysis(self):
        doc = load_addon_module("script.keymapdoctor", "resources/lib/doctor.py", "kd_doc")
        with tempfile.TemporaryDirectory() as tmp:
            out_path = doc.install_keymap(tmp, doc.KEYMAP_PRESETS["living_room_pro"]["bindings"])
            self.assertTrue(os.path.isfile(out_path))
            root = ET.parse(out_path).getroot()
            self.assertEqual(root.tag, "keymap")
            self.assertEqual(root.find("global/remote/red").text, "RunScript(script.whattowatch)")
            self.assertEqual(root.find("FullscreenVideo/remote/back").text, "Stop")
            self.assertTrue(doc.remove_keymap(tmp))
            self.assertFalse(os.path.isfile(out_path))

        raw_log = (
            "2026-12-18 18:00:00 T:1 INFO: Starting Kodi\n"
            "2026-12-18 18:00:02 T:2 ERROR: CCurlFile::Open failed smb://alice:supersecret@nas/movies?api_key=XYZ123\n"
            "2026-12-18 18:00:03 T:3 ERROR: EXCEPTION Thrown (PythonToCppException): Traceback (most recent call last):\n"
            "  File \"default.py\", line 10\n"
            "ValueError: bad token=SECRET_TOK\n"
        )
        res = doc.analyze_kodi_log(raw_log, max_entries=25, redact=True)
        self.assertEqual(res["total_errors"], 2)
        self.assertEqual(res["categories"]["network"], 1)
        self.assertEqual(res["categories"]["python_addon"], 1)
        self.assertNotIn("supersecret", res["report"])
        self.assertNotIn("XYZ123", res["report"])
        self.assertNotIn("SECRET_TOK", res["report"])
        self.assertIn("smb://<redacted>@nas", res["report"])

        # v3.0.0 Afterglow + Toolbox Master Remote preset
        master_xml = doc.generate_keymap_xml(doc.KEYMAP_PRESETS["afterglow_master"]["bindings"])
        mroot = ET.fromstring(master_xml)
        self.assertEqual(mroot.find("global/remote/red").text, "RunScript(script.koditoolbox)")
        self.assertEqual(mroot.find("global/remote/yellow").text, "RunScript(script.whattowatch)")
        self.assertEqual(mroot.find("FullscreenVideo/remote/green").text, "RunScript(script.subtitlesync)")
        self.assertEqual(mroot.find("FullscreenVideo/remote/blue").text, "Seek(85)")


class TestV30NewAddons(unittest.TestCase):
    def test_toolbox_hub_zip_safety_bundles_and_health(self):
        import io

        inst = load_addon_module("script.koditoolbox", "resources/lib/installer.py", "tb_inst")
        self.assertEqual(inst.parse_kodi_major("21.1 (21.1.0)"), 21)
        self.assertEqual(inst.parse_kodi_major("20.5 Nexus"), 20)

        plan = inst.resolve_bundle_plan("afterglow_living_room", {"script.whattowatch"})
        self.assertIn("repository.afterglow", plan["to_install"])
        self.assertIn("script.whattowatch", plan["already_installed"])

        report = inst.build_health_report(
            {
                "build_version": "21.1 (21.1.0)",
                "active_skin": "skin.afterglow",
                "installed_ids": {"repository.afterglow", "skin.afterglow", "script.koditoolbox", "service.autosubaudio"},
                "free_memory": "2048 MB",
                "packages_bytes": 5 * 1024 * 1024,
                "temp_bytes": 1024 * 1024,
            }
        )
        self.assertIn("skin.afterglow", report)
        self.assertIn("Afterglow Repo   : Installed", report)
        self.assertIn("5.0 MB", report)

        # Safe zip extraction
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr("repository.afterglow/addon.xml", '<addon id="repository.afterglow" version="1.0.0"/>')
            zf.writestr("repository.afterglow/icon.png", b"PNGDATA")
        with tempfile.TemporaryDirectory() as tmp:
            extracted = inst.extract_addon_zip_safely(buf.getvalue(), tmp, "repository.afterglow")
            self.assertTrue(os.path.isfile(os.path.join(extracted, "addon.xml")))

        # Reject zip-slip / wrong root
        evil = io.BytesIO()
        with zipfile.ZipFile(evil, "w") as zf:
            zf.writestr("repository.afterglow/../../evil.txt", "bad")
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                inst.extract_addon_zip_safely(evil.getvalue(), tmp, "repository.afterglow")

        # Bootstrap via custom opener
        class _Resp:
            def __init__(self, payload):
                self._payload = payload

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def read(self):
                return self._payload

        with tempfile.TemporaryDirectory() as tmp:
            res = inst.bootstrap_afterglow_repo_from_zip(
                tmp,
                urls=["https://example.org/repository.afterglow-1.0.0.zip"],
                opener=lambda req, timeout=15: _Resp(buf.getvalue()),
            )
            self.assertTrue(res["ok"])
            self.assertTrue(os.path.isfile(os.path.join(res["path"], "addon.xml")))

    def test_library_doctor_offline_share_guard_duplicates_and_art(self):
        la = load_addon_module("script.librarydoctor", "resources/lib/library_audit.py", "ld_audit")
        self.assertEqual(la.extract_share_prefix("smb://nas/movies/SciFi/Dune.mkv"), "smb://nas/movies/")
        self.assertEqual(la.extract_share_prefix("D:\\Movies\\Heat.mkv"), "D:/Movies/")

        movies = [
            {"title": "Dune", "year": 2021, "file": "smb://nas/movies/Dune.mkv", "art": {"poster": "p.jpg"}, "plot": "Spice", "uniqueid": {"imdb": "tt1160419"}},
            {"title": "Dune (4K)", "year": 2021, "file": "smb://nas/movies/Dune4K.mkv", "art": {}, "plot": "", "uniqueid": {"imdb": "tt1160419"}},
            {"title": "Local Film", "year": 2020, "file": "/mnt/local/film.mkv", "art": {"poster": "p.jpg", "fanart": "f.jpg"}, "plot": "Ok"},
        ]
        episodes = [
            {"showtitle": "ShowX", "tvshowid": 1, "season": 1, "episode": 1, "file": "smb://nas/tv/s1e1.mkv"},
            {"showtitle": "ShowX", "tvshowid": 1, "season": 1, "episode": 1, "file": "smb://nas/tv/s1e1_rep.mkv"},
        ]
        miss = la.audit_missing_files(movies, episodes, lambda p: p.startswith("/mnt/local/"), offline_threshold_pct=50)
        self.assertFalse(miss["safe_to_clean"])
        self.assertEqual(len(miss["offline_shares"]), 2)

        art = la.audit_missing_artwork_and_meta(movies, [])
        self.assertEqual(len(art["movie_gaps"]), 2)

        dups = la.find_duplicates(movies, episodes)
        self.assertEqual(len(dups["duplicate_movies"]), 1)
        self.assertEqual(len(dups["duplicate_episodes"]), 1)

        rep = la.format_audit_report(miss, art, dups)
        self.assertIn("Clean Blocked", rep)
        self.assertIn("Dune", rep)

    def test_subtitle_sync_shift_fps_encoding_and_cleaner(self):
        st = load_addon_module("script.subtitlesync", "resources/lib/sub_tools.py", "ss_tools")
        sample = (
            "1\n00:00:10,000 --> 00:00:12,000\nDownloaded from OpenSubtitles.org\n\n"
            "2\n00:01:00,000 --> 00:01:02,000\n[Music playing]\nHello čćžšđ!\n"
        )
        shifted = st.shift_srt_timestamps(sample, -15000)
        self.assertIn("00:00:00,000 --> 00:00:00,000", shifted)
        self.assertIn("00:00:45,000 --> 00:00:47,000", shifted)

        rescaled = st.rescale_srt_fps("1\n00:01:40,000 --> 00:01:42,000\nLine\n", 25.0, 20.0)
        self.assertIn("00:02:05,000 --> 00:02:07,500", rescaled)

        two_pt = st.rescale_two_point("1\n00:00:10,000 --> 00:00:12,000\nA\n\n2\n00:01:00,000 --> 00:01:02,000\nB\n", 10000, 12000, 60000, 62000)
        self.assertIn("00:00:12,000 --> 00:00:14,000", two_pt)

        cleaned = st.clean_srt_text(sample, strip_watermarks=True, strip_sdh=True)
        self.assertEqual(cleaned["removed_cues"], 1)
        self.assertNotIn("OpenSubtitles", cleaned["text"])
        self.assertNotIn("[Music playing]", cleaned["text"])
        self.assertIn("Hello čćžšđ!", cleaned["text"])

        cp_raw = "1\n00:00:01,000 --> 00:00:02,000\nČeština & šuma žaba đak ćevap\n".encode("cp1250")
        dec_txt, enc = st.decode_subtitle_bytes(cp_raw, fallback_encoding="cp1250")
        self.assertEqual(enc, "cp1250")
        self.assertIn("Čeština", dec_txt)

        vtt = "WEBVTT\n\n00:01.500 --> 00:03.000\nHi there!\n"
        self.assertIn("00:00:01,500 --> 00:00:03,000", st.vtt_to_srt(vtt))

    def test_quickbackup_v30_afterglow_snapshot_expanded(self):
        qb = load_addon_module("script.quickbackup", "resources/lib/backup_engine.py", "qb_v30")
        with tempfile.TemporaryDirectory() as tmp:
            for aid in ("repository.afterglow", "script.koditoolbox", "resource.images.moviegenreicons.afterglow"):
                p = os.path.join(tmp, "addon_data", aid)
                os.makedirs(p)
                with open(os.path.join(p, "settings.xml"), "w", encoding="utf-8") as f:
                    f.write("<settings/>")
            rels = [rel for _, rel in qb.collect_afterglow_snapshot_files(tmp)]
            self.assertIn("addon_data/repository.afterglow/settings.xml", rels)
            self.assertIn("addon_data/script.koditoolbox/settings.xml", rels)
            self.assertIn("addon_data/resource.images.moviegenreicons.afterglow/settings.xml", rels)


if __name__ == "__main__":
    unittest.main()
