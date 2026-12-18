#!/usr/bin/env python3
"""Build script for the Kodi Toolbox repository and Late Show interactive web showcase."""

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

ADDON_CATEGORIES = {
    "script.whattowatch": "playback",
    "service.autosubaudio": "playback",
    "service.introskipper": "playback",
    "script.quickbackup": "maintenance",
    "script.netcachetuner": "maintenance",
    "script.kodicleaner": "maintenance",
    "service.webhookbridge": "remote",
    "script.keymapdoctor": "remote",
    "plugin.video.publicfeeds": "media",
    "plugin.video.fastbrowser": "media",
}


def load_config(config_path: str = CONFIG_PATH) -> dict:
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def resolve_base_url(config: dict, base_url: str = None, github_repo: str = None) -> str:
    if base_url:
        return base_url.rstrip("/")
    if github_repo and "/" in github_repo:
        owner, repo = github_repo.split("/", 1)
        if owner and repo:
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
        "provides": provides or ("repository" if addon_id.startswith("repository.") else "service"),
        "category": ADDON_CATEGORIES.get(addon_id, "maintenance"),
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
                "screenshot": [
                    f"{canonical_base}/screens/screen-hub.svg",
                    f"{canonical_base}/screens/screen-spotlight.svg",
                    f"{canonical_base}/screens/screen-tuner.svg",
                    f"{canonical_base}/screens/screen-browser.svg",
                ],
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
        search_blob = f"{meta['name']} {meta['id']} {meta['summary']} {meta['provides']}".lower()
        cards_html.append(
            f'        <article class="addon-card" data-cat="{html.escape(meta["category"])}" data-search="{html.escape(search_blob)}">\n'
            f'          <div class="addon-top"><span class="tag dark">{html.escape(meta["provides"].upper())}</span><code>v{html.escape(meta["version"])}</code></div>\n'
            f'          <h3>{html.escape(meta["name"])}</h3>\n'
            f'          <p class="mono-id">{html.escape(meta["id"])}</p>\n'
            f'          <p class="addon-desc">{html.escape(meta["summary"])}</p>\n'
            '        </article>'
        )
    cards_block = "\n".join(cards_html)

    # IMPORTANT: Keep plain <a class="repo-zip" href="repository...zip">repository...zip</a>
    # with no nested HTML tags inside <a>, and avoid any other relative file links
    # so Kodi's CHTTPDirectory File Manager lists and installs the repository zip cleanly.
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(repo_name)} — 10 Fast, Zero-Bloat Add-ons for Kodi 19–22, LibreELEC &amp; Afterglow</title>
<meta name="description" content="{html.escape(config.get('description', ''))}">
<meta name="keywords" content="Kodi repository, Kodi addons, Kodi 21 Omega, Kodi 22 Piers, LibreELEC, CoreELEC, Afterglow Kodi skin, Kodi intro skipper, Kodi Home Assistant webhook, Kodi keymap generator, Kodi cache tuner, Kodi thumbnail cleaner, Kodi web browser">
<meta name="author" content="{html.escape(config.get('author', 'BMKoscak'))}">
<meta name="theme-color" content="#0A0A0A">
<link rel="canonical" href="{html.escape(canonical_base)}/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{html.escape(repo_name)}">
<meta property="og:url" content="{html.escape(canonical_base)}/">
<meta property="og:title" content="{html.escape(repo_name)} — 10 Kodi 19–22 Tools &amp; Afterglow Companion">
<meta property="og:description" content="{html.escape(config.get('summary', ''))}">
<meta property="og:image" content="{html.escape(canonical_base)}/social-preview.png">
<meta property="og:image:width" content="1280">
<meta property="og:image:height" content="640">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(repo_name)}">
<meta name="twitter:description" content="{html.escape(config.get('summary', ''))}">
<meta name="twitter:image" content="{html.escape(canonical_base)}/social-preview.png">
<script type="application/ld+json">{json.dumps(json_ld)}</script>
<link rel="icon" href="icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500;600;800&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet">
<style>
:root {{
  --bg:#0A0A0A; --raise:#161615; --raise2:#1F1E1C; --line:rgba(255,255,255,.09);
  --text:#F2F0EC; --muted:#A6A29B; --dim:#7F7B74; --a1:#FF6A3D; --pad:clamp(20px,5vw,72px);
  --notch: radial-gradient(circle 5px at 0 50%,#0000 96%,#000) left/51% 100% no-repeat, radial-gradient(circle 5px at 100% 50%,#0000 96%,#000) right/51% 100% no-repeat;
}}
* {{ box-sizing:border-box; margin:0; padding:0 }}
html {{ scroll-behavior:smooth }}
body {{ background:var(--bg); color:var(--text); font-family:'Inter Tight',system-ui,sans-serif; -webkit-font-smoothing:antialiased; overflow-x:hidden; line-height:1.55 }}
a {{ color:inherit }}
.mono {{ font-family:'JetBrains Mono',ui-monospace,monospace }}
.grain {{ position:fixed; inset:-50%; z-index:50; pointer-events:none; opacity:.045; mix-blend-mode:screen; background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E"); animation:grain .9s steps(5) infinite }}
@keyframes grain {{ 0%,100%{{transform:translate(0,0)}} 25%{{transform:translate(-3%,2%)}} 50%{{transform:translate(2%,-3%)}} 75%{{transform:translate(3%,3%)}} }}
.tag {{ display:inline-flex; align-items:center; height:26px; padding:0 13px; font:600 11px 'JetBrains Mono',monospace; letter-spacing:.05em; text-transform:uppercase; background:var(--a1); color:var(--bg); -webkit-mask:var(--notch); mask:var(--notch) }}
.tag.dark {{ background:var(--raise2); color:var(--text) }}
nav {{ position:fixed; top:0; left:0; right:0; z-index:40; display:flex; align-items:center; gap:24px; padding:18px var(--pad); transition:background .3s, box-shadow .3s }}
nav.solid {{ background:rgba(10,10,10,.92); backdrop-filter:blur(8px); box-shadow:0 1px 0 var(--line) }}
.word {{ font-weight:800; letter-spacing:-.045em; font-size:23px; text-decoration:none }}
.word i {{ font-style:normal; color:var(--a1) }}
nav .links {{ display:flex; gap:20px; font-size:15px; color:var(--muted) }}
nav .links a {{ text-decoration:none; transition:color .2s }} nav .links a:hover {{ color:var(--text) }}
nav .gh {{ margin-left:auto; display:inline-flex; align-items:center; gap:8px; height:38px; padding:0 16px; border-radius:19px; border:1.5px solid #3A3835; text-decoration:none; font-weight:600; font-size:14px }}
nav .gh:hover {{ border-color:var(--text) }}
@media (max-width:780px){{ nav .links{{display:none}} }}

.hero {{ position:relative; min-height:92vh; display:flex; align-items:center; padding:110px var(--pad) 60px; overflow:hidden }}
.hero::before {{ content:''; position:absolute; left:0; top:0; bottom:0; width:3px; background:var(--a1); transform-origin:top; animation:draw 1.2s cubic-bezier(.2,.8,.2,1) both }}
@keyframes draw {{ from{{transform:scaleY(0)}} }}
.hero-copy {{ position:relative; z-index:3; max-width:650px }}
.kicker {{ display:flex; align-items:center; gap:12px; color:var(--muted); font:500 12px 'JetBrains Mono',monospace; letter-spacing:.06em; text-transform:uppercase }}
.kicker::before {{ content:''; width:9px; height:9px; border-radius:50%; background:var(--a1); animation:blink 1.4s steps(2) infinite }}
@keyframes blink {{ 50%{{opacity:.2}} }}
h1 {{ font-size:clamp(54px,8.6vw,122px); font-weight:800; letter-spacing:-.06em; line-height:.9; margin:20px 0 22px }}
h1 i {{ font-style:normal; color:var(--a1) }}
.lead {{ font-size:clamp(17px,1.55vw,21px); line-height:1.55; color:#CFCBC4; max-width:560px }}
.ctas {{ display:flex; gap:12px; flex-wrap:wrap; margin-top:28px; align-items:center }}
.btn {{ display:inline-flex; align-items:center; gap:9px; height:48px; padding:0 24px; border-radius:24px; font-weight:600; font-size:15px; text-decoration:none; transition:transform .25s, border-color .2s }}
.btn.pri {{ background:var(--text); color:var(--bg) }} .btn.pri:hover {{ background:#fff; transform:translateY(-2px) }}
.btn.sec {{ border:1.5px solid #3A3835 }} .btn.sec:hover {{ border-color:var(--text) }}
a.repo-zip {{ display:inline-flex; align-items:center; height:48px; padding:0 24px; border-radius:24px; background:var(--a1); color:#0A0A0A; font:700 14px 'JetBrains Mono',monospace; text-decoration:none }}
.meta {{ display:flex; gap:8px; flex-wrap:wrap; margin-top:26px }}

.deck {{ position:absolute; z-index:1; width:min(96vh,62vw); aspect-ratio:1; right:calc(min(96vh,62vw) * -.34); top:50%; transform:translateY(-50%) }}
.record {{ position:absolute; inset:0; border-radius:50%; cursor:grab; touch-action:none; background:repeating-radial-gradient(circle at 50% 50%, #121212 0 2px, #191919 2px 3px, #121212 3px 6px); box-shadow:inset 0 0 0 1px #242321, 0 40px 120px rgba(0,0,0,.6) }}
.record:active {{ cursor:grabbing }}
.label {{ position:absolute; left:50%; top:50%; width:34%; height:34%; transform:translate(-50%,-50%); border-radius:50%; overflow:hidden; display:grid; grid-template-columns:1fr 1fr; grid-template-rows:1fr 1fr }}
.label b:nth-child(1){{background:var(--a1)}} .label b:nth-child(2){{background:#205278}} .label b:nth-child(3){{background:#E8B84A}} .label b:nth-child(4){{background:#F0E8D6}}
.label::after {{ content:''; position:absolute; left:50%; top:50%; width:8%; height:8%; transform:translate(-50%,-50%); border-radius:50%; background:var(--bg) }}
.hint {{ position:absolute; z-index:3; right:var(--pad); bottom:28px; color:var(--dim); font:500 11px 'JetBrains Mono',monospace; text-transform:uppercase; text-align:right }}
@media (max-width:960px){{ .deck{{opacity:.25}} }}

section {{ padding:86px var(--pad); position:relative }}
.sh {{ display:flex; align-items:center; gap:18px; margin-bottom:34px }}
.sh h2 {{ font-size:clamp(34px,4.5vw,60px); font-weight:800; letter-spacing:-.045em; line-height:.95 }}
.sh .rule {{ flex:1; height:1px; background:var(--line) }}
.reveal {{ opacity:0; transform:translateY(24px); transition:opacity .7s, transform .7s }}
.reveal.in {{ opacity:1; transform:none }}

.accents {{ display:flex; gap:10px; align-items:center; flex-wrap:wrap; margin-bottom:24px }}
.sw {{ width:36px; height:36px; border-radius:50%; border:0; cursor:pointer; outline:2px solid transparent; outline-offset:4px; transition:transform .2s }}
.sw:hover {{ transform:scale(1.1) }} .sw[aria-pressed=true] {{ outline-color:var(--text) }}
.accent-name {{ font:500 12px 'JetBrains Mono',monospace; color:var(--muted); text-transform:uppercase }}

.stage {{ position:relative; border-radius:16px; overflow:hidden; background:var(--raise); aspect-ratio:16/9; outline:1px solid var(--line) }}
.stage img {{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; opacity:0; transition:opacity .45s }}
.stage img.on {{ opacity:1 }}
.thumbs {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:12px; margin-top:16px }}
.thumb {{ background:none; border:0; cursor:pointer; text-align:left; color:var(--muted) }}
.thumb img {{ width:100%; aspect-ratio:16/9; object-fit:cover; border-radius:8px; outline:2px solid transparent; outline-offset:3px; display:block }}
.thumb[aria-pressed=true] img {{ outline-color:var(--a1) }}
.thumb span {{ display:block; margin-top:8px; font:500 11px 'JetBrains Mono',monospace; text-transform:uppercase }}

.filter-bar {{ display:flex; flex-wrap:wrap; gap:10px; align-items:center; margin-bottom:22px }}
.fbtn {{ background:var(--raise); color:var(--muted); border:1px solid var(--line); border-radius:999px; padding:8px 16px; font:600 13px 'Inter Tight',sans-serif; cursor:pointer }}
.fbtn.on {{ background:var(--a1); color:#0A0A0A; border-color:var(--a1) }}
.search-in {{ margin-left:auto; min-width:220px; background:var(--raise); border:1px solid var(--line); color:var(--text); border-radius:999px; padding:9px 16px; font-size:14px }}

.grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(270px,1fr)); gap:16px }}
.addon-card {{ background:var(--raise); border:1px solid var(--line); border-radius:16px; padding:20px; transition:border-color .2s, transform .2s }}
.addon-card:hover {{ border-color:var(--a1); transform:translateY(-2px) }}
.addon-top {{ display:flex; justify-content:space-between; align-items:center; margin-bottom:10px }}
.addon-card h3 {{ font-size:1.1rem; font-weight:800; margin-bottom:4px }}
.mono-id {{ font:500 12px 'JetBrains Mono',monospace; color:var(--dim); margin-bottom:8px }}
.addon-desc {{ color:var(--muted); font-size:0.93rem }}

.tools-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(320px,1fr)); gap:24px }}
.panel {{ background:var(--raise); border:1px solid var(--line); border-radius:18px; padding:24px }}
.panel h3 {{ font-size:1.3rem; font-weight:800; margin-bottom:12px }}
.row-ctrl {{ display:flex; flex-direction:column; gap:6px; margin-bottom:14px; font-size:0.92rem; color:var(--muted) }}
.row-ctrl select, .row-ctrl input[type=range] {{ width:100%; accent-color:var(--a1) }}
.row-ctrl select {{ background:var(--bg); color:var(--text); border:1px solid var(--line); border-radius:8px; padding:8px }}
.checks {{ display:grid; gap:8px; margin-bottom:14px; font-size:0.92rem; color:var(--muted) }}
.checks label {{ display:flex; gap:10px; align-items:center; cursor:pointer }}
pre {{ position:relative; background:var(--bg); border:1px solid var(--line); border-radius:12px; padding:16px; overflow-x:auto; font:400 12.5px/1.6 'JetBrains Mono',monospace; color:#D9D5CE }}
.copy {{ position:absolute; right:10px; top:10px; height:28px; padding:0 12px; border-radius:14px; border:0; background:var(--raise2); color:var(--text); font:500 11px 'JetBrains Mono',monospace; cursor:pointer }}
code {{ font:500 13px 'JetBrains Mono',monospace; background:var(--raise2); padding:2px 6px; border-radius:5px }}

.source-box {{ display:flex; flex-wrap:wrap; gap:12px; align-items:center; justify-content:space-between; background:var(--bg); border:1px solid var(--line); border-radius:12px; padding:14px 16px; margin:16px 0 }}
ol.steps {{ list-style:none; counter-reset:s; margin-top:16px }}
ol.steps li {{ counter-increment:s; display:flex; gap:14px; padding:12px 0; border-bottom:1px solid var(--line); color:#CFCBC4 }}
ol.steps li::before {{ content:counter(s,decimal-leading-zero); font:600 12px 'JetBrains Mono',monospace; color:var(--a1); padding-top:3px }}
details {{ border-top:1px solid var(--line); padding:14px 0 }}
details summary {{ cursor:pointer; font-weight:700 }}
details p {{ color:var(--muted); margin-top:8px }}
footer {{ padding:50px var(--pad); border-top:1px solid var(--line); display:flex; flex-wrap:wrap; gap:20px; align-items:center; color:var(--dim); font:500 12px 'JetBrains Mono',monospace }}
@media (prefers-reduced-motion:reduce){{ *,*::before,*::after{{animation:none!important;transition:none!important}} .reveal{{opacity:1;transform:none}} }}
</style>
</head>
<body>
<div class="grain" aria-hidden="true"></div>
<nav id="nav">
  <a class="word" href="#top">kodi toolbox<i>.</i></a>
  <div class="links"><a href="#screens">Screens</a><a href="#addons">Add-ons (10)</a><a href="#tools">Live Tools</a><a href="#install">Install</a><a href="#faq">FAQ</a></div>
  <a class="gh" href="{html.escape(source_url)}">GitHub</a>
</nav>

<header class="hero" id="top">
  <div class="hero-copy">
    <div class="kicker">Kodi 19–22 · Pure Python 3 · Afterglow Ready</div>
    <h1>kodi toolbox<i>.</i></h1>
    <p class="lead">{html.escape(config.get("description", ""))}</p>
    <div class="ctas">
      <a class="repo-zip" href="{html.escape(repo_zip)}">{html.escape(repo_zip)}</a>
      <a class="btn pri" href="#install">Install Guide</a>
      <a class="btn sec" href="#tools">Live Config Tools</a>
    </div>
    <div class="meta">
      <span class="tag">MIT</span><span class="tag dark">10 Add-ons</span><span class="tag dark">LibreELEC · Pi</span><span class="tag dark">Shield · Fire TV</span><span class="tag dark">Zero pip deps</span>
    </div>
  </div>
  <div class="deck" aria-hidden="true">
    <div class="record" id="record"><div class="label"><b></b><b></b><b></b><b></b></div></div>
  </div>
  <div class="hint">Drag or spin the reel</div>
</header>

<section id="screens" class="reveal">
  <div class="sh"><span class="tag">01</span><h2>TV Screens &amp; Moods</h2><div class="rule"></div></div>
  <div class="accents">
    <button class="sw" style="background:#FF6A3D" aria-pressed="true" onclick="setAccent('#FF6A3D','Ember',this)" aria-label="Ember"></button>
    <button class="sw" style="background:#5B8CFF" aria-pressed="false" onclick="setAccent('#5B8CFF','Signal',this)" aria-label="Signal"></button>
    <button class="sw" style="background:#FFB23D" aria-pressed="false" onclick="setAccent('#FFB23D','Sodium',this)" aria-label="Sodium"></button>
    <button class="sw" style="background:#3DDC97" aria-pressed="false" onclick="setAccent('#3DDC97','Mint',this)" aria-label="Mint"></button>
    <button class="sw" style="background:#FF5A78" aria-pressed="false" onclick="setAccent('#FF5A78','Rose',this)" aria-label="Rose"></button>
    <span class="accent-name" id="accent-name">Ember</span>
  </div>
  <div class="stage" id="stage">
    <img src="screens/screen-hub.svg" alt="Afterglow Add-on Hub with Kodi Toolbox" class="on">
    <img src="screens/screen-spotlight.svg" alt="What to Watch custom WindowXMLDialog Spotlight Card">
    <img src="screens/screen-tuner.svg" alt="Network and Cache Tuner benchmark HUD">
    <img src="screens/screen-browser.svg" alt="Fast In-Kodi Web and Video Browser">
  </div>
  <div class="thumbs">
    <button class="thumb" aria-pressed="true" onclick="showScreen(0,this)"><img src="screens/screen-hub.svg" alt=""><span>01 · Add-on Hub</span></button>
    <button class="thumb" aria-pressed="false" onclick="showScreen(1,this)"><img src="screens/screen-spotlight.svg" alt=""><span>02 · Spotlight Card</span></button>
    <button class="thumb" aria-pressed="false" onclick="showScreen(2,this)"><img src="screens/screen-tuner.svg" alt=""><span>03 · Cache Tuner</span></button>
    <button class="thumb" aria-pressed="false" onclick="showScreen(3,this)"><img src="screens/screen-browser.svg" alt=""><span>04 · Web Browser</span></button>
  </div>
</section>

<section id="addons" class="reveal">
  <div class="sh"><span class="tag">02</span><h2>The Ten Add-ons</h2><div class="rule"></div></div>
  <div class="filter-bar">
    <button class="fbtn on" onclick="filterAddons('all',this)">All (10)</button>
    <button class="fbtn" onclick="filterAddons('playback',this)">Playback &amp; TV</button>
    <button class="fbtn" onclick="filterAddons('maintenance',this)">Backup &amp; Maintenance</button>
    <button class="fbtn" onclick="filterAddons('remote',this)">Smart Home &amp; Remotes</button>
    <button class="fbtn" onclick="filterAddons('media',this)">Open Media &amp; Web</button>
    <input class="search-in" type="search" id="addon-q" placeholder="Filter add-ons..." oninput="filterAddons(curCat)">
  </div>
  <div class="grid" id="addon-grid">
{cards_block}
  </div>
</section>

<section id="tools" class="reveal">
  <div class="sh"><span class="tag">03</span><h2>Live Kodi Config Tools</h2><div class="rule"></div></div>
  <div class="tools-grid">
    <div class="panel">
      <h3>Kodi Cache &amp; Buffer Calculator</h3>
      <div class="row-ctrl">
        <label>Kodi Version</label>
        <select id="calc-ver" onchange="updateCacheCalc()">
          <option value="21">Kodi 21 Omega / 22 Piers (Settings API)</option>
          <option value="20">Kodi 19 Matrix / 20 Nexus (advancedsettings.xml)</option>
        </select>
      </div>
      <div class="row-ctrl">
        <label>Device Total RAM: <strong id="ram-lbl">4 GB</strong></label>
        <input type="range" id="calc-ram" min="1" max="16" value="4" oninput="updateCacheCalc()">
      </div>
      <div class="row-ctrl">
        <label>Measured Speed: <strong id="mbps-lbl">120 Mbps</strong></label>
        <input type="range" id="calc-mbps" min="10" max="500" step="10" value="120" oninput="updateCacheCalc()">
      </div>
      <pre><button class="copy" onclick="copyPre('calc-out',this)">Copy</button><code id="calc-out"></code></pre>
    </div>

    <div class="panel">
      <h3>Remote Keymap XML Builder</h3>
      <div class="checks">
        <label><input type="checkbox" id="km-back" checked onchange="updateKeymap()"> Fullscreen Back / Backspace → Stop Video</label>
        <label><input type="checkbox" id="km-red" checked onchange="updateKeymap()"> Red / F1 → Launch What to Watch</label>
        <label><input type="checkbox" id="km-green" checked onchange="updateKeymap()"> Green / F2 → Cycle Subtitles</label>
        <label><input type="checkbox" id="km-yellow" checked onchange="updateKeymap()"> Yellow / F3 → Cycle Audio Language</label>
        <label><input type="checkbox" id="km-blue" checked onchange="updateKeymap()"> Blue / F4 → Seek +85s (Skip Intro)</label>
      </div>
      <pre><button class="copy" onclick="copyPre('km-out',this)">Copy</button><code id="km-out"></code></pre>
    </div>
  </div>
</section>

<section id="install" class="reveal">
  <div class="sh"><span class="tag">04</span><h2>Install in 60 Seconds</h2><div class="rule"></div></div>
  <div class="panel">
    <div class="source-box">
      <code id="source-url">{html.escape(canonical_base)}/</code>
      <button class="btn-copy copy" style="position:static" onclick="copyPre('source-url',this)">Copy Source URL</button>
    </div>
    <ol class="steps">
      <li><span>Open Kodi → <strong>Settings → File Manager → Add source</strong> and enter <code>{html.escape(canonical_base)}/</code>.</span></li>
      <li><span>Name the source <code>Kodi Toolbox</code>, then open <strong>Add-ons → Install from zip file</strong> (in <a href="https://github.com/BMKoscak/afterglow">Afterglow</a>: <strong>Home → Add-ons → Install from zip</strong>).</span></li>
      <li><span>Pick <code>Kodi Toolbox</code> and install <code>{html.escape(repo_zip)}</code>, then open <strong>Install from repository → {html.escape(repo_name)}</strong>.</span></li>
    </ol>
  </div>
</section>

<section id="faq" class="reveal">
  <div class="sh"><span class="tag">05</span><h2>FAQ</h2><div class="rule"></div></div>
  <div class="panel">
    <details open><summary>Does this work on LibreELEC, Raspberry Pi, Fire TV, and Nvidia Shield?</summary><p>Yes. All 10 add-ons use pure Python 3 stdlib and built-in Kodi modules—zero pip dependencies or external binaries.</p></details>
    <details><summary>How does it pair with the Afterglow skin?</summary><p>Every package ships 256×256 Late Show icons, 1280×720 fanart backdrops for Afterglow's Add-on Hub, a custom WindowXMLDialog Spotlight card in What to Watch, Poster/Hero metadata in Public Feeds, and 1-click Afterglow Theme &amp; Keymap snapshots in Quick Backup.</p></details>
    <details><summary>How does Storage &amp; Thumbnail Cleaner keep Textures13.db safe?</summary><p>It opens Textures13.db in SQLite read-only mode (?mode=ro) so Windows and LibreELEC never hit file locks, previews byte savings first, and leaves active kodi.log files untouched.</p></details>
    <details><summary>Can I use Smart Home Webhooks without exposing Kodi to the internet?</summary><p>Yes. Outbound webhooks go straight over your LAN to Home Assistant or Node-RED, and the optional LAN Phone Remote runs solely on your local Wi-Fi with optional PIN/token protection.</p></details>
  </div>
</section>

<footer>
  <span class="word" style="font-size:20px;color:var(--text)">kodi toolbox<i>.</i></span>
  <span>MIT License · v{html.escape(repo_version)}</span>
  <a href="{html.escape(source_url)}">GitHub</a>
  <a href="https://github.com/BMKoscak/afterglow">Afterglow Skin</a>
  <a href="{html.escape(source_url)}/releases/latest">Releases</a>
</footer>

<script>
const nav = document.getElementById('nav');
window.addEventListener('scroll', () => nav.classList.toggle('solid', window.scrollY > 30));

const obs = new IntersectionObserver(es => es.forEach(e => {{ if (e.isIntersecting) e.target.classList.add('in'); }}), {{threshold:.08}});
document.querySelectorAll('.reveal').forEach(el => obs.observe(el));

// Interactive spinning reel
const rec = document.getElementById('record');
let angle = 0, vel = 0.25, dragging = false, lastA = 0;
function ptrAngle(e){{ const r = rec.getBoundingClientRect(); return Math.atan2(e.clientY - (r.top + r.height/2), e.clientX - (r.left + r.width/2)) * 180 / Math.PI; }}
rec.addEventListener('pointerdown', e => {{ dragging = true; lastA = ptrAngle(e); rec.setPointerCapture(e.pointerId); }});
rec.addEventListener('pointermove', e => {{ if (!dragging) return; const a = ptrAngle(e); let d = a - lastA; if (d > 180) d -= 360; if (d < -180) d += 360; angle += d; vel = d * 0.4; lastA = a; }});
window.addEventListener('pointerup', () => dragging = false);
(function tick(){{ if (!dragging) {{ angle += vel; vel += (0.25 - vel) * 0.03; }} rec.style.transform = 'rotate(' + angle + 'deg)'; requestAnimationFrame(tick); }})();

function setAccent(hex, name, btn) {{
  document.documentElement.style.setProperty('--a1', hex);
  document.getElementById('accent-name').textContent = name;
  document.querySelectorAll('.sw').forEach(b => b.setAttribute('aria-pressed', String(b === btn)));
}}

function showScreen(idx, btn) {{
  document.querySelectorAll('#stage img').forEach((im, i) => im.classList.toggle('on', i === idx));
  document.querySelectorAll('.thumb').forEach(b => b.setAttribute('aria-pressed', String(b === btn)));
}}

var curCat = 'all';
function filterAddons(cat, btn) {{
  curCat = cat;
  if (btn) document.querySelectorAll('.fbtn').forEach(b => b.classList.toggle('on', b === btn));
  var q = (document.getElementById('addon-q').value || '').toLowerCase().trim();
  document.querySelectorAll('#addon-grid .addon-card').forEach(card => {{
    var okCat = (cat === 'all') || (card.dataset.cat === cat);
    var okQ = !q || card.dataset.search.indexOf(q) !== -1;
    card.style.display = (okCat && okQ) ? '' : 'none';
  }});
}}

function updateCacheCalc() {{
  var ver = document.getElementById('calc-ver').value;
  var ramGb = parseInt(document.getElementById('calc-ram').value, 10);
  var mbps = parseInt(document.getElementById('calc-mbps').value, 10);
  document.getElementById('ram-lbl').textContent = ramGb + ' GB';
  document.getElementById('mbps-lbl').textContent = mbps + ' Mbps';
  var cap = ramGb <= 2 ? 256 : (ramGb <= 6 ? 512 : 1024);
  var rawMb = Math.max(20, Math.min(Math.floor(ramGb * 1024 * 0.12), cap));
  var steps = [20,32,64,96,128,192,256,384,512,768,1024];
  var memMb = steps.filter(s => s <= rawMb).pop() || 20;
  var rf = mbps >= 150 ? '6.0' : (mbps >= 50 ? '5.0' : (mbps >= 20 ? '4.5' : '4.0'));
  var chunk = mbps >= 50 ? 131072 : 65536;
  var out = '';
  if (ver === '21') {{
    out = 'Settings -> Services -> Caching (Kodi 21/22)\\n' +
          '  Buffer Mode : Buffer all filesystems (1)\\n' +
          '  Memory Size : ' + memMb + ' MB\\n' +
          '  Read Factor : ' + rf + 'x\\n' +
          '  Chunk Size  : ' + (chunk / 1024) + ' KB (' + chunk + ')';
  }} else {{
    out = '<advancedsettings>\\n  <cache>\\n    <buffermode>1</buffermode>\\n    <memorysize>' + (memMb * 1024 * 1024) + '</memorysize>\\n    <readfactor>' + rf + '</readfactor>\\n  </cache>\\n</advancedsettings>';
  }}
  document.getElementById('calc-out').textContent = out;
}}

function updateKeymap() {{
  var lines = ['<keymap>'];
  if (document.getElementById('km-red').checked) {{
    lines.push('  <global><remote><red>RunScript(script.whattowatch)</red></remote><keyboard><f1>RunScript(script.whattowatch)</f1></keyboard></global>');
  }}
  var fsR = [], fsK = [];
  if (document.getElementById('km-back').checked) {{ fsR.push('<back>Stop</back>'); fsK.push('<backspace>Stop</backspace>'); }}
  if (document.getElementById('km-green').checked) {{ fsR.push('<green>NextSubtitle</green>'); fsK.push('<f2>NextSubtitle</f2>'); }}
  if (document.getElementById('km-yellow').checked) {{ fsR.push('<yellow>AudioNextLanguage</yellow>'); fsK.push('<f3>AudioNextLanguage</f3>'); }}
  if (document.getElementById('km-blue').checked) {{ fsR.push('<blue>Seek(85)</blue>'); fsK.push('<f4>Seek(85)</f4>'); }}
  if (fsR.length) {{
    lines.push('  <FullscreenVideo>');
    lines.push('    <remote>' + fsR.join('') + '</remote>');
    lines.push('    <keyboard>' + fsK.join('') + '</keyboard>');
    lines.push('  </FullscreenVideo>');
  }}
  lines.push('</keymap>');
  document.getElementById('km-out').textContent = lines.join('\\n');
}}

function copyPre(id, btn) {{
  var txt = document.getElementById(id).textContent;
  if (navigator.clipboard) navigator.clipboard.writeText(txt);
  var orig = btn.textContent;
  btn.textContent = 'Copied!';
  setTimeout(() => btn.textContent = orig, 1400);
}}

updateCacheCalc();
updateKeymap();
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


def render_llms_txt(config: dict, base_url: str, addons_meta: list) -> str:
    clean = base_url.rstrip("/")
    lines = [
        f"# {config['repo_name']} (v{config['repo_version']})",
        "",
        f"> {config.get('description', '')}",
        "",
        f"- Repository URL (Kodi File Manager): {clean}/",
        f"- Repository Zip: {clean}/{config['repo_id']}-{config['repo_version']}.zip",
        f"- Addons Manifest: {clean}/zips/addons.xml",
        f"- GitHub Source: {config.get('source_url', 'https://github.com/BMKoscak/kodi-toolbox')}",
        "",
        "## Included Add-ons",
    ]
    for m in addons_meta:
        if m["id"] != config["repo_id"]:
            lines.append(f"- `{m['id']}` ({m['name']} v{m['version']}): {m['summary']}")
    return "\n".join(lines) + "\n"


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

        shutil.copy2(meta["xml_path"], os.path.join(target_dir, "addon.xml"))
        for asset in ("icon.png", "fanart.png"):
            asset_src = os.path.join(addon_dir, asset)
            if os.path.isfile(asset_src):
                shutil.copy2(asset_src, os.path.join(target_dir, asset))

        if meta["id"] == config["repo_id"]:
            shutil.copy2(zip_path, os.path.join(dist_dir, os.path.basename(zip_path)))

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

    md5_hex = hashlib.md5(addons_xml_bytes).hexdigest()
    md5_path = os.path.join(zips_root, "addons.xml.md5")
    with open(md5_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(md5_hex)

    with open(os.path.join(dist_dir, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(render_index_html(config, resolved_url, addons_meta))
    with open(os.path.join(dist_dir, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as f:
        f.write(render_sitemap_xml(resolved_url))
    with open(os.path.join(dist_dir, "robots.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(render_robots_txt(resolved_url))
    with open(os.path.join(dist_dir, "llms.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(render_llms_txt(config, resolved_url, addons_meta))

    social_src = os.path.join(DOCS_DIR, "social-preview.png")
    if os.path.isfile(social_src):
        shutil.copy2(social_src, os.path.join(dist_dir, "social-preview.png"))
    repo_icon = os.path.join(addons_dir, config["repo_id"], "icon.png")
    if os.path.isfile(repo_icon):
        shutil.copy2(repo_icon, os.path.join(dist_dir, "icon.png"))
    screens_src = os.path.join(DOCS_DIR, "screens")
    if os.path.isdir(screens_src):
        shutil.copytree(screens_src, os.path.join(dist_dir, "screens"), dirs_exist_ok=True)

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
