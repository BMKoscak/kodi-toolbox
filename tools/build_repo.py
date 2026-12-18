#!/usr/bin/env python3
"""Build script for the Kodi repository (GitHub Pages / local dist output).

Reads repo_config.json, syncs the repository addon.xml, validates every addon,
builds POSIX-path zips rooted at <addon_id>/, generates dist/zips/addons.xml
and dist/zips/addons.xml.md5, copies icon.png/fanart.png/addon.xml alongside
each zip, and emits a Kodi-File-Manager-compatible dist/index.html + .nojekyll.
"""

import argparse
import hashlib
import html
import json
import os
import shutil
import xml.etree.ElementTree as ET
import zipfile

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(ROOT_DIR, "repo_config.json")
ADDONS_DIR = os.path.join(ROOT_DIR, "addons")
DIST_DIR = os.path.join(ROOT_DIR, "dist")

EXCLUDED_DIRS = {"__pycache__", ".git", ".pytest_cache"}
EXCLUDED_EXTS = {".pyc", ".pyo"}
EXCLUDED_FILES = {".DS_Store", "Thumbs.db"}


def load_config(config_path: str = CONFIG_PATH) -> dict:
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def resolve_base_url(config: dict, base_url: str = None, github_repo: str = None) -> str:
    if base_url:
        return base_url.rstrip("/")
    if github_repo and "/" in github_repo:
        owner, repo = github_repo.split("/", 1)
        if owner and repo:
            # Handle user/org root pages repos (<owner>.github.io) cleanly
            if repo.lower() == f"{owner.lower()}.github.io":
                return f"https://{owner}.github.io"
            return f"https://{owner}.github.io/{repo}"
    return config.get("base_url", "").rstrip("/")


def sync_repo_addon_xml(config: dict, base_url: str, addons_dir: str = ADDONS_DIR) -> str:
    """Create/update addons/<repo_id>/addon.xml from repo_config.json & base_url."""
    repo_id = config["repo_id"]
    repo_name = config["repo_name"]
    repo_version = config["repo_version"]
    author = config["author"]
    summary = config.get("summary", repo_name)
    description = config.get("description", summary)

    repo_dir = os.path.join(addons_dir, repo_id)
    # Rename old repository.* directory if repo_id changed in config
    if not os.path.exists(repo_dir) and os.path.isdir(addons_dir):
        for name in os.listdir(addons_dir):
            if name.startswith("repository.") and os.path.isdir(os.path.join(addons_dir, name)):
                shutil.move(os.path.join(addons_dir, name), repo_dir)
                break
    os.makedirs(repo_dir, exist_ok=True)

    xml_text = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        f'<addon id="{html.escape(repo_id)}" name="{html.escape(repo_name)}" '
        f'version="{html.escape(repo_version)}" provider-name="{html.escape(author)}">\n'
        f'  <extension point="xbmc.addon.repository" name="{html.escape(repo_name)}">\n'
        '    <dir minversion="19.0.0">\n'
        f'      <info compressed="false">{html.escape(base_url)}/zips/addons.xml</info>\n'
        f'      <checksum>{html.escape(base_url)}/zips/addons.xml.md5</checksum>\n'
        f'      <datadir zip="true">{html.escape(base_url)}/zips/</datadir>\n'
        '      <hashes>false</hashes>\n'
        '    </dir>\n'
        '  </extension>\n'
        '  <extension point="xbmc.addon.metadata">\n'
        f'    <summary lang="en_GB">{html.escape(summary)}</summary>\n'
        f'    <description lang="en_GB">{html.escape(description)}</description>\n'
        '    <platform>all</platform>\n'
        '    <assets>\n'
        '      <icon>icon.png</icon>\n'
        '      <fanart>fanart.png</fanart>\n'
        '    </assets>\n'
        '  </extension>\n'
        '</addon>\n'
    )
    xml_path = os.path.join(repo_dir, "addon.xml")
    with open(xml_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(xml_text)
    return xml_path


def parse_addon_metadata(addon_dir: str) -> dict:
    addon_xml_path = os.path.join(addon_dir, "addon.xml")
    if not os.path.isfile(addon_xml_path):
        raise FileNotFoundError(f"Missing addon.xml in {addon_dir}")
    with open(addon_xml_path, "r", encoding="utf-8") as f:
        raw_xml = f.read()
    root = ET.fromstring(raw_xml)
    if root.tag != "addon":
        raise ValueError(f"Invalid root tag in {addon_xml_path}: {root.tag}")
    addon_id = root.attrib["id"]
    version = root.attrib["version"]
    name = root.attrib.get("name", addon_id)
    provider = root.attrib.get("provider-name", "")
    summary = ""
    provides = ""
    for ext in root.findall("extension"):
        if ext.attrib.get("point") == "xbmc.addon.metadata":
            s_el = ext.find("summary")
            if s_el is not None and s_el.text:
                summary = s_el.text.strip()
        p_el = ext.find("provides")
        if p_el is not None and p_el.text:
            provides = p_el.text.strip()
    return {
        "id": addon_id,
        "version": version,
        "name": name,
        "provider": provider,
        "summary": summary,
        "provides": provides or ("repository" if addon_id.startswith("repository.") else "utility"),
        "dir": addon_dir,
        "xml_path": addon_xml_path,
        "element": root,
    }


def package_addon_zip(addon_dir: str, addon_id: str, version: str, out_dir: str) -> str:
    os.makedirs(out_dir, exist_ok=True)
    zip_name = f"{addon_id}-{version}.zip"
    zip_path = os.path.join(out_dir, zip_name)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(addon_dir):
            dirs[:] = sorted(d for d in dirs if d not in EXCLUDED_DIRS)
            for fname in sorted(files):
                if fname in EXCLUDED_FILES:
                    continue
                if os.path.splitext(fname)[1].lower() in EXCLUDED_EXTS:
                    continue
                full_path = os.path.join(root, fname)
                rel_path = os.path.relpath(full_path, addon_dir).replace(os.sep, "/")
                arcname = f"{addon_id}/{rel_path}"
                zf.write(full_path, arcname)
    return zip_path


def render_index_html(config: dict, base_url: str, addons_meta: list) -> str:
    repo_id = config["repo_id"]
    repo_version = config["repo_version"]
    repo_name = config["repo_name"]
    repo_zip = f"{repo_id}-{repo_version}.zip"

    rows = []
    for meta in addons_meta:
        rows.append(
            "        <tr>\n"
            f"          <td><code>{html.escape(meta['id'])}</code></td>\n"
            f"          <td><strong>{html.escape(meta['name'])}</strong></td>\n"
            f"          <td><span class=\"badge\">{html.escape(meta['provides'])}</span></td>\n"
            f"          <td><code>v{html.escape(meta['version'])}</code></td>\n"
            f"          <td>{html.escape(meta['summary'])}</td>\n"
            "        </tr>"
        )
    rows_html = "\n".join(rows)

    # IMPORTANT: Keep plain <a href="repository...zip">repository...zip</a> at the top
    # with no nested HTML tags inside <a> so Kodi's CHTTPDirectory File Manager
    # lists and installs the repository zip directly.
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(repo_name)}</title>
  <style>
    :root {{
      --bg: #0A0A0A;
      --panel: #141413;
      --panel2: #1A1918;
      --text: #F2F0EC;
      --muted: #A6A29B;
      --accent: #FF6A3D;
      --line: rgba(255,255,255,0.12);
    }}
    body {{
      margin: 0;
      padding: 40px 20px;
      background: var(--bg);
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      line-height: 1.55;
    }}
    .wrap {{
      max-width: 960px;
      margin: 0 auto;
    }}
    .bar {{
      width: 96px;
      height: 4px;
      background: var(--accent);
      margin-bottom: 16px;
      border-radius: 2px;
    }}
    h1 {{
      margin: 0 0 8px;
      font-size: 2rem;
    }}
    p.sub {{
      color: var(--muted);
      margin: 0 0 28px;
    }}
    .card {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 16px;
      padding: 22px 24px;
      margin-bottom: 24px;
    }}
    a.repo-zip {{
      display: inline-block;
      background: var(--accent);
      color: #0A0A0A;
      font-weight: 700;
      text-decoration: none;
      padding: 10px 18px;
      border-radius: 999px;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    }}
    code {{
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      background: var(--panel2);
      padding: 2px 6px;
      border-radius: 6px;
      color: var(--text);
    }}
    .badge {{
      display: inline-block;
      border: 1px solid var(--line);
      background: var(--panel2);
      color: var(--accent);
      padding: 2px 8px;
      border-radius: 999px;
      font-size: 0.78rem;
      font-weight: 600;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
    }}
    th, td {{
      text-align: left;
      padding: 12px 10px;
      border-bottom: 1px solid var(--line);
      vertical-align: top;
    }}
    th {{
      color: var(--muted);
      font-size: 0.85rem;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="bar"></div>
    <h1>{html.escape(repo_name)}</h1>
    <p class="sub">{html.escape(config.get("summary", ""))} · Kodi 19–21+ · Afterglow Ready</p>

    <div class="card">
      <h2>Repository Zip (Kodi File Manager Source)</h2>
      <p>Download or add <code>{html.escape(base_url)}/</code> in <strong>Kodi → Settings → File Manager → Add source</strong>:</p>
      <p><a class="repo-zip" href="{html.escape(repo_zip)}">{html.escape(repo_zip)}</a></p>
      <ol>
        <li>In Kodi, go to <strong>Settings → File Manager → Add source</strong> and enter <code>{html.escape(base_url)}/</code>.</li>
        <li>Open <strong>Add-ons → Install from zip file</strong>, pick the source, and select <code>{html.escape(repo_zip)}</code>.</li>
        <li>Open <strong>Install from repository → {html.escape(repo_name)}</strong> and install any addon below.</li>
      </ol>
    </div>

    <div class="card">
      <h2>Included Add-ons</h2>
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Type</th>
            <th>Version</th>
            <th>Summary</th>
          </tr>
        </thead>
        <tbody>
{rows_html}
        </tbody>
      </table>
    </div>
  </div>
</body>
</html>
"""


def build_repository(
    config_path: str = CONFIG_PATH,
    addons_dir: str = ADDONS_DIR,
    dist_dir: str = DIST_DIR,
    base_url: str = None,
    github_repo: str = None,
) -> dict:
    config = load_config(config_path)
    resolved_url = resolve_base_url(config, base_url=base_url, github_repo=github_repo)
    sync_repo_addon_xml(config, resolved_url, addons_dir=addons_dir)

    if os.path.exists(dist_dir):
        shutil.rmtree(dist_dir)
    zips_root = os.path.join(dist_dir, "zips")
    os.makedirs(zips_root, exist_ok=True)

    # Touch .nojekyll for GitHub Pages
    with open(os.path.join(dist_dir, ".nojekyll"), "w", encoding="utf-8") as f:
        f.write("")

    addons_meta = []
    for entry in sorted(os.listdir(addons_dir)):
        addon_dir = os.path.join(addons_dir, entry)
        if not os.path.isdir(addon_dir):
            continue
        addon_xml = os.path.join(addon_dir, "addon.xml")
        if not os.path.isfile(addon_xml):
            continue
        meta = parse_addon_metadata(addon_dir)
        addons_meta.append(meta)

        target_dir = os.path.join(zips_root, meta["id"])
        zip_path = package_addon_zip(addon_dir, meta["id"], meta["version"], target_dir)

        # Copy addon.xml, icon.png, fanart.png next to the zip for Kodi Addon Browser
        shutil.copy2(meta["xml_path"], os.path.join(target_dir, "addon.xml"))
        for asset in ("icon.png", "fanart.png"):
            asset_src = os.path.join(addon_dir, asset)
            if os.path.isfile(asset_src):
                shutil.copy2(asset_src, os.path.join(target_dir, asset))

        # Also copy repository zip to dist root for Kodi File Manager
        if meta["id"] == config["repo_id"]:
            shutil.copy2(zip_path, os.path.join(dist_dir, os.path.basename(zip_path)))

    # Build dist/zips/addons.xml
    addons_root = ET.Element("addons")
    for meta in addons_meta:
        addons_root.append(meta["element"])
    addons_xml_bytes = (
        b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        + ET.tostring(addons_root, encoding="utf-8")
        + b"\n"
    )
    addons_xml_path = os.path.join(zips_root, "addons.xml")
    with open(addons_xml_path, "wb") as f:
        f.write(addons_xml_bytes)

    # Exact 32-char lowercase MD5 hex digest
    md5_hex = hashlib.md5(addons_xml_bytes).hexdigest()
    md5_path = os.path.join(zips_root, "addons.xml.md5")
    with open(md5_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(md5_hex)

    # Render dist/index.html
    index_html = render_index_html(config, resolved_url, addons_meta)
    with open(os.path.join(dist_dir, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(index_html)

    return {
        "base_url": resolved_url,
        "addon_count": len(addons_meta),
        "addons": [m["id"] for m in addons_meta],
        "addons_xml": addons_xml_path,
        "addons_xml_md5": md5_hex,
        "dist_dir": dist_dir,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Kodi repository artifacts in dist/.")
    parser.add_argument("--base-url", help="Override repository base URL.")
    parser.add_argument("--github-repo", help="GitHub owner/repo slug to compute Pages URL.")
    args = parser.parse_args()

    result = build_repository(base_url=args.base_url, github_repo=args.github_repo)
    print(
        f"Built repository ({result['addon_count']} addons) -> {result['dist_dir']} "
        f"[base_url={result['base_url']}, md5={result['addons_xml_md5']}]"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
