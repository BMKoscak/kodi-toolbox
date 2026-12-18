<div align="center">

<a href="https://thebenn.me/kodi-toolbox/"><img src="docs/banner.svg" alt="kodi toolbox — 7 fast, zero-bloat Kodi add-ons tailored for Kodi 19-22, LibreELEC, Android TV and Afterglow" width="100%"></a>

<br>

<a href="https://github.com/BMKoscak/kodi-toolbox/releases/latest"><img src="https://img.shields.io/github/v/release/BMKoscak/kodi-toolbox?style=for-the-badge&labelColor=0A0A0A&color=FF6A3D&label=release" alt="Latest release"></a>
<a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-F2F0EC?style=for-the-badge&labelColor=0A0A0A" alt="MIT license"></a>
<img src="https://img.shields.io/badge/kodi%2019%20·%2020%20·%2021%20·%2022-compatible-F2F0EC?style=for-the-badge&labelColor=0A0A0A" alt="Compatible with Kodi 19 Matrix, 20 Nexus, 21 Omega and 22 Piers">
<img src="https://img.shields.io/badge/libreelec%20·%20android%20tv%20·%20pc-ready-F2F0EC?style=for-the-badge&labelColor=0A0A0A" alt="LibreELEC, CoreELEC, Fire TV, Nvidia Shield, Windows, macOS and Linux">
<img src="https://img.shields.io/badge/dependencies-zero%20pip-FF6A3D?style=for-the-badge&labelColor=0A0A0A" alt="Zero external pip dependencies">

<br><br>

**[Live Showcase & Repo URL](https://thebenn.me/kodi-toolbox/)** &nbsp;·&nbsp; **[Download Repo Zip](https://github.com/BMKoscak/kodi-toolbox/releases/latest)** &nbsp;·&nbsp; [The 7 Add-ons](#the-seven-addons) &nbsp;·&nbsp; [Afterglow Integration](#afterglow) &nbsp;·&nbsp; [Install in Kodi](#install) &nbsp;·&nbsp; [FAQ](#faq)

</div>

<br>

**Kodi Toolbox** (`repository.koditoolbox`) is a free, open-source **Kodi add-on repository** built with **pure Python 3 standard library** for **Kodi 19 Matrix, Kodi 20 Nexus, Kodi 21 Omega, and Kodi 22 Piers**. Designed to run smoothly on low-power **LibreELEC / Raspberry Pi**, **Fire TV / Android TV / Nvidia Shield**, and desktop **Windows / macOS / Linux** setups—and crafted to match the [**Afterglow**](https://github.com/BMKoscak/afterglow) *Late Show* skin—it solves everyday Kodi friction without bloated external scripts or third-party trackers.

<br>

<a id="why-kodi-toolbox"></a>
<img src="docs/h-why.svg" alt="01 — Why Kodi Toolbox" width="100%">

<table>
<tr>
<td width="50%" valign="top">

**Zero external dependencies**<br>
<sub>Every add-on runs on Python 3 stdlib and Kodi's built-in APIs (`xbmc`, `xbmcvfs`, `sqlite3`, `urllib`). No broken `script.module.*` chains, no native binaries, no background bloat.</sub>

</td>
<td width="50%" valign="top">

**Kodi 19 Matrix → 22 Piers ready**<br>
<sub>Dual compatibility layers handle `getVideoInfoTag()` vs. `setInfo()`, `xbmcvfs.translatePath()`, Kodi 21+ `filecache.*` JSON-RPC settings, and Kodi 19/20 `advancedsettings.xml`.</sub>

</td>
</tr>
<tr>
<td valign="top">

**Built for couch &amp; TV remotes**<br>
<sub>Every workflow uses crisp Kodi lists, progress bars, and compact dialogs—100% navigable with an HDMI-CEC TV remote, D-pad, gamepad, or Kore/Yatse.</sub>

</td>
<td valign="top">

**SMB / NFS / VFS native**<br>
<sub>Backups stage safely through `xbmcvfs` to NAS shares, speed tests read directly from `sources.xml`, and audio/subtitle memory works on raw NAS folders as well as Library shows.</sub>

</td>
</tr>
<tr>
<td valign="top">

**Privacy-first &amp; zero telemetry**<br>
<sub>No analytics, no tracking pixels, no anti-bot bypass hacks. Your watch history, rules, bookmarks, and SHA-256 verified backups stay on your own disk or NAS.</sub>

</td>
<td valign="top">

**Late Show visual craft**<br>
<sub>Ships custom 256×256 icons and 1280×720 cinema backdrops in <img src="https://img.shields.io/badge/-Ember-FF6A3D?style=flat-square" alt="Ember"> <img src="https://img.shields.io/badge/-Afterglow-141413?style=flat-square" alt="Afterglow"> styling—try all 5 moods live on the <a href="https://thebenn.me/kodi-toolbox/">showcase page</a>.</sub>

</td>
</tr>
</table>

<br>

<a id="the-seven-addons"></a>
<img src="docs/h-addons.svg" alt="02 — The Seven Add-ons" width="100%">

<table>
<tr>
<td width="50%" valign="top">
<img src="docs/cards/whattowatch.svg" alt="What to Watch Randomizer Kodi add-on preview"><br>
<b>What to Watch Randomizer</b> · <code>script.whattowatch</code> <code>v1.1.0</code><br>
<sub>Beat choice paralysis. Spin an unwatched movie, spoiler-safe <b>next unwatched TV episode</b>, Continue Watching in-progress item, <b>Tonight's Double Feature</b>, sitcom mini-marathon, Kodi Favourite, or Live TV/PVR channel—with genre, runtime, rating, and decade filters plus recent-spin cooldowns.</sub>
</td>
<td width="50%" valign="top">
<img src="docs/cards/quickbackup.svg" alt="Quick Settings Backup & Restore Kodi add-on preview"><br>
<b>Quick Settings Backup &amp; Restore</b> · <code>script.quickbackup</code> <code>v1.1.0</code><br>
<sub>Back up keymaps, <code>sources.xml</code>, <code>advancedsettings.xml</code>, <code>guisettings.xml</code>, <b>Afterglow skin &amp; screensaver settings</b>, and addon data to local storage or SMB/NFS shares—skipping <code>Thumbnails/</code>. Includes <b>SHA-256 integrity checks</b>, 1-click Afterglow snapshots, missing add-on detection, and zip-slip-safe restores.</sub>
</td>
</tr>
<tr>
<td valign="top">
<img src="docs/cards/autosubaudio.svg" alt="Per-Show Audio & Subtitle Memory Kodi service preview"><br>
<b>Per-Show Audio &amp; Subtitle Memory</b> · <code>service.autosubaudio</code> <code>v1.1.0</code><br>
<sub>Perfect for anime vs. live-action TV. Automatically remembers when you switch audio or subtitle tracks during an episode and reapplies your rule (<i>Full</i>, <i>Forced / Signs Only</i>, or <i>Off</i>) on every future episode—preferring higher-channel tracks, respecting SDH, with quick presets and JSON export/import.</sub>
</td>
<td valign="top">
<img src="docs/cards/netcachetuner.svg" alt="Network & Cache Tuner Kodi add-on preview"><br>
<b>Network &amp; Cache Tuner</b> · <code>script.netcachetuner</code> <code>v1.1.0</code><br>
<sub>Eliminate 4K buffering. Benchmarks real HTTP/CDN and NAS/SMB/NFS throughput with <b>jitter analysis</b>, picks shares straight from <code>sources.xml</code>, checks free RAM, and applies safe cache settings immediately via <b>Kodi 21+ Settings JSON-RPC</b> or non-destructive <code>advancedsettings.xml</code> merge on Kodi 19/20.</sub>
</td>
</tr>
<tr>
<td valign="top">
<img src="docs/cards/kodicleaner.svg" alt="Storage & Thumbnail Cleaner Kodi add-on preview"><br>
<b>Storage &amp; Thumbnail Cleaner</b> · <code>script.kodicleaner</code> <code>v1.1.0</code><br>
<sub>Built for Fire TV Sticks, Android TV boxes, and Raspberry Pis. Audits leftover installer zips, temp caches, addon caches, and <code>Thumbnails/</code> bloat. Uses a <b>read-only SQLite scan of <code>Textures13.db</code></b> (safe on Windows &amp; LibreELEC) to preview and purge orphaned artwork while protecting active logs.</sub>
</td>
<td valign="top">
<img src="docs/cards/publicfeeds.svg" alt="Public Feeds & Archive Browser Kodi video add-on preview"><br>
<b>Public Feeds &amp; Archive Browser</b> · <code>plugin.video.publicfeeds</code> <code>v1.1.0</code><br>
<sub>Watch public-domain Classic Movies, Sci-Fi &amp; Cartoons, NASA &amp; TWiT HD Tech feeds, Democracy Now &amp; DW Documentaries, Live Concerts &amp; Old-Time Radio—with 15-min caching, <b>Pinned Watchlist</b>, and custom RSS / YouTube Atom / M3U / <b>OPML import &amp; export</b>.</sub>
</td>
</tr>
<tr>
<td colspan="2" valign="top">
<img src="docs/cards/fastbrowser.svg" alt="Fast In-Kodi Web & Video Browser Kodi add-on preview" width="50%"><br>
<b>Fast In-Kodi Web &amp; Video Browser</b> · <code>plugin.video.fastbrowser</code> <code>v1.1.0</code><br>
<sub>100% in-Kodi web &amp; video browsing (even on headless LibreELEC / Raspberry Pi). Search via Google Custom Search API, DuckDuckGo Lite, or SearXNG; extract HTML5 <code>&lt;video&gt;</code>, <code>og:video</code>, JSON-LD, MP4, HLS (<code>.m3u8</code> with <b>quality variant picker</b>), and DASH streams directly into Kodi's player; queue all page clips; hand off YouTube/Vimeo/Twitch/Archive links; or read clean article text in Reader View.</sub>
</td>
</tr>
</table>

### At a Glance

| Add-on | ID | Type | Highlight Feature in `v1.1.0` |
|---|---|---|---|
| **What to Watch Randomizer** | `script.whattowatch` | Program · Video | Continue Watching Roulette &amp; Double Feature queue |
| **Quick Settings Backup &amp; Restore** | `script.quickbackup` | Program | SHA-256 checksums + 1-click Afterglow snapshot |
| **Per-Show Audio &amp; Subtitle Memory** | `service.autosubaudio` | Service · Context · Program | Multi-channel tie-breaker, SDH toggle &amp; Anime presets |
| **Network &amp; Cache Tuner** | `script.netcachetuner` | Program | Jitter-aware tuning, `sources.xml` picker &amp; history |
| **Storage &amp; Thumbnail Cleaner** | `script.kodicleaner` | Program | Read-only `Textures13.db` orphaned artwork scanner |
| **Public Feeds &amp; Archive Browser** | `plugin.video.publicfeeds` | Video · Audio | Pinned Watchlist, OPML import/export &amp; 15m disk cache |
| **Fast In-Kodi Web &amp; Video Browser** | `plugin.video.fastbrowser` | Video | HLS quality selector, Queue All Clips &amp; Reader View |

<br>

<a id="afterglow"></a>
<img src="docs/h-afterglow.svg" alt="03 — Tailored for Afterglow" width="100%">

Every add-on in **Kodi Toolbox** is tuned specifically for [**BMKoscak/afterglow**](https://github.com/BMKoscak/afterglow) (`skin.afterglow`):

- **Late Show Art in the Add-on Hub:** Every add-on ships a `256×256` dark-surface `icon.png` (`$VAR[SquareArt]`) and a `1280×720` ambient `fanart.png` (`$VAR[HubFanart]`) so focusing any tool in **Home → Add-ons** blends into Afterglow's cinema aesthetic.
- **Poster Wall &amp; Split-List Layouts:** `Public Feeds` sets `movies` / `episodes` content types with poster art for Afterglow's Poster Wall &amp; Spotlight (`MyVideoNav.xml`), while `Fast Browser` populates right-aligned `Label2` badges (`STREAM · HLS`, `YOUTUBE`, `READER`, hostnames).
- **Compact `DialogConfirm` &amp; 3-Pill Prompts:** Pick summaries stay within Afterglow's `DialogConfirm.xml` bounds and wire directly to its 3-pill `Play Now` / `Spin Again` / `Cancel` layout.
- **First-Class Afterglow Backups:** `Quick Settings Backup` includes an explicit toggle and quick snapshot for `skin.afterglow`, `screensaver.afterglow`, `resource.uisounds.afterglow`, and `keymaps/`.

<br>

<a id="install"></a>
<img src="docs/h-install.svg" alt="04 — Install in 60 Seconds" width="100%">

### Option A · Install via Kodi File Manager (No USB Stick Needed)

Works on **LibreELEC, CoreELEC, Raspberry Pi, Fire TV, Nvidia Shield, Android TV, Windows, macOS, and Linux**:

1. Open Kodi → **Settings → File Manager → Add source** → select **`<None>`**.
2. Enter the repository URL and select **OK**:
   ```text
   https://thebenn.me/kodi-toolbox/
   ```
3. Name the media source **`Kodi Toolbox`** and select **OK**.
4. Return to **Home → Add-ons → Install from zip file** (in **Afterglow**: **Home → Add-ons → Install from zip**).
5. Select **`Kodi Toolbox`** → choose **`repository.koditoolbox-1.1.0.zip`**.
6. Wait for the installed notification, then open **Install from repository → Kodi Toolbox Repository** and install any add-on you want.

### Option B · Manual Zip Download

Download `repository.koditoolbox-1.1.0.zip` directly from the [**Latest GitHub Release**](https://github.com/BMKoscak/kodi-toolbox/releases/latest) or the [**Live Showcase**](https://thebenn.me/kodi-toolbox/), copy it to your device, and install via **Add-ons → Install from zip file**.

<br>

<a id="reference"></a>
<img src="docs/h-reference.svg" alt="05 — Add-on Deep Dive" width="100%">

<details>
<summary><b>What to Watch Randomizer</b> — Filters, Spoiler-Free Episodes &amp; Double Feature</summary>
<br>

- **Next Unwatched TV Episode** scans each show and picks the lowest unwatched `(season > 0, episode)` so you never accidentally jump ahead in serialized shows.
- **Continue Watching Roulette** picks from movies/episodes with an active `resume` position.
- **Tonight's Double Feature** pairs two distinct unwatched movies whose combined runtime fits within 260 minutes and queues them into `PLAYLIST_VIDEO`.
- Spun titles enter a 20-item cooldown in `addon_data/script.whattowatch/state.json` (resettable from the menu).

</details>

<details>
<summary><b>Quick Settings Backup &amp; Restore</b> — SHA-256 Verification &amp; SMB/NFS Support</summary>
<br>

- Uses local temp staging + `xbmcvfs.copy` so backup destinations can be local folders **or** `smb://` / `nfs://` shares.
- Every archive embeds `backup_manifest.json` with per-file **SHA-256 hashes** and `installed_addons.json`; restores verify checksums and reject zip-slip paths before writing anything.
- **Afterglow Theme &amp; Keymap Quick Snapshot** saves just your Afterglow skin/screensaver/sound settings and keymaps in seconds.

</details>

<details>
<summary><b>Per-Show Audio &amp; Subtitle Memory</b> — Auto-Learn, Anime Presets &amp; Context Menu</summary>
<br>

- Runs silently in the background (`xbmc.service`). Whenever you change audio or subtitle tracks past the initial 4-second grace window, it saves the rule for that show in `rules.json`.
- Works for Library shows (`showtitle`), NAS episode filenames (`Show.Name.S01E02.mkv`), and video add-ons.
- Open the context menu (`Hold OK` / `C`) on any TV Show, Season, or Episode and choose **Audio &amp; Subtitle Memory...** to configure it directly.

</details>

<details>
<summary><b>Network &amp; Cache Tuner</b> — Kodi 21+ Settings API vs. Kodi 19/20 XML</summary>
<br>

- Measures sustained Mbps, latency, min/peak speed, and **jitter %** via HTTP chunk streaming or real Kodi VFS reads from your `sources.xml` NAS shares.
- Automatically scales `memorysize` based on free device RAM (safely capped at 256 MB on ≤2 GB sticks/Pis, 512 MB on mid devices, up to 1024 MB on desktop PCs).
- On **Kodi 21+**, writes `filecache.*` settings live via `Settings.SetSettingValue` JSON-RPC; on **Kodi 19/20**, merges `<cache>` non-destructively into `advancedsettings.xml` (with a `.bak` backup).

</details>

<details>
<summary><b>Storage &amp; Thumbnail Cleaner</b> — Safe Read-Only <code>Textures13.db</code> Inspection</summary>
<br>

- **Safe Quick Clean** targets only leftover `addons/packages/*.zip`, non-log `temp/` files, and `addon_data/*/cache` folders.
- **Orphaned Thumbnail Scanner** connects to `Database/Textures*.db` using SQLite read-only URI mode (`?mode=ro`) so Kodi never encounters file-lock errors on Windows or LibreELEC, then lists files in `Thumbnails/` no longer referenced in the database.

</details>

<details>
<summary><b>Public Feeds &amp; Archive Browser</b> — Collections, Watchlist &amp; OPML</summary>
<br>

- Pre-loaded with Internet Archive **Feature Films**, **Sci-Fi &amp; Horror**, **Classic Cartoons**, **Film Noir**, **Comedy**, **NASA**, **Tech**, **Documentaries**, **Prelinger**, **Live Concerts**, and **Old-Time Radio**, plus **TWiT HD**, **NASA YouTube**, **Blender Studio**, **Democracy Now!**, **DW Documentary**, and **PBS NewsHour**.
- Manage custom **RSS 2.0**, **YouTube Atom**, and **M3U/M3U8** feeds—or bulk-import/export via **OPML** files.

</details>

<details>
<summary><b>Fast In-Kodi Web &amp; Video Browser</b> — Google CSE, SearXNG, HLS &amp; Reader View</summary>
<br>

- Works out of the box with DuckDuckGo Lite HTML, or configure a free **Google Custom Search API Key + Engine ID (`cx`)** or self-hosted **SearXNG** instance in Add-on Settings for instant structured results.
- Extracts `<video>`, `<source>`, `og:video`, JSON-LD `contentUrl`, `.mp4`, `.webm`, `.mpd`, and `.m3u8` streams—plus an **HLS Quality Variant** picker in the context menu and **Queue All Streams on This Page**.
- Sites protected by Widevine DRM or login walls are clearly flagged with an optional external system browser handoff on Windows/macOS/Linux/Android TV.

</details>

<br>

<a id="build"></a>
<img src="docs/h-build.svg" alt="06 — Architecture & Self-Hosting" width="100%">

```text
kodi-toolbox/
├── repo_config.json                 # Single source of truth for repo ID, name, version & URL
├── addons/
│   ├── repository.koditoolbox/      # Repository pointer addon (auto-synced by build_repo.py)
│   ├── script.whattowatch/          # What to Watch Randomizer
│   ├── script.quickbackup/          # Quick Settings Backup & Restore
│   ├── service.autosubaudio/        # Per-Show Audio & Subtitle Memory
│   ├── script.netcachetuner/        # Network & Cache Tuner
│   ├── script.kodicleaner/          # Storage & Thumbnail Cleaner
│   ├── plugin.video.publicfeeds/    # Public Feeds & Archive Browser
│   └── plugin.video.fastbrowser/    # Fast In-Kodi Web & Video Browser
├── docs/                            # Late Show animated SVGs, addon cards & social-preview.png
├── tools/
│   ├── generate_icons.py            # Pure-Python 256x256 icon.png & 1280x720 fanart.png generator
│   ├── generate_docs_assets.py      # Pure-Python SVG banner, headers, cards & OG image generator
│   └── build_repo.py                # Validates XML, zips addons, emits addons.xml + SEO dist/
├── tests/                           # Mock Kodi runtime, unit tests & zip-install E2E suite
└── .github/workflows/deploy-repo.yml
```

### Build & Test Locally (Pure Python 3)

```powershell
python tools/generate_icons.py
python tools/generate_docs_assets.py
python tools/build_repo.py
python -m unittest discover -s tests -v
```

### Fork &amp; Host Your Own Repository in 3 Steps

1. Fork this repository and edit [`repo_config.json`](repo_config.json) with your `repo_id`, `repo_name`, and `author`.
2. In your fork's GitHub **Settings → Pages → Source**, select **GitHub Actions**.
3. Push to `main`—the workflow automatically computes your `https://<your-username>.github.io/<your-repo>/` URL, runs the test suite, and deploys `dist/`.

<br>

<a id="faq"></a>
<img src="docs/h-faq.svg" alt="07 — Frequently Asked Questions" width="100%">

<details>
<summary><b>Which Kodi versions and devices are supported?</b></summary>
<br>

Kodi 19 (Matrix), Kodi 20 (Nexus), Kodi 21 (Omega), and Kodi 22 (Piers) on **LibreELEC**, **CoreELEC**, **OSMC**, **Raspberry Pi**, **Amazon Fire TV**, **Google TV / Android TV**, **Nvidia Shield**, **Windows**, **macOS**, and **Linux**.

</details>

<details>
<summary><b>How do I install this on LibreELEC or a Fire TV Stick without a USB drive?</b></summary>
<br>

Add `https://thebenn.me/kodi-toolbox/` under **Settings → File Manager → Add source**, then go to **Add-ons → Install from zip file** and pick `repository.koditoolbox-1.1.0.zip`.

</details>

<details>
<summary><b>Does Network &amp; Cache Tuner overwrite my custom advancedsettings.xml?</b></summary>
<br>

No. On Kodi 21+, it uses Kodi's built-in `Settings.SetSettingValue` JSON-RPC API (`filecache.*`) directly without touching `advancedsettings.xml`. On Kodi 19/20, it creates `advancedsettings.xml.bak` and updates only `<cache>` tags while preserving all other XML settings.

</details>

<details>
<summary><b>Is Storage &amp; Thumbnail Cleaner safe while Kodi is running?</b></summary>
<br>

Yes. It queries `Textures13.db` in SQLite read-only mode (`?mode=ro`), skips active `kodi.log` / `kodi.old.log` files, never deletes `Textures13.db` itself, and shows a confirmation dialog with the exact count and MB before removing anything.

</details>

<details>
<summary><b>How do I get Anime Japanese Audio + English Subtitles automatically?</b></summary>
<br>

Either switch tracks once during playback (Per-Show Audio &amp; Subtitle Memory learns it automatically after the 4-second grace period), or open **Programs → Audio &amp; Subtitle Memory → Apply Quick Preset → Anime (Japanese Audio + English Full Subs)**—or use the context menu on any TV show.

</details>

<details>
<summary><b>Can Fast In-Kodi Web Browser play DRM sites like Netflix or Prime Video?</b></summary>
<br>

No built-in scraper can play Widevine DRM–locked websites inside Kodi without official provider plugins. Fast Browser detects DRM/login walls and offers an optional **Open in External System Browser** handoff on PC or Android TV.

</details>

<details>
<summary><b>Do YouTube feeds in Public Feeds or Fast Browser need anything extra?</b></summary>
<br>

They hand off cleanly to `plugin.video.youtube` if installed in Kodi, or resolve automatically if `yt-dlp` is installed on your OS. Direct `.mp4`, `.webm`, `.m3u8`, and Internet Archive items play natively in Kodi with zero extra add-ons.

</details>

<details>
<summary><b>Will Kodi automatically update these add-ons when you push new versions?</b></summary>
<br>

Yes. Every commit to `main` rebuilds `zips/addons.xml` and `zips/addons.xml.md5` on GitHub Pages, so Kodi detects and installs updates automatically.

</details>

<br>

<a id="license"></a>
<img src="docs/h-license.svg" alt="08 — License & Credits" width="100%">

Released under the **[MIT License](LICENSE)**: free to use, modify, fork, and distribute.

Artwork, SVG suite, and Late Show styling inspired by [**Afterglow**](https://github.com/BMKoscak/afterglow) by [BMKoscak](https://github.com/BMKoscak). Public-domain media collections powered by the [Internet Archive](https://archive.org/).

<br>

<div align="center">
<sub>Made by <a href="https://github.com/BMKoscak">BMKoscak</a> &nbsp;·&nbsp; <b>kodi toolbox<span>.</span></b></sub>
</div>
