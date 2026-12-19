<div align="center">

<a href="https://thebenn.me/kodi-toolbox/"><img src="docs/banner.svg" alt="kodi toolbox — 13 fast, zero-bloat Kodi add-ons + 1-click Afterglow Repository setup for Kodi 19-22" width="100%"></a>

<br>

<a href="https://github.com/BMKoscak/kodi-toolbox/releases/latest"><img src="https://img.shields.io/github/v/release/BMKoscak/kodi-toolbox?style=for-the-badge&labelColor=0A0A0A&color=FF6A3D&label=release" alt="Latest release"></a>
<a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-F2F0EC?style=for-the-badge&labelColor=0A0A0A" alt="MIT license"></a>
<img src="https://img.shields.io/badge/kodi%2019%20·%2020%20·%2021%20·%2022-compatible-F2F0EC?style=for-the-badge&labelColor=0A0A0A" alt="Compatible with Kodi 19 Matrix, 20 Nexus, 21 Omega and 22 Piers">
<img src="https://img.shields.io/badge/afterglow%20repo-included-FF6A3D?style=for-the-badge&labelColor=0A0A0A" alt="Official Afterglow Repository included">
<img src="https://img.shields.io/badge/dependencies-zero%20pip-F2F0EC?style=for-the-badge&labelColor=0A0A0A" alt="Zero external pip dependencies">

<br><br>

**[Live Showcase &amp; Config Tools](https://thebenn.me/kodi-toolbox/)** &nbsp;·&nbsp; **[Download Repo Zip](https://github.com/BMKoscak/kodi-toolbox/releases/latest)** &nbsp;·&nbsp; [13 Add-ons + Afterglow](#the-thirteen-addons) &nbsp;·&nbsp; [TV Screens](#screens) &nbsp;·&nbsp; [Afterglow Duo](#afterglow) &nbsp;·&nbsp; [Install in Kodi](#install) &nbsp;·&nbsp; [FAQ](#faq)

</div>

<br>

**Kodi Toolbox** (`repository.koditoolbox`) is a free, open-source **Kodi add-on repository** built exclusively with the **Python 3 standard library** for **Kodi 19 Matrix, Kodi 20 Nexus, Kodi 21 Omega, and Kodi 22 Piers**. Now in **`v3.0.0`**, it bundles the official [**Afterglow Repository**](https://github.com/BMKoscak/afterglow) (`repository.afterglow`) with **three effortless installation paths**, expands to **13 living-room power tools (15 packages total)**, and adds SHA-256 sidecar checksums + a machine-readable `catalog.json` API.

<br>

<a id="why-kodi-toolbox"></a>
<img src="docs/h-why.svg" alt="01 — Why Kodi Toolbox" width="100%">

<table>
<tr>
<td width="50%" valign="top">

**Afterglow Skin &amp; Repo included**<br>
<sub>Install the official <code>repository.afterglow</code> from the <b>same File Manager source</b>, inside <code>Kodi Toolbox Repository</code>, or via the 1-click wizard inside <b>Kodi Toolbox Hub</b>.</sub>

</td>
<td width="50%" valign="top">

**Zero external dependencies**<br>
<sub>Every add-on runs on Python 3 stdlib and Kodi's built-in APIs (<code>xbmc</code>, <code>xbmcvfs</code>, <code>sqlite3</code>, <code>http.server</code>, <code>urllib</code>). No broken <code>script.module.*</code> chains or native binaries.</sub>

</td>
</tr>
<tr>
<td valign="top">

**Kodi 19 Matrix → 22 Piers ready**<br>
<sub>Dual compatibility layers handle <code>getVideoInfoTag()</code> vs. <code>setInfo()</code>, <code>xbmcvfs.translatePath()</code>, Kodi 21+ <code>filecache.*</code> JSON-RPC settings, and Kodi 19/20 <code>advancedsettings.xml</code>.</sub>

</td>
<td valign="top">

**Built for couch, phone &amp; NAS**<br>
<sub>Custom <code>WindowXMLDialog</code> Hub &amp; Spotlight cards, offline-share NAS library guards, CP1250→UTF-8 subtitle fixes, HDMI-CEC remote keymaps, and a PIN-protected LAN Phone Remote.</sub>

</td>
</tr>
<tr>
<td valign="top">

**SHA-256 verified &amp; static-linted**<br>
<sub>Every zip ships a <code>.sha256</code> sidecar and appears in <code>catalog.json</code>. Every commit passes our AST + XML repository linter (<code>tools/lint_addons.py</code>) and E2E zip-install suite.</sub>

</td>
<td valign="top">

**Late Show visual craft**<br>
<sub>Ships custom 256×256 icons and 1280×720 cinema backdrops in <img src="https://img.shields.io/badge/-Ember-FF6A3D?style=flat-square" alt="Ember"> <img src="https://img.shields.io/badge/-Afterglow-141413?style=flat-square" alt="Afterglow"> styling—try all 5 moods, Bundle Recommender &amp; live tools on the <a href="https://thebenn.me/kodi-toolbox/">showcase page</a>.</sub>

</td>
</tr>
</table>

<br>

<a id="the-thirteen-addons"></a>
<img src="docs/h-addons.svg" alt="02 — The Thirteen Add-ons + Afterglow Repo" width="100%">

<table>
<tr>
<td width="50%" valign="top">
<img src="docs/cards/koditoolbox.svg" alt="Kodi Toolbox Hub & Afterglow Setup preview"><br>
<b>Kodi Toolbox Hub &amp; Afterglow Setup</b> · <code>script.koditoolbox</code> <code>v3.0.0</code><br>
<sub>Unified Late Show <b>1080i <code>WindowXMLDialog</code></b> control center. Install <code>repository.afterglow</code> &amp; <code>skin.afterglow</code> in 1 click (and switch active skin), deploy <b>5 curated add-on bundles</b>, launch any of the 13 tools, or open a live system health report.</sub>
</td>
<td width="50%" valign="top">
<img src="docs/cards/afterglow-repo.svg" alt="Bundled Afterglow Repository preview"><br>
<b>Afterglow Repository (Official)</b> · <code>repository.afterglow</code> <code>v1.0.0</code><br>
<sub>Bundled verbatim from <a href="https://github.com/BMKoscak/afterglow">BMKoscak/afterglow</a> (GPL-3.0, Nexus <code>20.x</code> &amp; Omega <code>21+</code> multi-<code>&lt;dir&gt;</code>). Installs the Afterglow skin, Late Show screensaver, cinema sounds, genre icons &amp; weather icons with automatic updates.</sub>
</td>
</tr>
<tr>
<td valign="top">
<img src="docs/cards/librarydoctor.svg" alt="Library & Artwork Doctor preview"><br>
<b>Library &amp; Artwork Doctor</b> · <code>script.librarydoctor</code> <code>v3.0.0</code><br>
<sub>Audits your library for missing files, <b>blocks <code>VideoLibrary.Clean</code> when an SMB/NFS share is offline</b>, groups duplicate movies (<code>IMDB</code>/<code>TMDB</code>/title+year) &amp; TV episodes, and finds missing posters/fanart for Afterglow's Poster Wall.</sub>
</td>
<td valign="top">
<img src="docs/cards/subtitlesync.svg" alt="Subtitle Sync & SRT Cleaner preview"><br>
<b>Subtitle Sync &amp; SRT Cleaner</b> · <code>script.subtitlesync</code> <code>v3.0.0</code><br>
<sub>Fix sidecar <code>.srt</code>/<code>.vtt</code> files right inside Kodi: shift timing (<code>±ms</code>), rescale progressive FPS drift (<code>23.976 ↔ 24 ↔ 25 fps</code>), repair <b>CP1250/ISO-8859-2 mojibake (č/ć/ž/š/đ)</b> to UTF-8, strip watermark ads &amp; optional SDH tags, with automatic <code>.bak</code> restore.</sub>
</td>
</tr>
<tr>
<td valign="top">
<img src="docs/cards/whattowatch.svg" alt="What to Watch Randomizer Kodi add-on preview"><br>
<b>What to Watch Randomizer</b> · <code>script.whattowatch</code> <code>v3.0.0</code><br>
<sub>Custom <b>WindowXMLDialog Spotlight Card</b> with real library poster art. Spin an unwatched movie, spoiler-safe <b>next unwatched TV episode</b>, Continue Watching Roulette, <b>Tonight's Double Feature</b>, sitcom mini-marathon, Kodi Favourite, or Live TV/PVR channel.</sub>
</td>
<td valign="top">
<img src="docs/cards/quickbackup.svg" alt="Quick Settings Backup & Restore Kodi add-on preview"><br>
<b>Quick Settings Backup &amp; Restore</b> · <code>script.quickbackup</code> <code>v3.0.0</code><br>
<sub>Back up keymaps, <code>sources.xml</code>, <code>advancedsettings.xml</code>, <code>guisettings.xml</code>, <b>Afterglow skin/repo/icon packs &amp; Hub settings</b> to local or SMB/NFS shares—skipping <code>Thumbnails/</code>. Includes <b>SHA-256 verification</b>, zip-slip protection &amp; 1-click missing add-on reinstall.</sub>
</td>
</tr>
<tr>
<td valign="top">
<img src="docs/cards/autosubaudio.svg" alt="Per-Show Audio & Subtitle Memory Kodi service preview"><br>
<b>Per-Show Audio &amp; Subtitle Memory</b> · <code>service.autosubaudio</code> <code>v3.0.0</code><br>
<sub>Perfect for anime vs. live-action TV. Automatically remembers when you switch audio or subtitle tracks during an episode and reapplies your rule (<i>Full</i>, <i>Forced / Signs Only</i>, or <i>Off</i>) on future episodes—preferring higher-channel tracks, SDH &amp; Anime presets.</sub>
</td>
<td valign="top">
<img src="docs/cards/introskipper.svg" alt="Smart Intro & Credits Skipper Kodi service preview"><br>
<b>Smart Intro &amp; Credits Skipper</b> · <code>service.introskipper</code> <code>v3.0.0</code><br>
<sub>Skip openings and credits automatically via sidecar <code>.edl</code> files, Matroska <code>.chapters.xml</code> markers, or saved per-show intro windows (including a 1-click <b>+85s Anime preset</b>). Includes an <b>Idle Binge Guard</b> that pauses and asks <i>"Still watching?"</i>.</sub>
</td>
</tr>
<tr>
<td valign="top">
<img src="docs/cards/webhookbridge.svg" alt="Smart Home & Phone Remote Bridge Kodi service preview"><br>
<b>Smart Home &amp; Phone Remote Bridge</b> · <code>service.webhookbridge</code> <code>v3.0.0</code><br>
<sub>Fire JSON webhooks on <code>play</code>, <code>pause</code>, <code>resume</code>, and <code>stop</code> to <b>Home Assistant</b>, Node-RED, Ntfy, or Discord. Includes an optional PIN-protected <b>LAN Phone Remote</b> web page to beam streams, TV toasts, or randomizer spins from your phone.</sub>
</td>
<td valign="top">
<img src="docs/cards/keymapdoctor.svg" alt="Remote Keymap Studio & Log Doctor Kodi add-on preview"><br>
<b>Remote Keymap Studio &amp; Log Doctor</b> · <code>script.keymapdoctor</code> <code>v3.0.0</code><br>
<sub>Install TV remote presets—including the new <b>Afterglow + Toolbox Master Remote</b> (Hub, What to Watch, Subtitle Sync, +85s Skip &amp; Back=Stop)—with live <code>reloadkeymaps</code>. Inspects <code>kodi.log</code> errors while redacting SMB/HTTP passwords and API keys.</sub>
</td>
</tr>
<tr>
<td valign="top">
<img src="docs/cards/netcachetuner.svg" alt="Network & Cache Tuner Kodi add-on preview"><br>
<b>Network &amp; Cache Tuner</b> · <code>script.netcachetuner</code> <code>v3.0.0</code><br>
<sub>Eliminate 4K buffering. Benchmarks real HTTP/CDN and NAS/SMB/NFS throughput with <b>jitter analysis</b>, picks shares straight from <code>sources.xml</code>, checks free RAM, and applies safe cache settings via <b>Kodi 21+ Settings JSON-RPC</b> or <code>advancedsettings.xml</code>.</sub>
</td>
<td valign="top">
<img src="docs/cards/kodicleaner.svg" alt="Storage & Thumbnail Cleaner Kodi add-on preview"><br>
<b>Storage &amp; Thumbnail Cleaner</b> · <code>script.kodicleaner</code> <code>v3.0.0</code><br>
<sub>Built for Fire TV Sticks, Android TV boxes, and Raspberry Pis. Audits leftover installer zips, temp caches, addon caches, and <code>Thumbnails/</code> bloat using a <b>read-only SQLite scan of <code>Textures13.db</code></b> while keeping active logs untouched.</sub>
</td>
</tr>
<tr>
<td valign="top">
<img src="docs/cards/publicfeeds.svg" alt="Public Feeds & Archive Browser Kodi video add-on preview"><br>
<b>Public Feeds &amp; Archive Browser</b> · <code>plugin.video.publicfeeds</code> <code>v3.0.0</code><br>
<sub>Watch public-domain Classic Movies, Sci-Fi &amp; Cartoons, NASA &amp; TWiT HD Tech feeds, Democracy Now &amp; DW Documentaries, Live Concerts &amp; Old-Time Radio—with 15-min caching, <b>Pinned Watchlist</b>, and custom RSS / YouTube Atom / M3U / <b>OPML import &amp; export</b>.</sub>
</td>
<td valign="top">
<img src="docs/cards/fastbrowser.svg" alt="Fast In-Kodi Web & Video Browser Kodi add-on preview"><br>
<b>Fast In-Kodi Web &amp; Video Browser</b> · <code>plugin.video.fastbrowser</code> <code>v3.0.0</code><br>
<sub>100% in-Kodi web &amp; video browsing (even on headless LibreELEC / Raspberry Pi). Search via Google Custom Search API, DuckDuckGo Lite, or SearXNG; extract MP4/HLS (with <b>quality variant picker</b>)/DASH streams; queue all page clips; hand off YouTube/Vimeo/Twitch; or open Reader View.</sub>
</td>
</tr>
</table>

### At a Glance

| Package | ID | Type | Highlight Feature in `v3.0.0` |
|---|---|---|---|
| **Kodi Toolbox Hub &amp; Afterglow Setup** | `script.koditoolbox` | Program | 1-click Afterglow Repo/Skin setup, 5 bundles &amp; health check |
| **Afterglow Repository (Companion)** | `repository.afterglow` | Repository | Official upstream `v1.0.0` (`20.x` + `21+`, GPL-3.0) |
| **Library &amp; Artwork Doctor** | `script.librarydoctor` | Program | NAS offline-share guard, duplicate finder &amp; Poster Wall check |
| **Subtitle Sync &amp; SRT Cleaner** | `script.subtitlesync` | Program | Timing shift, FPS rescale, CP1250→UTF-8 &amp; ad/SDH cleaner |
| **What to Watch Randomizer** | `script.whattowatch` | Program · Video | Custom `WindowXMLDialog` Poster Spotlight Card |
| **Quick Settings Backup &amp; Restore** | `script.quickbackup` | Program | SHA-256 checks, expanded Afterglow Snapshot &amp; batch reinstall |
| **Per-Show Audio &amp; Subtitle Memory** | `service.autosubaudio` | Service · Context | Multi-channel audio match, SDH &amp; Anime presets |
| **Smart Intro &amp; Credits Skipper** | `service.introskipper` | Service · Program | `.edl` / `.chapters.xml` skipper + Idle Binge Guard |
| **Smart Home &amp; Phone Remote Bridge** | `service.webhookbridge` | Service · Program | Home Assistant webhooks + PIN LAN Phone Remote |
| **Remote Keymap Studio &amp; Log Doctor** | `script.keymapdoctor` | Program | Afterglow Master Remote preset + secret-scrubbing logs |
| **Network &amp; Cache Tuner** | `script.netcachetuner` | Program | Jitter-aware tuning, `sources.xml` picker &amp; history |
| **Storage &amp; Thumbnail Cleaner** | `script.kodicleaner` | Program | Read-only `Textures13.db` orphaned artwork scanner |
| **Public Feeds &amp; Archive Browser** | `plugin.video.publicfeeds` | Video · Audio | Pinned Watchlist, OPML import/export &amp; 15m cache |
| **Fast In-Kodi Web &amp; Video Browser** | `plugin.video.fastbrowser` | Video | HLS quality selector, Queue All Clips &amp; Reader View |

<br>

<a id="screens"></a>
<img src="docs/h-screens.svg" alt="03 — Screens & Live Tools" width="100%">

<table>
<tr>
<td width="50%" valign="top"><img src="docs/screens/screen-hub.svg" alt="Kodi Toolbox Hub and Afterglow Installer"><br><b>Kodi Toolbox Hub &amp; Afterglow Installer</b><br><sub>Install <code>repository.afterglow</code>, deploy 5 bundles, or inspect system health.</sub></td>
<td width="50%" valign="top"><img src="docs/screens/screen-spotlight.svg" alt="What to Watch custom WindowXMLDialog Spotlight Card"><br><b>Custom Spotlight Card</b><br><sub>Built-in 1080i <code>WindowXMLDialog</code> with poster, rating badge, and 4 action pills.</sub></td>
</tr>
<tr>
<td valign="top"><img src="docs/screens/screen-tuner.svg" alt="Network & Cache Tuner benchmark HUD"><br><b>Network &amp; Cache Tuner HUD</b><br><sub>Real-time SMB/HTTP throughput, jitter %, and RAM-capped cache profile.</sub></td>
<td valign="top"><img src="docs/screens/screen-browser.svg" alt="Fast In-Kodi Web & Video Browser stream extractor"><br><b>In-Kodi Web &amp; HLS Browser</b><br><sub>Direct stream extraction, HLS quality picker, and clean Reader View.</sub></td>
</tr>
</table>

> **Live Browser Tools on [`thebenn.me/kodi-toolbox`](https://thebenn.me/kodi-toolbox/):** Highlight any of the **5 curated bundles**, click any add-on card to inspect **changelogs, archive size &amp; SHA-256**, test **5 Afterglow mood swatches**, generate **`advancedsettings.xml` / Kodi 21+ cache settings**, and build a **`toolbox-keymap.xml`** live.

<br>

<a id="afterglow"></a>
<img src="docs/h-afterglow.svg" alt="04 — Afterglow Skin & Repo Included" width="100%">

[**BMKoscak/afterglow**](https://github.com/BMKoscak/afterglow) (`skin.afterglow`) and **Kodi Toolbox** are designed as one cohesive *Late Show* setup. You now have **3 effortless ways** to install the official **`repository.afterglow`**:

1. **Same Kodi File Manager source:** Add `https://thebenn.me/kodi-toolbox/` once and select **`repository.afterglow-1.0.0.zip`** right next to **`repository.koditoolbox-3.0.0.zip`** inside *Add-ons → Install from zip file*.
2. **Inside Kodi Toolbox Repository:** Open *Add-ons → Install from repository → Kodi Toolbox Repository → Add-on repository → **Afterglow Repository***.
3. **1-Click Wizard in Kodi Toolbox Hub:** Launch **`script.koditoolbox`**, pick **Afterglow Setup**, install `repository.afterglow` (with direct-zip bootstrap fallback), install `skin.afterglow`, and optionally switch Kodi's active skin immediately!

<br>

<a id="install"></a>
<img src="docs/h-install.svg" alt="05 — Install in 60 Seconds" width="100%">

### Option A · Install via Kodi File Manager (Both Repos from One Source)

Works on **LibreELEC, CoreELEC, Raspberry Pi, Fire TV, Nvidia Shield, Android TV, Windows, macOS, and Linux**:

1. Open Kodi → **Settings → File Manager → Add source** → select **`<None>`**.
2. Enter the repository URL and select **OK**:
   ```text
   https://thebenn.me/kodi-toolbox/
   ```
3. Name the media source **`Kodi Toolbox`** and select **OK**.
4. Return to **Home → Add-ons → Install from zip file** (in **Afterglow**: **Home → Add-ons → Install from zip**).
5. Select **`Kodi Toolbox`** → choose **`repository.koditoolbox-3.0.0.zip`** (and optionally **`repository.afterglow-1.0.0.zip`** from the same list!).
6. Open **Install from repository → Kodi Toolbox Repository** and install **Kodi Toolbox Hub** or any of the 13 add-ons.

### Option B · Manual Zip Download

Download `repository.koditoolbox-3.0.0.zip` and/or `repository.afterglow-1.0.0.zip` from the [**Latest GitHub Release**](https://github.com/BMKoscak/kodi-toolbox/releases/latest) or the [**Live Showcase**](https://thebenn.me/kodi-toolbox/), copy to your device, and install via **Add-ons → Install from zip file**.

<br>

<a id="reference"></a>
<img src="docs/h-reference.svg" alt="06 — Add-on Deep Dive" width="100%">

<details>
<summary><b>Kodi Toolbox Hub &amp; Afterglow Setup</b> — 1-Click Installer, Bundles &amp; Health Report</summary>
<br>

- Provides a custom 1080i Late Show `WindowXMLDialog` (`toolbox_hub.xml`) with automatic fallback to `Dialog().select`.
- Bootstraps `repository.afterglow-1.0.0.zip` via `InstallAddon` or verified direct download (strict zip root + `addon.xml` validation + zip-slip blocking), then prompts to install `skin.afterglow` and switch `lookandfeel.skin`.
- Ships **5 curated bundle profiles**: *Afterglow Living Room*, *Anime &amp; Series Binge*, *4K NAS &amp; Maintenance*, *Streaming, Web &amp; Smart Home*, and *Complete Kodi Toolbox Suite*.

</details>

<details>
<summary><b>Library &amp; Artwork Doctor</b> — NAS Offline-Share Guard, Duplicates &amp; Poster Check</summary>
<br>

- Checks movie and TV episode file reachability via `xbmcvfs.exists`, grouping paths by `smb://host/share/`, `nfs://host/export/`, Windows drive folder, or POSIX mount root.
- If a share with ≥ 2 items hits the missing threshold (default `50%`), **blocks `VideoLibrary.Clean`** so sleeping or unmounted NAS drives never wipe your library.
- Groups duplicate movies (by `IMDB`/`TMDB` ID or normalized `title + year`) and episodes (`season > 0`), and audits missing `poster`, `fanart`, `plot`, and `year` for Afterglow's Poster Wall.

</details>

<details>
<summary><b>Subtitle Sync &amp; SRT Cleaner</b> — Shift, FPS Drift, CP1250→UTF-8 &amp; Ad Removal</summary>
<br>

- Auto-discovers sidecar `.srt`/`.vtt` files matching the currently playing video or opens a file browser on local or SMB/NFS shares.
- Supports constant millisecond shifts, linear FPS rescaling (`23.976 ↔ 24 ↔ 25 fps`) and two-point sync, WebVTT-to-SRT conversion, automatic BOM/UTF-8/`CP1250`/`ISO-8859-2` decoding (`čćžšđČĆŽŠĐ`), watermark/URL cue stripping, optional `[SDH]`/`(sfx)` cleanup, and 1-click `.bak` restore.

</details>

<details>
<summary><b>What to Watch Randomizer</b> — Spotlight Card, Spoiler-Free Episodes &amp; Double Feature</summary>
<br>

- Displays picks in a custom 1080i `WindowXMLDialog` (`Play Now`, `Spin Again`, `Exclude`, `Cancel`) with library poster art.
- **Next Unwatched TV Episode** selects the lowest unwatched `(season > 0, episode)` per show; **Continue Watching** spins in-progress `resume` items; **Tonight's Double Feature** pairs 2 movies within 260 minutes.

</details>

<details>
<summary><b>Quick Settings Backup &amp; Restore</b> — SHA-256 Verification &amp; Batch Reinstall</summary>
<br>

- Stages archives locally and copies via `xbmcvfs.copy` so backup folders can live on local disks or `smb://` / `nfs://` NAS shares.
- Expanded `v3.0.0` Afterglow Snapshot captures `skin.afterglow`, `screensaver.afterglow`, `resource.uisounds.afterglow`, `repository.afterglow`, Afterglow icon packs, `script.koditoolbox`, and `keymaps/`.
- Missing add-on comparison now offers a 1-click batch `InstallAddon(...)` prompt.

</details>

<details>
<summary><b>Per-Show Audio &amp; Subtitle Memory</b> — Multi-Channel Match, SDH &amp; Anime Presets</summary>
<br>

- Learns audio/subtitle changes automatically during playback after a 4-second grace window and stores per-show rules in `rules.json`.
- Prefers higher channel counts (e.g., 5.1/Atmos over stereo), respects `prefer_sdh`, and supports context menu editing + Anime presets.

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
<summary><b>Remote Keymap Studio &amp; Log Doctor</b> — Master Remote Preset &amp; Redacted Logs</summary>
<br>

- Writes `userdata/keymaps/toolbox-keymap.xml` (now including the **Afterglow + Toolbox Master Remote** preset) and applies immediately via `Action(reloadkeymaps)`.
- Analyzes `kodi.log` errors and tracebacks while redacting `smb://user:pass@`, `http://user:pass@`, `api_key=`, `token=`, and `password=`.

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
├── addons/                          # 15 packages: 2 repositories + 13 pure-Python addons
│   ├── repository.koditoolbox/      # Auto-synced main repository addon (v3.0.0)
│   ├── repository.afterglow/        # Bundled official Afterglow Repository (v1.0.0, GPL-3.0)
│   ├── script.koditoolbox/          # Toolbox Hub, Afterglow Setup Wizard & 5 Bundles
│   ├── script.librarydoctor/        # NAS-Safe Library & Artwork Doctor
│   ├── script.subtitlesync/         # Subtitle Sync, FPS Rescaler, CP1250→UTF-8 & SRT Cleaner
│   ├── script.whattowatch/          # Randomizer + 1080i WindowXMLDialog Spotlight Card
│   ├── script.quickbackup/          # SHA-256 Backup & Restore + Expanded Afterglow Snapshots
│   ├── service.autosubaudio/        # Per-Show Audio & Subtitle Memory
│   ├── service.introskipper/        # Smart Intro & Credits Skipper + Binge Guard
│   ├── service.webhookbridge/       # Smart Home Webhooks + LAN Phone Remote
│   ├── script.keymapdoctor/         # Remote Keymap Studio + Redacted Log Doctor
│   ├── script.netcachetuner/        # Network & Cache Tuner (Kodi 19-22)
│   ├── script.kodicleaner/          # Storage & Thumbnail Cleaner (read-only Textures13.db)
│   ├── plugin.video.publicfeeds/    # Public Feeds, Watchlist, OPML & Archive Browser
│   └── plugin.video.fastbrowser/    # Fast In-Kodi Web, HLS & Video Browser
├── docs/                            # Animated SVGs, 14 cards, 4 TV screens & social-preview.png
├── tools/
│   ├── generate_icons.py            # Pure-Python 256x256 icon.png & 1280x720 fanart.png
│   ├── generate_docs_assets.py      # Pure-Python SVGs, 4 TV screens & OpenGraph image
│   ├── lint_addons.py               # AST, XML, PNG, settings.xml, strings.po & companion repo linter
│   └── build_repo.py                # Zips, .sha256 sidecars, catalog.json & Late Show dist/
└── tests/                           # Mock Kodi runtime, unit tests & 15-package E2E suite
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
<summary><b>How do I install the Afterglow Repository alongside Kodi Toolbox?</b></summary>
<br>

Three ways: (1) pick `repository.afterglow-1.0.0.zip` right next to `repository.koditoolbox-3.0.0.zip` from `https://thebenn.me/kodi-toolbox/` in Kodi File Manager, (2) install it inside *Install from repository → Kodi Toolbox Repository → Add-on repository → Afterglow Repository*, or (3) run **Afterglow Setup** inside **Kodi Toolbox Hub** (`script.koditoolbox`).

</details>

<details>
<summary><b>Which Kodi versions and devices are supported?</b></summary>
<br>

Kodi 19 (Matrix), Kodi 20 (Nexus), Kodi 21 (Omega), and Kodi 22 (Piers) on **LibreELEC**, **CoreELEC**, **OSMC**, **Raspberry Pi**, **Amazon Fire TV**, **Google TV / Android TV**, **Nvidia Shield**, **Windows**, **macOS**, and **Linux**. Note: `skin.afterglow` itself requires Kodi 20 Nexus or newer.

</details>

<details>
<summary><b>How does Library &amp; Artwork Doctor protect my NAS library?</b></summary>
<br>

It groups every library file by its share/mount root (`smb://host/share/`, `nfs://host/export/`, drive folder, or `/mnt/<name>/`). If ≥ 50% of files on a share appear missing (configurable), it flags the share as offline and **blocks `VideoLibrary.Clean`**.

</details>

<details>
<summary><b>Can Subtitle Sync fix Central European mojibake (č, ć, ž, š, đ)?</b></summary>
<br>

Yes. It auto-detects UTF-8/UTF-16 BOMs and falls back to `cp1250` (configurable to `cp1252` or `iso-8859-2`), saving clean UTF-8 while keeping a `.bak` copy of your original file.

</details>

<details>
<summary><b>Is the Smart Home Webhook &amp; Phone Remote Bridge safe on my home Wi-Fi?</b></summary>
<br>

The LAN Phone Remote is disabled by default; when enabled, it stays on your local network and supports a PIN/token verified via constant-time comparison (`hmac.compare_digest`).

</details>

<details>
<summary><b>Will Kodi automatically update these add-ons when new versions are released?</b></summary>
<br>

Yes. Every commit to `main` runs `lint_addons.py`, runs the test suite, and rebuilds `zips/addons.xml`, `zips/addons.xml.md5`, `.sha256` sidecars, and `catalog.json` on GitHub Pages. `repository.afterglow` points directly to upstream `BMKoscak/afterglow` so the Afterglow skin updates itself automatically too.

</details>

<br>

<a id="license"></a>
<img src="docs/h-license.svg" alt="09 — License & Credits" width="100%">

Kodi Toolbox is released under the **[MIT License](LICENSE)** — see [CHANGELOG.md](CHANGELOG.md) and [CONTRIBUTING.md](CONTRIBUTING.md). The bundled official `repository.afterglow` package retains its upstream **GPL-3.0-or-later** license from [**BMKoscak/afterglow**](https://github.com/BMKoscak/afterglow).

Artwork, SVG suite, and Late Show styling inspired by [**Afterglow**](https://github.com/BMKoscak/afterglow) by [BMKoscak](https://github.com/BMKoscak). Public-domain media collections powered by the [Internet Archive](https://archive.org/).

<br>

<div align="center">
<sub>Made by <a href="https://github.com/BMKoscak">BMKoscak</a> &nbsp;·&nbsp; <b>kodi toolbox<span>.</span></b></sub>
</div>
