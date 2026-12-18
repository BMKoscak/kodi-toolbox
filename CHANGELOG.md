# Changelog

All notable changes to **Kodi Toolbox Repository** (`repository.koditoolbox`) are documented here.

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
