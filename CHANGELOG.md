# Changelog

All notable changes to **Kodi Toolbox Repository** (`repository.koditoolbox`) are documented here.

## [3.0.0] — 2026-12-19

### Added
- **Official Afterglow Repository Companion (`repository.afterglow` `v1.0.0`)**: Bundled verbatim from `BMKoscak/afterglow` (`GPL-3.0-or-later`, Nexus `20.x` & Omega `21+` multi-`<dir>`) and installable **3 ways**:
  1. Direct from the **same Kodi File Manager source** (`https://thebenn.me/kodi-toolbox/` → `repository.afterglow-1.0.0.zip`).
  2. Inside **Kodi Toolbox Repository → Add-on repository → Afterglow Repository**.
  3. **1-Click Setup Wizard** inside the new `Kodi Toolbox Hub` add-on (installs `repository.afterglow`, `skin.afterglow`, and optionally switches active skin).
- **Kodi Toolbox Hub & Afterglow Setup (`script.koditoolbox`)**: Unified Late Show control center with a custom 1080i `WindowXMLDialog`, 1-click Afterglow Repository & Skin installer (with verified direct-zip bootstrap), 5 curated bundle profiles, 13-add-on launcher, and live system health diagnostics.
- **Library & Artwork Doctor (`script.librarydoctor`)**: Audits movies & TV shows for missing files, guards `VideoLibrary.Clean` when SMB/NFS/mount shares appear offline (preventing accidental library wipes), detects duplicate movies (`IMDB`/`TMDB`/title+year) & TV episodes, and checks Afterglow Poster Wall artwork gaps.
- **Subtitle Sync & SRT Cleaner (`script.subtitlesync`)**: Shifts sidecar `.srt`/`.vtt` timing (`±ms`), rescales progressive PAL/NTSC FPS drift (`23.976 ↔ 24 ↔ 25 fps`) + two-point sync, repairs Central European `CP1250`/`ISO-8859-2` mojibake (`č/ć/ž/š/đ`) to UTF-8, strips watermark ads & optional SDH cues, and saves automatic `.bak` backups.
- **`.sha256` Checksum Sidecars & `dist/catalog.json` API**: Every packaged zip now emits a SHA-256 sidecar, and the build generates a machine-readable `catalog.json` manifest listing all 15 packages, bundles, and repository zips.
- **Interactive Showcase Upgrades (`https://thebenn.me/kodi-toolbox/`)**: Dual repo zip buttons, Afterglow Duo install guide, 5-profile Bundle Recommender, and click-to-inspect Add-on Detail Modal showing changelogs, sizes, and SHA-256 hashes.

### Changed
- **Quick Settings Backup (`script.quickbackup`)**: Expanded Afterglow Snapshot to also cover `repository.afterglow`, Afterglow icon packs, and `script.koditoolbox`, plus added a 1-click batch install prompt for missing add-ons.
- **Remote Keymap Studio (`script.keymapdoctor`)**: Added `Afterglow + Toolbox Master Remote` preset mapping Hub, What to Watch, Subtitle Sync, and `+85s` Intro Skip.
- **Static Linter (`tools/lint_addons.py`)**: Extended to validate companion `repository.*` packages (`repository.afterglow` at `1.0.0`, `512×512` icon, multi-`<dir>` repository XML) while enforcing strict `3.0.0` rules across all 13 Toolbox add-ons.
- Bumped all 13 Toolbox add-ons and `repository.koditoolbox` to `3.0.0` (15 total packages).

## [2.0.0] — 2026-12-18

### Added
- **Smart Intro & Credits Skipper (`service.introskipper`)**: Parses sidecar `.edl` files, Matroska `.chapters.xml` (`ChapterAtom`), and per-show learned intro rules (`+85s` anime preset), with silent auto-skip or prompt mode plus an **Idle Binge Guard** ("Still watching?" check after N consecutive episodes).
- **Smart Home & Phone Remote Bridge (`service.webhookbridge`)**: Dispatches playback webhooks (`play`, `pause`, `resume`, `stop`) to Home Assistant, Node-RED, Ntfy, or Discord, plus an optional PIN-protected LAN Phone Remote web interface (`POST /play`, `/notify`, `/random`).
- **Remote Keymap Studio & Log Doctor (`script.keymapdoctor`)**: One-click TV remote presets (`Back` = Stop, Red/Green/Yellow/Blue remote shortcuts) with live `Action(reloadkeymaps)`, plus a `kodi.log` error/traceback analyzer that scrubs SMB/HTTP credentials and API keys.
- **Custom Late Show `WindowXMLDialog` Spotlight Card** (`whattowatch_card.xml`) in `script.whattowatch` displaying real library posters, metadata, plot, and 4 action pills (`Play Now`, `Spin Again`, `Exclude`, `Cancel`).
- **Static Add-on Linter (`tools/lint_addons.py`)**: Audits `addon.xml`, `settings.xml`, `strings.po`, PNG dimensions (`256×256` & `1280×720`), pure-stdlib AST imports, and Kodi 19+ API safety.
- **Standard `en_gb/strings.po`** localization files across all 10 add-ons.
- **4-Screen HD TV Gallery (`docs/screens/*.svg`) & Interactive Late Show Web Hub (`https://thebenn.me/kodi-toolbox/`)** featuring a Live Cache Calculator, Remote Keymap XML Builder, Filterable 10-Add-on Grid, 5 Afterglow Mood Swatches, and `llms.txt`.

### Changed
- Bumped all 10 add-ons and `repository.koditoolbox` to `2.0.0`.

## [1.1.0] — 2026-12-18

### Added
- **Storage & Thumbnail Cleaner (`script.kodicleaner`)** with read-only SQLite `Textures13.db` orphaned artwork scanning.
- Per-file SHA-256 verification and 1-click Afterglow snapshots in `script.quickbackup`.
- Continue Watching Roulette and Tonight's Double Feature in `script.whattowatch`.
- Multi-channel tie-breaker, SDH preference toggle, and JSON rule import/export in `service.autosubaudio`.
- Windowed jitter analysis and `sources.xml` picker in `script.netcachetuner`.
- Retry + 15-minute feed cache, Pinned Watchlist, and OPML import/export in `plugin.video.publicfeeds`.
- HLS master variant quality selector and Queue All Streams in `plugin.video.fastbrowser`.

## [1.0.0] — 2026-12-18

### Added
- Initial release of `repository.koditoolbox` with 6 pure-Python Kodi 19–21+ add-ons, Late Show artwork generator, and GitHub Pages build pipeline.
