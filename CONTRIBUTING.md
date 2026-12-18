# Contributing to Kodi Toolbox

Contributions, bug reports, and new pure-Python add-on ideas are welcome!

## Ground Rules

1. **Pure Python 3 Stdlib Only**: Do not introduce external `pip` dependencies or third-party `script.module.*` requirements. Every add-on must run cleanly out-of-the-box on LibreELEC, Android TV, Windows, macOS, and Linux.
2. **Kodi 19–22 Compatibility**:
   - Use `xbmcvfs.translatePath` via a safe `getattr` helper (never bare `xbmc.translatePath`).
   - Use 2-argument `Dialog().ok(heading, message)` and `yesno(heading, message)` signatures.
   - Support both `ListItem.getVideoInfoTag()` (Kodi 20+) and `ListItem.setInfo('video', ...)` (Kodi 19).
3. **Every Add-on Ships Complete Metadata & Assets**:
   - `addon.xml` matching `repo_config.json` `repo_version`
   - `256×256` `icon.png` and `1280×720` `fanart.png`
   - `resources/settings.xml` and `resources/language/resource.language.en_gb/strings.po`

## Local Check Pipeline

Before opening a pull request, run:

```powershell
python tools/generate_icons.py --if-missing
python tools/generate_docs_assets.py --if-missing
python tools/build_repo.py
python tools/lint_addons.py
python -m unittest discover -s tests -v
```
