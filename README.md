<div align="center">

<a href="https://thebenn.me/kodi-toolbox/"><img src="docs/banner.svg" alt="kodi toolbox — 10 fast, zero-bloat Kodi add-ons tailored for Kodi 19-22, LibreELEC, Android TV and Afterglow" width="100%"></a>

<br>

<a href="https://github.com/BMKoscak/kodi-toolbox/releases/latest"><img src="https://img.shields.io/github/v/release/BMKoscak/kodi-toolbox?style=for-the-badge&labelColor=0A0A0A&color=FF6A3D&label=release" alt="Latest release"></a>
<a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-F2F0EC?style=for-the-badge&labelColor=0A0A0A" alt="MIT license"></a>
<img src="https://img.shields.io/badge/kodi%2019%20·%2020%20·%2021%20·%2022-compatible-F2F0EC?style=for-the-badge&labelColor=0A0A0A" alt="Compatible with Kodi 19 Matrix, 20 Nexus, 21 Omega and 22 Piers">
<img src="https://img.shields.io/badge/libreelec%20·%20android%20tv%20·%20pc-ready-F2F0EC?style=for-the-badge&labelColor=0A0A0A" alt="LibreELEC, CoreELEC, Fire TV, Nvidia Shield, Windows, macOS and Linux">
<img src="https://img.shields.io/badge/dependencies-zero%20pip-FF6A3D?style=for-the-badge&labelColor=0A0A0A" alt="Zero external pip dependencies">

<br><br>

**[Live Showcase &amp; Config Tools](https://thebenn.me/kodi-toolbox/)** &nbsp;·&nbsp; **[Download Repo Zip](https://github.com/BMKoscak/kodi-toolbox/releases/latest)** &nbsp;·&nbsp; [The 10 Add-ons](#the-ten-addons) &nbsp;·&nbsp; [TV Screens](#screens) &nbsp;·&nbsp; [Afterglow](#afterglow) &nbsp;·&nbsp; [Install in Kodi](#install) &nbsp;·&nbsp; [FAQ](#faq)

</div>

<br>

**Kodi Toolbox** (`repository.koditoolbox`) is a free, open-source **Kodi add-on repository** built exclusively with the **Python 3 standard library** for **Kodi 19 Matrix, Kodi 20 Nexus, Kodi 21 Omega, and Kodi 22 Piers**. Designed for low-power **LibreELEC / Raspberry Pi**, **Fire TV / Android TV / Nvidia Shield**, and desktop **Windows / macOS / Linux** setups—and crafted to match the [**Afterglow**](https://github.com/BMKoscak/afterglow) *Late Show* skin—it solves everyday living-room friction without broken module dependencies or third-party trackers.

<br>

<a id="why-kodi-toolbox"></a>
<img src="docs/h-why.svg" alt="01 — Why Kodi Toolbox" width="100%">

<table>
<tr>
<td width="50%" valign="top">

**Zero external dependencies**<br>
<sub>Every add-on runs on Python 3 stdlib and Kodi's built-in APIs (`xbmc`, `xbmcvfs`, `sqlite3`, `http.server`, `urllib`). No broken `script.module.*` chains, no native binaries.</sub>

</td>
<td width="50%" valign="top">

**Kodi 19 Matrix → 22 Piers ready**<br>
<sub>Dual compatibility layers handle `getVideoInfoTag()` vs. `setInfo()`, `xbmcvfs.translatePath()`, Kodi 21+ `filecache.*` JSON-RPC settings, and Kodi 19/20 `advancedsettings.xml`.</sub>

</td>
</tr>
<tr>
<td valign="top">

**Built for couch, phone &amp; TV remotes**<br>
<sub>Includes custom `WindowXMLDialog` spotlight cards, 1-click HDMI-CEC remote keymaps, and a built-in PIN-protected LAN Phone Remote web interface.</sub>

</td>
<td valign="top">

**SMB / NFS / VFS native**<br>
<sub>Backups stage safely through `xbmcvfs` to NAS shares, speed tests read directly from `sources.xml`, and intro/track rules work on raw NAS folders too.</sub>

</td>
</tr>
<tr>
<td valign="top">

**Privacy-first &amp; static-linted**<br>
<sub>Zero telemetry, secret-scrubbing log diagnostics, and every commit passes our AST + XML repository linter (`tools/lint_addons.py`) before deployment.</sub>

</td>
<td valign="top">

**Late Show visual craft**<br>
<sub>Ships custom 256×256 icons and 1280×720 cinema backdrops in <img src="https://img.shields.io/badge/-Ember-FF6A3D?style=flat-square" alt="Ember"> <img src="https://img.shields.io/badge/-Afterglow-141413?style=flat-square" alt="Afterglow"> styling—try all 5 moods + live config tools on the <a href="https://thebenn.me/kodi-toolbox/">showcase page</a>.</sub>

</td>
</tr>
</table>

<br>

<a id="the-ten-addons"></a>
<img src="docs/h-addons.svg" alt="02 — The Ten Add-ons" width="100%">

<table>
<tr>
<td width="50%" valign="top">
<img src="docs/cards/whattowatch.svg" alt="What to Watch Randomizer Kodi add-on preview"><br>
<b>What to Watch Randomizer</b> · <code>script.whattowatch</code> <code>v2.0.0</code><br>
<sub>Custom <b>WindowXMLDialog Spotlight Card</b> with real library poster art. Spin an unwatched movie, spoiler-safe <b>next unwatched TV episode</b>, Continue Watching Roulette, <b>Tonight's Double Feature</b>, sitcom mini-marathon, Kodi Favourite, or Live TV/PVR channel—with genre/runtime/rating/decade filters and cooldowns.</sub>
</td>
<td width="50%" valign="top">
<img src="docs/cards/quickbackup.svg" alt="Quick Settings Backup & Restore Kodi add-on preview"><br>
<b>Quick Settings Backup &amp; Restore</b> · <code>script.quickbackup</code> <code>v2.0.0</code><br>
<sub>Back up keymaps, <code>sources.xml</code>, <code>advancedsettings.xml</code>, <code>guisettings.xml</code>, <b>Afterglow skin &amp; screensaver settings</b>, and addon data to local storage or SMB/NFS shares—skipping <code>Thumbnails/</code>. Includes <b>SHA-256 verification</b>, 1-click Afterglow snapshots, missing add-on checks, and zip-slip protection.</sub>
</td>
</tr>
<tr>
<td valign="top">
<img src="docs/cards/autosubaudio.svg" alt="Per-Show Audio & Subtitle Memory Kodi service preview"><br>
<b>Per-Show Audio &amp; Subtitle Memory</b> · <code>service.autosubaudio</code> <code>v2.0.0</code><br>
<sub>Perfect for anime vs. live-action TV. Automatically remembers when you switch audio or subtitle tracks during an episode and reapplies your rule (<i>Full</i>, <i>Forced / Signs Only</i>, or <i>Off</i>) on future episodes—preferring higher-channel tracks, respecting SDH, with quick presets and JSON export/import.</sub>
</td>
<td valign="top">
<img src="docs/cards/introskipper.svg" alt="Smart Intro & Credits Skipper Kodi service preview"><br>
<b>Smart Intro &amp; Credits Skipper</b> · <code>service.introskipper</code> <code>v2.0.0</code><br>
<sub>Skip openings and credits automatically via sidecar <code>.edl</code> files, Matroska <code>.chapters.xml</code> markers, or saved per-show intro windows (including a 1-click <b>+85s Anime preset</b>). Includes an <b>Idle Binge Guard</b> that pauses and asks <i>"Still watching?"</i> after N consecutive episodes.</sub>
</td>
</tr>
<tr>
<td valign="top">
<img src="docs/cards/webhookbridge.svg" alt="Smart Home & Phone Remote Bridge Kodi service preview"><br>
<b>Smart Home &amp; Phone Remote Bridge</b> · <code>service.webhookbridge</code> <code>v2.0.0</code><br>
<sub>Fire JSON webhooks on <code>play</code>, <code>pause</code>, <code>resume</code>, and <code>stop</code> to <b>Home Assistant</b>, Node-RED, Ntfy, or Discord (dim living-room lights automatically). Includes an optional PIN-protected <b>LAN Phone Remote</b> web page to beam streams, TV toasts, or randomizer spins from your phone.</sub>
</td>
<td valign="top">
<img src="docs/cards/keymapdoctor.svg" alt="Remote Keymap Studio & Log Doctor Kodi add-on preview"><br>
<b>Remote Keymap Studio &amp; Log Doctor</b> · <code>script.keymapdoctor</code> <code>v2.0.0</code><br>
<sub>Install TV remote presets (Fullscreen Back = Stop, Colour buttons for What to Watch, Subtitles, Audio, and +85s Skip) with live <code>Action(reloadkeymaps)</code>. Also inspects <code>kodi.log</code> errors &amp; Python tracebacks while scrubbing SMB/HTTP passwords and API keys.</sub>
</td>
</tr>
<tr>
<td valign="top">
<img src="docs/cards/netcachetuner.svg" alt="Network & Cache Tuner Kodi add-on preview"><br>
<b>Network &amp; Cache Tuner</b> · <code>script.netcachetuner</code> <code>v2.0.0</code><br>
<sub>Eliminate 4K buffering. Benchmarks real HTTP/CDN and NAS/SMB/NFS throughput with <b>jitter analysis</b>, picks shares straight from <code>sources.xml</code>, checks free RAM, and applies safe cache settings via <b>Kodi 21+ Settings JSON-RPC</b> or non-destructive <code>advancedsettings.xml</code> merge on Kodi 19/20.</sub>
</td>
<td valign="top">
<img src="docs/cards/kodicleaner.svg" alt="Storage & Thumbnail Cleaner Kodi add-on preview"><br>
<b>Storage &amp; Thumbnail Cleaner</b> · <code>script.kodicleaner</code> <code>v2.0.0</code><br>
<sub>Built for Fire TV Sticks, Android TV boxes, and Raspberry Pis. Audits leftover installer zips, temp caches, addon caches, and <code>Thumbnails/</code> bloat using a <b>read-only SQLite scan of <code>Textures13.db</code></b> to purge orphaned artwork while keeping active logs untouched.</sub>
</td>
</tr>
<tr>
<td valign="top">
<img src="docs/cards/publicfeeds.svg" alt="Public Feeds & Archive Browser Kodi video add-on preview"><br>
<b>Public Feeds &amp; Archive Browser</b> · <code>plugin.video.publicfeeds</code> <code>v2.0.0</code><br>
<sub>Watch public-domain Classic Movies, Sci-Fi &amp; Cartoons, NASA &amp; TWiT HD Tech feeds, Democracy Now &amp; DW Documentaries, Live Concerts &amp; Old-Time Radio—with 15-min caching, <b>Pinned Watchlist</b>, and custom RSS / YouTube Atom / M3U / <b>OPML import &amp; export</b>.</sub>
</td>
<td valign="top">
<img src="docs/cards/fastbrowser.svg" alt="Fast In-Kodi Web & Video Browser Kodi add-on preview"><br>
<b>Fast In-Kodi Web &amp; Video Browser</b> · <code>plugin.video.fastbrowser</code> <code>v2.0.0</code><br>
<sub>100% in-Kodi web &amp; video browsing (even on headless LibreELEC / Raspberry Pi). Search via Google Custom Search API, DuckDuckGo Lite, or SearXNG; extract MP4/HLS (with <b>quality variant picker</b>)/DASH streams; queue all page clips; hand off YouTube/Vimeo/Twitch/Archive; or open Reader View.</sub>
</td>
</tr>
</table>

### At a Glance

| Add-on | ID | Type | Highlight Feature in `v2.0.0` |
|---|---|---|---|
| **What to Watch Randomizer** | `script.whattowatch` | Program · Video | Custom `WindowXMLDialog` Poster Spotlight Card |
| **Quick Settings Backup &amp; Restore** | `script.quickbackup` | Program | SHA-256 integrity checks + Afterglow Snapshot |
| **Per-Show Audio &amp; Subtitle Memory** | `service.autosubaudio` | Service · Context · Program | Multi-channel audio match, SDH &amp; Anime presets |
| **Smart Intro &amp; Credits Skipper** | `service.introskipper` | Service · Program | `.edl` / `.chapters.xml` skipper + Idle Binge Guard |
| **Smart Home &amp; Phone Remote Bridge** | `service.webhookbridge` | Service · Program | Home Assistant webhooks + PIN LAN Phone Remote |
| **Remote Keymap Studio &amp; Log Doctor** | `script.keymapdoctor` | Program | Live `reloadkeymaps` presets + secret-scrubbing logs |
| **Network &amp; Cache Tuner** | `script.netcachetuner` | Program | Jitter-aware tuning, `sources.xml` picker &amp; history |
| **Storage &amp; Thumbnail Cleaner** | `script.kodicleaner` | Program | Read-only `Textures13.db` orphaned artwork scanner |
| **Public Feeds &amp; Archive Browser** | `plugin.video.publicfeeds` | Video · Audio | Pinned Watchlist, OPML import/export &amp; 15m cache |
| **Fast In-Kodi Web &amp; Video Browser** | `plugin.video.fastbrowser` | Video | HLS quality selector, Queue All Clips &amp; Reader View |

<br>

<a id="screens"></a>
<img src="docs/h-screens.svg" alt="03 — Screens & Live Tools" width="100%">

<table>
<tr>
<td width="50%" valign="top"><img src="docs/screens/screen-hub.svg" alt="Afterglow Add-on Hub running Kodi Toolbox"><br><b>Afterglow Add-on Hub</b><br><sub>All 10 add-ons ship custom Late Show icons and 1280×720 fanart backdrops.</sub></td>
<td width="50%" valign="top"><img src="docs/screens/screen-spotlight.svg" alt="What to Watch custom WindowXMLDialog Spotlight Card"><br><b>Custom Spotlight Card</b><br><sub>Built-in 1080i <code>WindowXMLDialog</code> with poster, rating badge, and 4 action pills.</sub></td>
</tr>
<tr>
<td valign="top"><img src="docs/screens/screen-tuner.svg" alt="Network & Cache Tuner benchmark HUD"><br><b>Network &amp; Cache Tuner HUD</b><br><sub>Real-time SMB/HTTP throughput, jitter %, and RAM-capped cache profile.</sub></td>
<td valign="top"><img src="docs/screens/screen-browser.svg" alt="Fast In-Kodi Web & Video Browser stream extractor"><br><b>In-Kodi Web &amp; HLS Browser</b><br><sub>Direct stream extraction, HLS quality picker, and clean Reader View.</sub></td>
</tr>
</table>

> **Live Browser Tools on [`thebenn.me/kodi-toolbox`](https://thebenn.me/kodi-toolbox/):** Test all **5 Afterglow mood swatches**, generate custom **`advancedsettings.xml` / Kodi 21+ cache settings**, build a **`toolbox-keymap.xml`** with checkboxes, and search/filter all 10 add-ons right in your browser.

<br>

<a id="afterglow"></a>
<img src="docs/h-afterglow.svg" alt="04 — Tailored for Afterglow" width="100%">

Every add-on in **Kodi Toolbox** is crafted to complement [**BMKoscak/afterglow**](https://github.com/BMKoscak/afterglow) (`skin.afterglow`):

- **Late Show Art in the Add-on Hub:** Every package ships a `256×256` dark-surface `icon.png` (`$VAR[SquareArt]`) and a `1280×720` ambient `fanart.png` (`$VAR[HubFanart]`).
- **Poster Wall &amp; Split-List Layouts:** `Public Feeds` sets `movies` / `episodes` content types with poster art for Afterglow's Poster Wall &amp; Spotlight (`MyVideoNav.xml`), while `Fast Browser` populates right-aligned `Label2` badges (`STREAM · HLS`, `YOUTUBE`, `READER`, hostnames).
- **Custom 1080i Spotlight &amp; Compact Dialogs:** `What to Watch` includes a native Late Show `WindowXMLDialog` (`whattowatch_card.xml`) with automatic fallback to Afterglow's 3-pill `DialogConfirm.xml`.
- **First-Class Afterglow Backups:** `Quick Settings Backup` includes a 1-click snapshot for `skin.afterglow`, `screensaver.afterglow`, `resource.uisounds.afterglow`, and `keymaps/`.

<br>

<a id="install"></a>
<img src="docs/h-install.svg" alt="05 — Install in 60 Seconds" width="100%">

### Option A · Install via Kodi File Manager (No USB Stick Needed)

Works on **LibreELEC, CoreELEC, Raspberry Pi, Fire TV, Nvidia Shield, Android TV, Windows, macOS, and Linux**:

1. Open Kodi → **Settings → File Manager → Add source** → select **`<None>`**.
2. Enter the repository URL and select **OK**:
   ```text
   https://thebenn.me/kodi-toolbox/
   ```
3. Name the media source **`Kodi Toolbox`** and select **OK**.
4. Return to **Home → Add-ons → Install from zip file** (in **Afterglow**: **Home → Add-ons → Install from zip**).
5. Select **`Kodi Toolbox`** → choose **`repository.koditoolbox-2.0.0.zip`**.
6. Open **Install from repository → Kodi Toolbox Repository** and install any of the 10 add-ons.

### Option B · Manual Zip Download

Download `repository.koditoolbox-2.0.0.zip` directly from the [**Latest GitHub Release**](https://github.com/BMKoscak/kodi-toolbox/releases/latest) or the [**Live Showcase**](https://thebenn.me/kodi-toolbox/), copy it to your device, and install via **Add-ons → Install from zip file**.

<br>

<a id="reference"></a>
<img src="docs/h-reference.svg" alt="06 — Add-on Deep Dive" width="100%">

<details>
<summary><b>What to Watch Randomizer</b> — Spotlight Card, Spoiler-Free Episodes &amp; Double Feature</summary>
<br>

- Displays picks in a custom 1080i `WindowXMLDialog` (`Play Now`, `Spin Again`, `Exclude`, `Cancel`) with library poster art.
- **Next Unwatched TV Episode** selects the lowest unwatched `(season > 0, episode)` per show; **Continue Watching** spins in-progress `resume` items; **Tonight's Double Feature** pairs 2 movies within 260 minutes.

</details>

<details>
<summary><b>Quick Settings Backup &amp; Restore</b> — SHA-256 Verification &amp; SMB/NFS Support</summary>
<br>

- Stages archives locally and copies via `xbmcvfs.copy` so backup folders can live on local disks or `smb://` / `nfs://` NAS shares.
- Embeds per-file **SHA-256 checksums** and `installed_addons.json` inside `backup_manifest.json`; verifies hashes and rejects zip-slip paths before restoring.

</details>

<details>
<summary><b>Per-Show Audio &amp; Subtitle Memory</b> — Multi-Channel Match, SDH &amp; Anime Presets</summary>
<br>

- Learns audio/subtitle changes automatically during playback after a 4-second grace window and stores per-show rules in `rules.json`.
- Prefers higher channel counts (e.g., 5.1/Atmos over stereo), respects the `prefer_sdh` toggle, and supports context menu editing + Anime presets.

</details>

<details>
<summary><b>Smart Intro &amp; Credits Skipper</b> — EDL, Chapters XML &amp; Idle Binge Guard</summary>
<br>

- Reads sidecar `.edl` and Matroska `.chapters.xml` (`ChapterAtom`) files or per-show intro timestamps (`0s → 85s` preset).
- Tracks consecutive episode plays via `BingeGuard` and pauses to ask *"Still watching?"* when the threshold is reached.

</details>

<details>
<summary><b>Smart Home &amp; Phone Remote Bridge</b> — Home Assistant Webhooks &amp; LAN Receiver</summary>
<br>

- Fires non-blocking JSON payloads on `play`/`pause`/`resume`/`stop` to Home Assistant, Node-RED, Ntfy, or Discord.
- Optional PIN-protected `ThreadingHTTPServer` serves a dark mobile web UI on `http://<kodi-ip>:8765/` (`POST /play`, `/notify`, `/random`).

</details>

<details>
<summary><b>Remote Keymap Studio &amp; Log Doctor</b> — Live Keymaps &amp; Secret-Scrubbing Diagnostics</summary>
<br>

- Writes `userdata/keymaps/toolbox-keymap.xml` from presets or multi-select bindings and applies immediately via `Action(reloadkeymaps)`.
- Analyzes `kodi.log` errors and tracebacks by category while redacting `smb://user:pass@`, `http://user:pass@`, `api_key=`, `token=`, and `password=`.

</details>

<details>
<summary><b>Network &amp; Cache Tuner</b> — Kodi 21+ Settings API vs. Kodi 19/20 XML</summary>
<br>

- Benchmarks HTTP or `sources.xml` NAS shares with min/peak Mbps and **jitter %**, computes RAM-safe budgets, and writes via `Settings.SetSettingValue` (Kodi 21+) or `.bak`-backed `advancedsettings.xml` merge (Kodi 19/20).

</details>

<details>
<summary><b>Storage &amp; Thumbnail Cleaner</b> — Safe Read-Only <code>Textures13.db</code> Inspection</summary>
<br>

- Cleans `addons/packages/*.zip`, non-log `temp/` files, and `addon_data/*/cache` folders, plus unreferenced `Thumbnails/` files via SQLite `?mode=ro`.

</details>

<details>
<summary><b>Public Feeds &amp; Archive Browser</b> — Collections, Watchlist &amp; OPML</summary>
<br>

- Streams Internet Archive `MPEG4`/`h.264` feature films, sci-fi, cartoons, documentaries, concerts, and Old-Time Radio, plus TWiT HD, NASA, Blender Studio, Democracy Now!, DW, and PBS NewsHour—with 15m disk caching, Pinned Watchlist, and OPML import/export.

</details>

<details>
<summary><b>Fast In-Kodi Web &amp; Video Browser</b> — Google CSE, SearXNG, HLS &amp; Reader View</summary>
<br>

- Searches via Google Custom Search API, DuckDuckGo Lite, or SearXNG; extracts HTML5/MP4/HLS/DASH streams; includes an **HLS Quality Variant** picker and **Queue All Streams**; flags DRM/login walls with an optional external browser launch; and provides Reader View + bookmarks.

</details>

<br>

<a id="build"></a>
<img src="docs/h-build.svg" alt="07 — Architecture & Linter" width="100%">

```text
kodi-toolbox/
├── repo_config.json                 # Single source of truth for repo ID, name, version & URL
├── addons/                          # 11 packages: repository.koditoolbox + 10 pure-Python addons
│   ├── repository.koditoolbox/      # Auto-synced repository addon
│   ├── script.whattowatch/          # Randomizer + 1080i WindowXMLDialog Spotlight Card
│   ├── script.quickbackup/          # SHA-256 Backup & Restore + Afterglow Snapshots
│   ├── service.autosubaudio/        # Per-Show Audio & Subtitle Memory
│   ├── service.introskipper/        # Smart Intro & Credits Skipper + Binge Guard
│   ├── service.webhookbridge/       # Smart Home Webhooks + LAN Phone Remote
│   ├── script.keymapdoctor/         # Remote Keymap Studio + Redacted Log Doctor
│   ├── script.netcachetuner/        # Network & Cache Tuner (Kodi 19-22)
│   ├── script.kodicleaner/          # Storage & Thumbnail Cleaner (read-only Textures13.db)
│   ├── plugin.video.publicfeeds/    # Public Feeds, Watchlist, OPML & Archive Browser
│   └── plugin.video.fastbrowser/    # Fast In-Kodi Web, HLS & Video Browser
├── docs/                            # Animated SVGs, 10 cards, 4 TV screens & social-preview.png
├── tools/
│   ├── generate_icons.py            # Pure-Python 256x256 icon.png & 1280x720 fanart.png
│   ├── generate_docs_assets.py      # Pure-Python SVGs, 4 TV screens & OpenGraph image
│   ├── lint_addons.py               # AST, XML, PNG, settings.xml & strings.po static linter
│   └── build_repo.py                # Validates, zips, builds addons.xml + SEO Late Show dist/
└── tests/                           # Mock Kodi runtime, unit tests & zip-install E2E suite
```

### Build, Lint &amp; Test Locally (Pure Python 3)

```powershell
python tools/generate_icons.py
python tools/generate_docs_assets.py
python tools/build_repo.py
python tools/lint_addons.py
python -m unittest discover -s tests -v
```

<br>

<a id="faq"></a>
<img src="docs/h-faq.svg" alt="08 — Frequently Asked Questions" width="100%">

<details>
<summary><b>Which Kodi versions and devices are supported?</b></summary>
<br>

Kodi 19 (Matrix), Kodi 20 (Nexus), Kodi 21 (Omega), and Kodi 22 (Piers) on **LibreELEC**, **CoreELEC**, **OSMC**, **Raspberry Pi**, **Amazon Fire TV**, **Google TV / Android TV**, **Nvidia Shield**, **Windows**, **macOS**, and **Linux**.

</details>

<details>
<summary><b>How do I install this on LibreELEC or a Fire TV Stick without a USB drive?</b></summary>
<br>

Add `https://thebenn.me/kodi-toolbox/` under **Settings → File Manager → Add source**, then go to **Add-ons → Install from zip file** and pick `repository.koditoolbox-2.0.0.zip`.

</details>

<details>
<summary><b>How does Smart Intro Skipper work without an external database server?</b></summary>
<br>

It checks sidecar `.edl` and Matroska `.chapters.xml` files next to your media, or lets you save a per-show skip window (such as the 1-click `+85s` anime preset) locally in `rules.json`—zero cloud servers or accounts needed.

</details>

<details>
<summary><b>Is the Smart Home Webhook &amp; Phone Remote Bridge safe on my home Wi-Fi?</b></summary>
<br>

The LAN Phone Remote is disabled by default; when enabled, it stays on your local network and supports a PIN/token verified via constant-time comparison (`hmac.compare_digest`).

</details>

<details>
<summary><b>Does Keymap Studio or Log Doctor overwrite my existing keymaps or leak passwords?</b></summary>
<br>

No. Keymap Studio writes strictly to `userdata/keymaps/toolbox-keymap.xml` (removable in 1 click), and Log Doctor automatically redacts `smb://user:pass@`, `http://user:pass@`, `api_key=`, `token=`, and `password=` before showing or exporting reports.

</details>

<details>
<summary><b>Is Storage &amp; Thumbnail Cleaner safe while Kodi is running?</b></summary>
<br>

Yes. It queries `Textures13.db` in SQLite read-only mode (`?mode=ro`), skips active `kodi.log` / `kodi.old.log` files, and shows an exact MB breakdown before removing anything.

</details>

<details>
<summary><b>Can Fast In-Kodi Web Browser play DRM sites like Netflix or Prime Video?</b></summary>
<br>

No built-in scraper can play Widevine DRM–locked websites inside Kodi without official provider plugins. Fast Browser detects DRM/login walls and offers an optional **Open in External System Browser** handoff on PC or Android TV.

</details>

<details>
<summary><b>Will Kodi automatically update these add-ons when new versions are released?</b></summary>
<br>

Yes. Every commit to `main` runs `lint_addons.py`, runs the test suite, and rebuilds `zips/addons.xml` and `zips/addons.xml.md5` on GitHub Pages so Kodi updates automatically.

</details>

<br>

<a id="license"></a>
<img src="docs/h-license.svg" alt="09 — License & Credits" width="100%">

Released under the **[MIT License](LICENSE)** — see [CHANGELOG.md](CHANGELOG.md) and [CONTRIBUTING.md](CONTRIBUTING.md).

Artwork, SVG suite, and Late Show styling inspired by [**Afterglow**](https://github.com/BMKoscak/afterglow) by [BMKoscak](https://github.com/BMKoscak). Public-domain media collections powered by the [Internet Archive](https://archive.org/).

<br>

<div align="center">
<sub>Made by <a href="https://github.com/BMKoscak">BMKoscak</a> &nbsp;·&nbsp; <b>kodi toolbox<span>.</span></b></sub>
</div>
