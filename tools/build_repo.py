#!/usr/bin/env python3
"""Build script for the Kodi repository (GitHub Pages / local dist output).

Reads repo_config.json, syncs the repository addon.xml, validates every addon,
builds POSIX-path zips rooted at <addon_id>/, generates dist/zips/addons.xml
and dist/zips/addons.xml.md5, copies icon.png/fanart.png/addon.xml alongside
each zip, and emits a Kodi-File-Manager-compatible dist/index.html + .nojekyll.
"""

import argparse
import datetime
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
DOCS_DIR = os.path.join(ROOT_DIR, "docs")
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
    source_url = config.get("source_url", "https://github.com/BMKoscak/kodi-toolbox").rstrip("/")
    canonical_base = base_url.rstrip("/")

    utility_addons = [m for m in addons_meta if m["id"] != repo_id]

    json_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "SoftwareApplication",
                "name": repo_name,
                "alternateName": [repo_id, "Kodi Toolbox"],
                "description": config.get("description", config.get("summary", "")),
                "applicationCategory": "MultimediaApplication",
                "applicationSubCategory": "Kodi Add-on Repository",
                "operatingSystem": "Kodi 19, Kodi 20, Kodi 21, Kodi 22, LibreELEC, CoreELEC, Android TV, Windows, macOS, Linux",
                "softwareVersion": repo_version,
                "license": "https://opensource.org/licenses/MIT",
                "url": canonical_base + "/",
                "installUrl": f"{canonical_base}/{repo_zip}",
                "codeRepository": source_url,
                "image": f"{canonical_base}/social-preview.png",
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                "author": {"@type": "Person", "name": config.get("author", "BMKoscak"), "url": "https://github.com/BMKoscak"},
            },
            {
                "@type": "ItemList",
                "name": "Included Kodi Add-ons",
                "numberOfItems": len(utility_addons),
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": idx + 1,
                        "name": m["name"],
                        "description": m["summary"],
                        "url": f"{canonical_base}/#addons",
                    }
                    for idx, m in enumerate(utility_addons)
                ],
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": "Which Kodi versions does Kodi Toolbox support?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": "Kodi 19 Matrix, Kodi 20 Nexus, Kodi 21 Omega, and Kodi 22 Piers across LibreELEC, CoreELEC, Android TV, Fire TV, Nvidia Shield, Windows, macOS, and Linux using pure Python 3 stdlib.",
                        },
                    },
                    {
                        "@type": "Question",
                        "name": "How do I install Kodi Toolbox on LibreELEC or Fire TV without a USB stick?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": f"Add {canonical_base}/ in Kodi Settings -> File Manager -> Add source, then go to Add-ons -> Install from zip file and select {repo_zip}.",
                        },
                    },
                ],
            },
        ],
    }

    cards_html = []
    for meta in utility_addons:
        cards_html.append(
            "        <article class=\"addon-card\">\n"
            f"          <div class=\"addon-top\"><span class=\"badge\">{html.escape(meta['provides'].upper())}</span><code>v{html.escape(meta['version'])}</code></div>\n"
            f"          <h3>{html.escape(meta['name'])}</h3>\n"
            f"          <p class=\"mono-id\">{html.escape(meta['id'])}</p>\n"
            f"          <p class=\"addon-desc\">{html.escape(meta['summary'])}</p>\n"
            "        </article>"
        )
    cards_block = "\n".join(cards_html)

    # IMPORTANT: Keep plain <a class="repo-zip" href="repository...zip">repository...zip</a>
    # with no nested HTML tags inside <a>, and avoid any other relative file links
    # so Kodi's CHTTPDirectory File Manager lists and installs the repository zip cleanly.
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(repo_name)} — 7 Fast, Zero-Bloat Add-ons for Kodi 19–22, LibreELEC &amp; Afterglow</title>
  <meta name="description" content="{html.escape(config.get('description', ''))}">
  <meta name="keywords" content="Kodi repository, Kodi addons, Kodi 21 Omega addons, Kodi 20 Nexus addons, LibreELEC addons, Afterglow Kodi skin, Kodi backup addon, Kodi cache tuner, Kodi thumbnail cleaner, Kodi randomizer, Kodi web browser, Kodi public feeds">
  <meta name="author" content="{html.escape(config.get('author', 'BMKoscak'))}">
  <meta name="theme-color" content="#0A0A0A">
  <link rel="canonical" href="{html.escape(canonical_base)}/">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{html.escape(repo_name)}">
  <meta property="og:url" content="{html.escape(canonical_base)}/">
  <meta property="og:title" content="{html.escape(repo_name)} — Kodi 19–22 &amp; Afterglow Companion Suite">
  <meta property="og:description" content="{html.escape(config.get('summary', ''))}">
  <meta property="og:image" content="{html.escape(canonical_base)}/social-preview.png">
  <meta property="og:image:width" content="1280">
  <meta property="og:image:height" content="640">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(repo_name)}">
  <meta name="twitter:description" content="{html.escape(config.get('summary', ''))}">
  <meta name="twitter:image" content="{html.escape(canonical_base)}/social-preview.png">
  <script type="application/ld+json">{json.dumps(json_ld)}</script>
  <style>
    :root {{
      --bg: #0A0A0A;
      --panel: #141413;
      --panel2: #1A1918;
      --text: #F2F0EC;
      --muted: #A6A29B;
      --dim: #7F7B74;
      --accent: #FF6A3D;
      --line: rgba(255,255,255,0.10);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 0 20px 64px;
      background: radial-gradient(circle at 82% 8%, color-mix(in srgb, var(--accent) 16%, transparent), transparent 46%), var(--bg);
      color: var(--text);
      font-family: 'Inter Tight', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      line-height: 1.6;
    }}
    .wrap {{ max-width: 1040px; margin: 0 auto; }}
    header.nav {{
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
      gap: 14px; padding: 22px 0; border-bottom: 1px solid var(--line); margin-bottom: 38px;
    }}
    .brand {{ font-weight: 800; font-size: 1.25rem; letter-spacing: -0.02em; }}
    .brand span {{ color: var(--accent); }}
    .nav-links {{ display: flex; flex-wrap: wrap; gap: 18px; align-items: center; }}
    .nav-links a {{ color: var(--muted); text-decoration: none; font-size: 0.92rem; font-weight: 500; }}
    .nav-links a:hover {{ color: var(--text); }}
    .moods {{ display: flex; gap: 8px; align-items: center; }}
    .mood-btn {{
      width: 18px; height: 18px; border-radius: 50%; border: 2px solid rgba(255,255,255,0.25);
      cursor: pointer; padding: 0; transition: transform .15s;
    }}
    .mood-btn:hover {{ transform: scale(1.18); }}
    .hero {{ margin-bottom: 36px; }}
    .ticket {{
      display: inline-block; background: var(--panel2); border: 1px solid var(--line);
      color: var(--text); padding: 4px 12px; border-radius: 999px;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.78rem; margin-bottom: 14px;
    }}
    .ticket i {{ display: inline-block; width: 7px; height: 7px; border-radius: 50%; background: var(--accent); margin-right: 8px; }}
    h1 {{ margin: 0 0 12px; font-size: clamp(2.1rem, 5vw, 3.4rem); font-weight: 800; letter-spacing: -0.03em; line-height: 1.06; }}
    h1 span {{ color: var(--accent); }}
    p.lead {{ color: var(--muted); font-size: 1.1rem; max-width: 740px; margin: 0 0 24px; }}
    .card {{
      background: var(--panel); border: 1px solid var(--line); border-radius: 18px;
      padding: 24px 26px; margin-bottom: 26px;
    }}
    .source-box {{
      display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between;
      background: var(--bg); border: 1px solid var(--line); border-radius: 12px; padding: 12px 16px; margin: 14px 0 18px;
    }}
    .source-box code {{ background: transparent; padding: 0; font-size: 0.96rem; color: var(--accent); }}
    .btn-copy {{
      background: var(--panel2); color: var(--text); border: 1px solid var(--line); border-radius: 8px;
      padding: 7px 14px; font-size: 0.84rem; font-weight: 600; cursor: pointer;
    }}
    .btn-copy:hover {{ border-color: var(--accent); }}
    a.repo-zip {{
      display: inline-block; background: var(--accent); color: #0A0A0A; font-weight: 700;
      text-decoration: none; padding: 11px 20px; border-radius: 999px;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.92rem;
    }}
    code {{
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      background: var(--panel2); padding: 2px 6px; border-radius: 6px; color: var(--text);
    }}
    .grid {{
      display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px; margin-top: 16px;
    }}
    .addon-card {{
      background: var(--panel2); border: 1px solid var(--line); border-radius: 14px; padding: 18px 20px;
    }}
    .addon-top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }}
    .addon-card h3 {{ margin: 0 0 4px; font-size: 1.08rem; }}
    .mono-id {{ margin: 0 0 8px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.78rem; color: var(--dim); }}
    .addon-desc {{ margin: 0; color: var(--muted); font-size: 0.92rem; }}
    .badge {{
      display: inline-block; border: 1px solid var(--line); background: var(--bg);
      color: var(--accent); padding: 2px 9px; border-radius: 999px; font-size: 0.72rem; font-weight: 700;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    }}
    details {{ border-top: 1px solid var(--line); padding: 12px 0; }}
    details summary {{ cursor: pointer; font-weight: 600; }}
    details p {{ color: var(--muted); margin: 8px 0 0; }}
    footer {{ text-align: center; color: var(--dim); font-size: 0.88rem; margin-top: 40px; }}
    footer a {{ color: var(--muted); }}
  </style>
</head>
<body>
  <div class="wrap">
    <header class="nav">
      <div class="brand">kodi toolbox<span>.</span></div>
      <nav class="nav-links">
        <a href="#install">Install</a>
        <a href="#addons">Add-ons (7)</a>
        <a href="#faq">FAQ</a>
        <a href="{html.escape(source_url)}">GitHub</a>
        <a href="https://github.com/BMKoscak/afterglow">Afterglow Skin</a>
      </nav>
      <div class="moods" title="Preview Afterglow accent moods">
        <button class="mood-btn" style="background:#FF6A3D" onclick="setAccent('#FF6A3D')" aria-label="Ember"></button>
        <button class="mood-btn" style="background:#5B8CFF" onclick="setAccent('#5B8CFF')" aria-label="Signal"></button>
        <button class="mood-btn" style="background:#FFB23D" onclick="setAccent('#FFB23D')" aria-label="Sodium"></button>
        <button class="mood-btn" style="background:#3DDC97" onclick="setAccent('#3DDC97')" aria-label="Mint"></button>
        <button class="mood-btn" style="background:#FF5A78" onclick="setAccent('#FF5A78')" aria-label="Rose"></button>
      </div>
    </header>

    <section class="hero">
      <div class="ticket"><i></i>KODI 19–22 · ZERO EXTERNAL DEPENDENCIES · v{html.escape(repo_version)}</div>
      <h1>{html.escape(repo_name)}<span>.</span></h1>
      <p class="lead">{html.escape(config.get("description", ""))}</p>
    </section>

    <section id="install" class="card">
      <h2>Install in Kodi &amp; Afterglow (60 Seconds)</h2>
      <div class="source-box">
        <code id="source-url">{html.escape(canonical_base)}/</code>
        <button class="btn-copy" onclick="copyUrl()">Copy Source URL</button>
      </div>
      <p>Direct repository zip (for Kodi File Manager or manual install):</p>
      <p><a class="repo-zip" href="{html.escape(repo_zip)}">{html.escape(repo_zip)}</a></p>
      <ol>
        <li>Open Kodi → <strong>Settings → File Manager → Add source</strong> and enter <code>{html.escape(canonical_base)}/</code>.</li>
        <li>Open <strong>Add-ons → Install from zip file</strong> (in Afterglow: <strong>Home → Add-ons → Install from zip</strong>) and select <code>{html.escape(repo_zip)}</code>.</li>
        <li>Open <strong>Install from repository → {html.escape(repo_name)}</strong> and install any of the 7 add-ons below.</li>
      </ol>
    </section>

    <section id="addons" class="card">
      <h2>Included Add-ons ({len(utility_addons)})</h2>
      <div class="grid">
{cards_block}
      </div>
    </section>

    <section id="faq" class="card">
      <h2>Quick FAQ</h2>
      <details open>
        <summary>Does this work on LibreELEC, Raspberry Pi, Fire TV, and Nvidia Shield?</summary>
        <p>Yes. Every add-on uses pure Python 3 stdlib and built-in Kodi modules—zero pip dependencies or native binaries required.</p>
      </details>
      <details>
        <summary>How does it pair with the Afterglow skin?</summary>
        <p>Every add-on ships 256×256 Late Show icons, 1280×720 fanart backdrops for Afterglow's Add-on Hub, Poster/Hero metadata for Public Feeds, compact dialogs for DialogConfirm, and 1-click Afterglow Theme &amp; Keymap snapshots in Quick Backup.</p>
      </details>
      <details>
        <summary>How does Storage &amp; Thumbnail Cleaner protect Textures13.db?</summary>
        <p>It opens <code>Textures13.db</code> in read-only SQLite mode so Kodi never hits database locks, previews exact byte savings, and keeps active <code>kodi.log</code> files intact.</p>
      </details>
    </section>

    <footer>
      MIT License · Built by <a href="https://github.com/BMKoscak">BMKoscak</a> · <a href="{html.escape(source_url)}">Source on GitHub</a>
    </footer>
  </div>
  <script>
    function setAccent(hex) {{ document.documentElement.style.setProperty('--accent', hex); }}
    function copyUrl() {{
      var txt = document.getElementById('source-url').textContent;
      if (navigator.clipboard) navigator.clipboard.writeText(txt);
    }}
  </script>
</body>
</html>
"""


def render_sitemap_xml(base_url: str) -> str:
    today = datetime.date.today().isoformat()
    clean = base_url.rstrip("/")
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        "  <url>\n"
        f"    <loc>{html.escape(clean)}/</loc>\n"
        f"    <lastmod>{today}</lastmod>\n"
        "    <changefreq>weekly</changefreq>\n"
        "    <priority>1.0</priority>\n"
        "  </url>\n"
        "</urlset>\n"
    )


def render_robots_txt(base_url: str) -> str:
    clean = base_url.rstrip("/")
    return f"User-agent: *\nAllow: /\n\nSitemap: {clean}/sitemap.xml\n"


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

    # Render dist/index.html, sitemap.xml, robots.txt, and social-preview.png
    index_html = render_index_html(config, resolved_url, addons_meta)
    with open(os.path.join(dist_dir, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(index_html)
    with open(os.path.join(dist_dir, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as f:
        f.write(render_sitemap_xml(resolved_url))
    with open(os.path.join(dist_dir, "robots.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(render_robots_txt(resolved_url))

    social_src = os.path.join(DOCS_DIR, "social-preview.png")
    if os.path.isfile(social_src):
        shutil.copy2(social_src, os.path.join(dist_dir, "social-preview.png"))
    repo_icon = os.path.join(addons_dir, config["repo_id"], "icon.png")
    if os.path.isfile(repo_icon):
        shutil.copy2(repo_icon, os.path.join(dist_dir, "icon.png"))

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
