# Kodi Toolbox Repository (`repository.koditoolbox`)

A lightweight, pure-Python **Kodi 19–21+ (Matrix, Nexus, Omega, Piers)** addon repository designed for **LibreELEC / CoreELEC / Raspberry Pi**, **Android TV / Fire TV / Nvidia Shield**, and **Windows / Linux / macOS**, with artwork and UI behavior tailored for the [**Afterglow**](https://github.com/BMKoscak/afterglow) skin.

---

## Included Add-ons

| Add-on ID | Name | Category | What it does |
|---|---|---|---|
| `script.whattowatch` | **What to Watch Randomizer** | Program / Video | Spin a random unwatched movie, spoiler-safe next unwatched episode, custom mood filter (genre/runtime/rating/decade), sitcom mini-marathon queue, Kodi Favourite, or Live TV channel. |
| `script.quickbackup` | **Quick Settings Backup & Restore** | Program | Back up keymaps, sources, `advancedsettings.xml`, `guisettings.xml`, **Afterglow skin & screensaver settings**, and addon data to local storage or SMB/NFS shares without `Thumbnails/`. Includes zip-slip-safe restore. |
| `service.autosubaudio` | **Per-Show Audio & Subtitle Memory** | Service / Program / Context Menu | Automatically remembers and reapplies your preferred audio language & subtitle mode (`Full`, `Forced/Signs Only`, or `Off`) per TV show across Library, NAS folders, and video addons. |
| `script.netcachetuner` | **Network & Cache Tuner** | Program | Benchmarks HTTP/CDN and local NAS/SMB/NFS throughput, inspects device RAM, and applies safe video buffer settings via Kodi 21+ Settings API or `advancedsettings.xml` (Kodi 19/20). |
| `plugin.video.publicfeeds` | **Public Feeds & Archive Browser** | Video / Audio | Browse Internet Archive Classic Movies, Sci-Fi & Cartoons, NASA & Tech feeds, News & Documentaries, Live Music Concerts & Old-Time Radio, plus manage custom RSS / Atom / M3U feeds. |
| `plugin.video.fastbrowser` | **Fast In-Kodi Web & Video Browser** | Video | Search via Google Custom Search API, DuckDuckGo Lite, or SearXNG 100% inside Kodi; extract HTML5/MP4/HLS/DASH streams, hand off YouTube/Vimeo/Twitch/Archive links, read clean article text, and save bookmarks. |

---

## Publish to GitHub Pages (Free Kodi Source URL)

1. Edit [`repo_config.json`](repo_config.json) if you want to customize `repo_name`, `repo_id`, `author`, or your GitHub repository details.
2. Push changes to `main`.
3. In GitHub, go to **Settings → Pages → Build and deployment → Source** and choose **GitHub Actions**.
4. The workflow in [`.github/workflows/deploy-repo.yml`](.github/workflows/deploy-repo.yml) automatically:
   - Runs the unit & end-to-end test suite
   - Sets the repository URL from your `owner/repo` slug
   - Builds `dist/` with `repository.koditoolbox-1.0.0.zip`, `zips/addons.xml`, `zips/addons.xml.md5`, icons, fanart, and `index.html`
   - Publishes `dist/` to `https://bmkoscak.github.io/kodi-toolbox/`

---

## Install in Kodi (and Afterglow)

1. Open Kodi → **Settings → File Manager → Add source**.
2. Enter the repository URL:
   `https://bmkoscak.github.io/kodi-toolbox/`
3. Name it `Kodi Toolbox` and click **OK**.
4. Open **Add-ons → Install from zip file** (or in **Afterglow**, go to **Home → Add-ons → Install from zip**), select `Kodi Toolbox`, and choose `repository.koditoolbox-1.0.0.zip`.
5. Choose **Install from repository → Kodi Toolbox Repository** and install any add-on you want.

---

## Local Build & Testing

Run these commands from the repository root:

```powershell
python tools/generate_icons.py
python tools/build_repo.py
python -m unittest discover -s tests -v
```
