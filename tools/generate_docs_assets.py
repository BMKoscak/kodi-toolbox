#!/usr/bin/env python3
"""Generate Late Show SVG banners, headers, 10 addon cards, 4 TV screens, and social-preview.png.

Pure Python 3 stdlib only. All SVGs are valid XML and GitHub-safe (no <script> or external @import).
"""

import argparse
import html
import math
import os
import struct
import xml.etree.ElementTree as ET
import zlib

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS_DIR = os.path.join(ROOT_DIR, "docs")
CARDS_DIR = os.path.join(DOCS_DIR, "cards")
SCREENS_DIR = os.path.join(DOCS_DIR, "screens")

FONT_SANS = "'Inter Tight', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

SECTION_HEADERS = [
    ("h-why.svg", "01", "Why Kodi Toolbox"),
    ("h-addons.svg", "02", "The Thirteen Add-ons + Afterglow Repo"),
    ("h-screens.svg", "03", "Screens & Live Tools"),
    ("h-afterglow.svg", "04", "Afterglow Skin & Repo Included"),
    ("h-install.svg", "05", "Install in 60 Seconds"),
    ("h-reference.svg", "06", "Add-on Deep Dive"),
    ("h-build.svg", "07", "Architecture & Linter"),
    ("h-faq.svg", "08", "Frequently Asked Questions"),
    ("h-license.svg", "09", "License & Credits"),
]


def _write_text(path: str, content: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    ET.fromstring(content.encode("utf-8"))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def build_banner_svg() -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 420" width="1280" height="420" role="img" aria-label="kodi toolbox — 10 fast, zero-bloat Kodi add-ons tailored for Afterglow">
  <style>
    @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.25; }} }}
    @keyframes eq1 {{ 0%, 100% {{ transform: scaleY(0.45); }} 50% {{ transform: scaleY(1); }} }}
    @keyframes eq2 {{ 0%, 100% {{ transform: scaleY(0.95); }} 50% {{ transform: scaleY(0.35); }} }}
    @keyframes eq3 {{ 0%, 100% {{ transform: scaleY(0.6); }} 50% {{ transform: scaleY(1); }} }}
    .reel {{ transform-origin: 1030px 210px; animation: spin 16s linear infinite; }}
    .dot {{ animation: pulse 1.5s steps(2) infinite; }}
    .b1 {{ transform-origin: 0 278px; animation: eq1 1.4s ease-in-out infinite; }}
    .b2 {{ transform-origin: 0 278px; animation: eq2 1.1s ease-in-out infinite; }}
    .b3 {{ transform-origin: 0 278px; animation: eq3 1.7s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <radialGradient id="glow" cx="80%" cy="35%" r="55%">
      <stop offset="0%" stop-color="#FF6A3D" stop-opacity="0.28"/>
      <stop offset="55%" stop-color="#FF6A3D" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#0A0A0A" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="accentGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FF6A3D"/>
      <stop offset="100%" stop-color="#FFCF8A"/>
    </linearGradient>
    <clipPath id="cardClip"><rect x="0" y="0" width="1280" height="420" rx="22"/></clipPath>
  </defs>
  <g clip-path="url(#cardClip)">
    <rect width="1280" height="420" fill="#0A0A0A"/>
    <rect width="1280" height="420" fill="url(#glow)"/>
    <line x1="72" y1="360" x2="1208" y2="360" stroke="#FFFFFF" stroke-opacity="0.08" stroke-width="1"/>
    <line x1="72" y1="0" x2="72" y2="420" stroke="#FFFFFF" stroke-opacity="0.04" stroke-width="1"/>
    <rect x="72" y="0" width="150" height="5" rx="2" fill="url(#accentGrad)"/>

    <g opacity="0.92">
      <circle cx="1030" cy="210" r="196" fill="#141413" stroke="#262523" stroke-width="2"/>
      <g class="reel">
        <circle cx="1030" cy="210" r="170" fill="none" stroke="#1F1E1C" stroke-width="2" stroke-dasharray="10 8"/>
        <circle cx="1030" cy="210" r="142" fill="none" stroke="#2A2826" stroke-width="1.5"/>
        <circle cx="1030" cy="210" r="112" fill="none" stroke="#FF6A3D" stroke-opacity="0.35" stroke-width="2" stroke-dasharray="36 20"/>
        <circle cx="1030" cy="116" r="24" fill="#0A0A0A" stroke="#302E2B" stroke-width="2"/>
        <circle cx="1030" cy="304" r="24" fill="#0A0A0A" stroke="#302E2B" stroke-width="2"/>
        <circle cx="936" cy="210" r="24" fill="#0A0A0A" stroke="#302E2B" stroke-width="2"/>
        <circle cx="1124" cy="210" r="24" fill="#0A0A0A" stroke="#302E2B" stroke-width="2"/>
      </g>
      <circle cx="1030" cy="210" r="54" fill="#1A1918" stroke="#FF6A3D" stroke-width="3"/>
      <polygon points="1018,191 1018,229 1052,210" fill="#F2F0EC"/>
    </g>

    <g transform="translate(768 0)">
      <rect class="b1" x="0" y="232" width="8" height="46" rx="4" fill="#FF6A3D"/>
      <rect class="b2" x="14" y="218" width="8" height="60" rx="4" fill="#F2F0EC" fill-opacity="0.85"/>
      <rect class="b3" x="28" y="242" width="8" height="36" rx="4" fill="#FF6A3D" fill-opacity="0.7"/>
      <rect class="b1" x="42" y="226" width="8" height="52" rx="4" fill="#A6A29B"/>
    </g>

    <g transform="translate(72 52)">
      <path d="M0 0 H456 V11 A6 6 0 0 0 456 23 V34 H0 V23 A6 6 0 0 0 0 11 Z" fill="#1A1918" stroke="#2D2B28" stroke-width="1"/>
      <circle cx="20" cy="17" r="4.5" fill="#FF6A3D"/>
      <text x="34" y="21.5" font-family="{FONT_MONO}" font-size="12.5" font-weight="600" fill="#F2F0EC" letter-spacing="1.1">KODI 19-22 · 13 ADD-ONS + AFTERGLOW REPO · V3.0.0</text>
    </g>

    <text x="72" y="188" font-family="{FONT_SANS}" font-size="78" font-weight="800" fill="#F2F0EC" letter-spacing="-2.5">kodi toolbox<tspan class="dot" fill="#FF6A3D">.</tspan></text>
    <text x="74" y="238" font-family="{FONT_SANS}" font-size="23" font-weight="500" fill="#A6A29B">13 zero-bloat Kodi add-ons + 1-click Afterglow Repository setup.</text>
    <text x="74" y="272" font-family="{FONT_SANS}" font-size="15" font-weight="400" fill="#7F7B74">Hub · Afterglow Repo · Library Doctor · Subtitle Sync · Randomizer · Backup · Audio/Sub · Skipper · Bridge · Keymaps · Cache · Cleaner · Feeds · Browser</text>

    <text x="74" y="388" font-family="{FONT_MONO}" font-size="13.5" fill="#A6A29B">SOURCE URL  <tspan fill="#FF6A3D">https://thebenn.me/kodi-toolbox/</tspan>  ·  PURE PYTHON 3 STDLIB</text>
  </g>
</svg>
'''


def build_section_header_svg(num: str, title: str) -> str:
    safe_title = html.escape(title)
    safe_num = html.escape(num)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 86" width="1000" height="86" role="img" aria-label="{safe_num} {safe_title}">
  <style>
    @keyframes blink {{ 50% {{ opacity: 0.25; }} }}
    .dot {{ animation: blink 1.8s steps(2) infinite; }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <g transform="translate(0 14)">
    <path d="M0 0 H74 V18 A9 9 0 0 0 74 36 V54 H0 V36 A9 9 0 0 0 0 18 Z" fill="#FF6A3D"/>
    <text x="37" y="34" text-anchor="middle" font-family="{FONT_MONO}" font-size="22" font-weight="700" fill="#0A0A0A">{safe_num}</text>
  </g>
  <text x="98" y="53" font-family="{FONT_SANS}" font-size="34" font-weight="800" fill="#F2F0EC" letter-spacing="-0.8">{safe_title}</text>
  <circle class="dot" cx="988" cy="41" r="5" fill="#FF6A3D"/>
  <line x1="98" y1="74" x2="1000" y2="74" stroke="#FFFFFF" stroke-opacity="0.14" stroke-width="1.5"/>
</svg>
'''


def _card_shell(badge: str, title: str, subtitle: str, body_svg: str) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 250" width="560" height="250" role="img" aria-label="{html.escape(title)}">
  <defs>
    <radialGradient id="cg" cx="85%" cy="20%" r="65%">
      <stop offset="0%" stop-color="#FF6A3D" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#141413" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="560" height="250" rx="18" fill="#141413" stroke="#2B2927" stroke-width="1.5"/>
  <rect width="560" height="250" rx="18" fill="url(#cg)"/>
  <rect x="28" y="0" width="76" height="4" rx="2" fill="#FF6A3D"/>
  <rect x="28" y="22" width="144" height="24" rx="12" fill="#1F1E1C" stroke="#33312E" stroke-width="1"/>
  <circle cx="44" cy="34" r="4" fill="#FF6A3D"/>
  <text x="56" y="38.5" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="#F2F0EC">{html.escape(badge)}</text>
  <text x="28" y="74" font-family="{FONT_SANS}" font-size="22" font-weight="800" fill="#F2F0EC">{html.escape(title)}</text>
  <text x="28" y="96" font-family="{FONT_SANS}" font-size="13" fill="#A6A29B">{html.escape(subtitle)}</text>
  {body_svg}
</svg>
'''


def build_cards() -> dict:
    cards = {}

    cards["whattowatch.svg"] = _card_shell(
        "SPOTLIGHT UI",
        "What to Watch",
        "Custom XML Poster Card · Double Feature · PVR",
        f'''
        <rect x="28" y="116" width="504" height="108" rx="12" fill="#1A1918" stroke="#2E2C29"/>
        <rect x="42" y="128" width="58" height="84" rx="6" fill="#2A2825" stroke="#FF6A3D" stroke-opacity="0.5"/>
        <text x="116" y="146" font-family="{FONT_SANS}" font-size="16" font-weight="700" fill="#F2F0EC">Blade Runner (1982)  ·  117 min  ·  ★ 8.1</text>
        <text x="116" y="168" font-family="{FONT_MONO}" font-size="11.5" fill="#A6A29B">WindowXMLDialog Poster Card · Cooldown Active</text>
        <rect x="116" y="184" width="96" height="26" rx="13" fill="#FF6A3D"/>
        <text x="164" y="201" text-anchor="middle" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="#0A0A0A">Play Now</text>
        <rect x="220" y="184" width="96" height="26" rx="13" fill="#242321"/>
        <text x="268" y="201" text-anchor="middle" font-family="{FONT_SANS}" font-size="11.5" fill="#F2F0EC">Spin Again</text>
        <rect x="324" y="184" width="96" height="26" rx="13" fill="#242321"/>
        <text x="372" y="201" text-anchor="middle" font-family="{FONT_SANS}" font-size="11.5" fill="#A6A29B">Exclude</text>
        ''',
    )

    cards["quickbackup.svg"] = _card_shell(
        "SHA-256 BACKUP",
        "Quick Settings Backup",
        "Keymaps · Sources · Afterglow Snapshot · SMB/NFS",
        f'''
        <rect x="28" y="116" width="504" height="108" rx="12" fill="#1A1918" stroke="#2E2C29"/>
        <text x="46" y="144" font-family="{FONT_MONO}" font-size="12.5" fill="#F2F0EC">afterglow-snapshot-20261218.zip</text>
        <text x="46" y="166" font-family="{FONT_MONO}" font-size="11.5" fill="#A6A29B">✓ skin.afterglow  ✓ keymaps  ✓ sources  ✗ Thumbnails/</text>
        <rect x="46" y="182" width="176" height="26" rx="13" fill="#FF6A3D" fill-opacity="0.18" stroke="#FF6A3D" stroke-width="1"/>
        <text x="134" y="199" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="#FF6A3D">SHA-256 VERIFIED · SAFE</text>
        <rect x="234" y="182" width="160" height="26" rx="13" fill="#242321"/>
        <text x="314" y="199" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" fill="#F2F0EC">MISSING ADD-ON CHECK</text>
        ''',
    )

    cards["autosubaudio.svg"] = _card_shell(
        "AUTO TRACKS",
        "Per-Show Audio &amp; Subs",
        "Multi-Channel Audio · SDH Toggle · Context Menu",
        f'''
        <rect x="28" y="116" width="244" height="108" rx="12" fill="#1A1918" stroke="#2E2C29"/>
        <text x="44" y="142" font-family="{FONT_SANS}" font-size="14" font-weight="700" fill="#F2F0EC">Frieren · Anime</text>
        <text x="44" y="166" font-family="{FONT_MONO}" font-size="11.5" fill="#FF6A3D">AUDIO  JPN 5.1 (6ch)</text>
        <text x="44" y="186" font-family="{FONT_MONO}" font-size="11.5" fill="#F2F0EC">SUBS   ENG Full</text>
        <text x="44" y="206" font-family="{FONT_MONO}" font-size="10.5" fill="#7F7B74">Auto-learned on switch</text>
        <rect x="288" y="116" width="244" height="108" rx="12" fill="#1A1918" stroke="#2E2C29"/>
        <text x="304" y="142" font-family="{FONT_SANS}" font-size="14" font-weight="700" fill="#F2F0EC">Andor · Sci-Fi</text>
        <text x="304" y="166" font-family="{FONT_MONO}" font-size="11.5" fill="#FF6A3D">AUDIO  ENG Atmos</text>
        <text x="304" y="186" font-family="{FONT_MONO}" font-size="11.5" fill="#F2F0EC">SUBS   ENG Forced Only</text>
        <text x="304" y="206" font-family="{FONT_MONO}" font-size="10.5" fill="#7F7B74">JSON export / import</text>
        ''',
    )

    cards["introskipper.svg"] = _card_shell(
        "SMART SKIPPER",
        "Intro &amp; Credits Skipper",
        "EDL · MKV Chapters XML · +85s Rules · Binge Guard",
        f'''
        <rect x="28" y="116" width="504" height="108" rx="12" fill="#1A1918" stroke="#2E2C29"/>
        <rect x="46" y="134" width="468" height="10" rx="5" fill="#242321"/>
        <rect x="64" y="134" width="96" height="10" rx="5" fill="#FF6A3D"/>
        <text x="46" y="166" font-family="{FONT_MONO}" font-size="12" fill="#F2F0EC">00:18 → 01:43  Opening Theme Detected (.chapters.xml)</text>
        <rect x="46" y="182" width="144" height="26" rx="13" fill="#FF6A3D"/>
        <text x="118" y="199" text-anchor="middle" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="#0A0A0A">Skip Intro (+85s)</text>
        <rect x="202" y="182" width="176" height="26" rx="13" fill="#242321"/>
        <text x="290" y="199" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" fill="#A6A29B">BINGE GUARD: 4 EPS</text>
        ''',
    )

    cards["webhookbridge.svg"] = _card_shell(
        "HOME &amp; PHONE",
        "Webhook &amp; LAN Bridge",
        "Home Assistant · Discord · PIN-Protected Phone Remote",
        f'''
        <rect x="28" y="116" width="244" height="108" rx="12" fill="#1A1918" stroke="#2E2C29"/>
        <text x="44" y="142" font-family="{FONT_SANS}" font-size="14" font-weight="700" fill="#F2F0EC">Outbound Webhooks</text>
        <text x="44" y="166" font-family="{FONT_MONO}" font-size="11.5" fill="#FF6A3D">onPlay  → Lights 15%</text>
        <text x="44" y="186" font-family="{FONT_MONO}" font-size="11.5" fill="#F2F0EC">onPause → Lights 55%</text>
        <text x="44" y="206" font-family="{FONT_MONO}" font-size="10.5" fill="#7F7B74">HA / Discord / Ntfy JSON</text>
        <rect x="288" y="116" width="244" height="108" rx="12" fill="#1A1918" stroke="#2E2C29"/>
        <text x="304" y="142" font-family="{FONT_SANS}" font-size="14" font-weight="700" fill="#F2F0EC">LAN Phone Remote</text>
        <text x="304" y="166" font-family="{FONT_MONO}" font-size="11.5" fill="#FF6A3D">http://kodi:8765/</text>
        <text x="304" y="186" font-family="{FONT_MONO}" font-size="11.5" fill="#F2F0EC">POST /play · /notify</text>
        <text x="304" y="206" font-family="{FONT_MONO}" font-size="10.5" fill="#7F7B74">PIN-protected LAN UI</text>
        ''',
    )

    cards["keymapdoctor.svg"] = _card_shell(
        "REMOTE &amp; LOGS",
        "Keymap Studio &amp; Log Doctor",
        "One-Click TV Remote Maps · Secret-Scrubbing Log Scan",
        f'''
        <rect x="28" y="116" width="244" height="108" rx="12" fill="#1A1918" stroke="#2E2C29"/>
        <text x="44" y="142" font-family="{FONT_SANS}" font-size="14" font-weight="700" fill="#F2F0EC">Remote Presets</text>
        <text x="44" y="166" font-family="{FONT_MONO}" font-size="11" fill="#FF6A3D">RED  → What to Watch</text>
        <text x="44" y="186" font-family="{FONT_MONO}" font-size="11" fill="#F2F0EC">BACK → Stop Video</text>
        <text x="44" y="206" font-family="{FONT_MONO}" font-size="10.5" fill="#7F7B74">Live Action(reloadkeymaps)</text>
        <rect x="288" y="116" width="244" height="108" rx="12" fill="#1A1918" stroke="#2E2C29"/>
        <text x="304" y="142" font-family="{FONT_SANS}" font-size="14" font-weight="700" fill="#F2F0EC">Log Doctor</text>
        <text x="304" y="166" font-family="{FONT_MONO}" font-size="11" fill="#FF6A3D">smb://&lt;redacted&gt;@nas</text>
        <text x="304" y="186" font-family="{FONT_MONO}" font-size="11" fill="#F2F0EC">Python · Net · DB count</text>
        <text x="304" y="206" font-family="{FONT_MONO}" font-size="10.5" fill="#7F7B74">Safe shareable report</text>
        ''',
    )

    cards["netcachetuner.svg"] = _card_shell(
        "SPEED &amp; RAM",
        "Network &amp; Cache Tuner",
        "HTTP + NAS Benchmark · Jitter · Kodi 21 &amp; 19/20",
        f'''
        <rect x="28" y="116" width="504" height="108" rx="12" fill="#1A1918" stroke="#2E2C29"/>
        <text x="46" y="146" font-family="{FONT_MONO}" font-size="22" font-weight="700" fill="#FF6A3D">184.2 Mbps</text>
        <text x="196" y="145" font-family="{FONT_MONO}" font-size="12" fill="#A6A29B">Jitter 4.2%  ·  NAS SMB Share</text>
        <rect x="46" y="164" width="468" height="8" rx="4" fill="#242321"/>
        <rect x="46" y="164" width="380" height="8" rx="4" fill="#FF6A3D"/>
        <text x="46" y="198" font-family="{FONT_MONO}" font-size="11.5" fill="#F2F0EC">memorysize: 256 MB  ·  readfactor: 6.0  ·  chunk: 128 KB</text>
        ''',
    )

    cards["kodicleaner.svg"] = _card_shell(
        "MAINTENANCE",
        "Storage &amp; Thumbnail Cleaner",
        "Packages · Temp · Caches · Read-Only Textures13.db",
        f'''
        <rect x="28" y="116" width="504" height="108" rx="12" fill="#1A1918" stroke="#2E2C29"/>
        <text x="46" y="144" font-family="{FONT_MONO}" font-size="12" fill="#A6A29B">Packages: 142 MB   ·   Temp: 38 MB   ·   Orphans: 412 MB</text>
        <rect x="46" y="160" width="468" height="10" rx="5" fill="#242321"/>
        <rect x="46" y="160" width="110" height="10" rx="5" fill="#FFCF8A"/>
        <rect x="160" y="160" width="210" height="10" rx="5" fill="#FF6A3D"/>
        <text x="46" y="198" font-family="{FONT_SANS}" font-size="14" font-weight="700" fill="#F2F0EC">592 MB safe to reclaim  <tspan fill="#A6A29B" font-weight="400">(active logs protected)</tspan></text>
        ''',
    )

    cards["publicfeeds.svg"] = _card_shell(
        "OPEN MEDIA",
        "Public Feeds &amp; Archive",
        "Internet Archive · NASA · Docs · Radio · OPML",
        f'''
        <rect x="28" y="116" width="156" height="108" rx="12" fill="#1A1918" stroke="#FF6A3D" stroke-opacity="0.6"/>
        <text x="42" y="144" font-family="{FONT_SANS}" font-size="13.5" font-weight="700" fill="#F2F0EC">Classic Movies</text>
        <text x="42" y="166" font-family="{FONT_MONO}" font-size="11" fill="#FF6A3D">ARCHIVE · MP4</text>
        <text x="42" y="202" font-family="{FONT_MONO}" font-size="10.5" fill="#A6A29B">Poster Wall Ready</text>

        <rect x="196" y="116" width="160" height="108" rx="12" fill="#1A1918" stroke="#2E2C29"/>
        <text x="210" y="144" font-family="{FONT_SANS}" font-size="13.5" font-weight="700" fill="#F2F0EC">NASA &amp; TWiT HD</text>
        <text x="210" y="166" font-family="{FONT_MONO}" font-size="11" fill="#A6A29B">VIDEO RSS / ATOM</text>
        <text x="210" y="202" font-family="{FONT_MONO}" font-size="10.5" fill="#A6A29B">15m Disk Cache</text>

        <rect x="368" y="116" width="164" height="108" rx="12" fill="#1A1918" stroke="#2E2C29"/>
        <text x="382" y="144" font-family="{FONT_SANS}" font-size="13.5" font-weight="700" fill="#F2F0EC">Watchlist &amp; OPML</text>
        <text x="382" y="166" font-family="{FONT_MONO}" font-size="11" fill="#A6A29B">IMPORT / EXPORT</text>
        <text x="382" y="202" font-family="{FONT_MONO}" font-size="10.5" fill="#A6A29B">Concerts &amp; Radio</text>
        ''',
    )

    cards["fastbrowser.svg"] = _card_shell(
        "IN-KODI WEB",
        "Fast Web &amp; Video Browser",
        "Google CSE / DDG / SearXNG · HLS Quality · Reader",
        f'''
        <rect x="28" y="116" width="504" height="108" rx="12" fill="#1A1918" stroke="#2E2C29"/>
        <rect x="44" y="130" width="472" height="28" rx="8" fill="#0A0A0A" stroke="#2F2D2A"/>
        <text x="58" y="148" font-family="{FONT_MONO}" font-size="11.5" fill="#A6A29B">https://studio.blender.org/films/</text>
        <rect x="44" y="170" width="144" height="34" rx="8" fill="#FF6A3D"/>
        <text x="116" y="191" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="#0A0A0A">STREAM · HLS 1080p</text>
        <rect x="200" y="170" width="152" height="34" rx="8" fill="#242321"/>
        <text x="276" y="191" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" fill="#F2F0EC">QUEUE ALL CLIPS</text>
        <rect x="364" y="170" width="152" height="34" rx="8" fill="#242321"/>
        <text x="440" y="191" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" fill="#A6A29B">READER VIEW</text>
        ''',
    )

    cards["koditoolbox.svg"] = _card_shell(
        "CONTROL CENTER",
        "Kodi Toolbox Hub",
        "Afterglow Installer · 5 Bundles · Launcher · Health",
        f'''
        <rect x="28" y="116" width="504" height="108" rx="12" fill="#1A1918" stroke="#2E2C29"/>
        <rect x="44" y="132" width="156" height="32" rx="10" fill="#FF6A3D"/>
        <text x="122" y="152" text-anchor="middle" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="#0A0A0A">Install Afterglow</text>
        <rect x="210" y="132" width="148" height="32" rx="10" fill="#242321"/>
        <text x="284" y="152" text-anchor="middle" font-family="{FONT_SANS}" font-size="11.5" fill="#F2F0EC">Bundle Profiles</text>
        <rect x="368" y="132" width="148" height="32" rx="10" fill="#242321"/>
        <text x="442" y="152" text-anchor="middle" font-family="{FONT_SANS}" font-size="11.5" fill="#A6A29B">Health Report</text>
        <text x="44" y="196" font-family="{FONT_MONO}" font-size="11.5" fill="#A6A29B">WindowXMLDialog · 13 Add-ons · repository.afterglow Ready</text>
        ''',
    )

    cards["afterglow-repo.svg"] = _card_shell(
        "BUNDLED REPO",
        "Afterglow Repository",
        "Official repository.afterglow v1.0.0 (GPL-3.0)",
        f'''
        <rect x="28" y="116" width="504" height="108" rx="12" fill="#1A1918" stroke="#FF6A3D" stroke-opacity="0.55"/>
        <text x="46" y="148" font-family="{FONT_SANS}" font-size="16" font-weight="700" fill="#F2F0EC">skin.afterglow  ·  screensaver  ·  sounds  ·  icons</text>
        <text x="46" y="172" font-family="{FONT_MONO}" font-size="11.5" fill="#FF6A3D">Nexus 20.x &amp; Omega 21+ Multi-Dir Upstream</text>
        <text x="46" y="198" font-family="{FONT_MONO}" font-size="11" fill="#A6A29B">Install via File Manager, Repo Browser, or Toolbox Hub</text>
        ''',
    )

    cards["librarydoctor.svg"] = _card_shell(
        "NAS-SAFE GUARD",
        "Library &amp; Artwork Doctor",
        "Offline Share Guard · Duplicates · Poster Check",
        f'''
        <rect x="28" y="116" width="504" height="108" rx="12" fill="#1A1918" stroke="#2E2C29"/>
        <rect x="44" y="132" width="150" height="74" rx="10" fill="#242321" stroke="#FF6A3D" stroke-opacity="0.6"/>
        <text x="58" y="158" font-family="{FONT_MONO}" font-size="11" fill="#FF6A3D">SHARE GUARD</text>
        <text x="58" y="182" font-family="{FONT_SANS}" font-size="14" font-weight="700" fill="#F2F0EC">Clean Blocked</text>
        <rect x="206" y="132" width="150" height="74" rx="10" fill="#242321"/>
        <text x="220" y="158" font-family="{FONT_MONO}" font-size="11" fill="#A6A29B">DUPLICATES</text>
        <text x="220" y="182" font-family="{FONT_SANS}" font-size="14" font-weight="700" fill="#F2F0EC">IMDB / SxxExx</text>
        <rect x="368" y="132" width="148" height="74" rx="10" fill="#242321"/>
        <text x="382" y="158" font-family="{FONT_MONO}" font-size="11" fill="#A6A29B">POSTER WALL</text>
        <text x="382" y="182" font-family="{FONT_SANS}" font-size="14" font-weight="700" fill="#F2F0EC">Art Audit</text>
        ''',
    )

    cards["subtitlesync.svg"] = _card_shell(
        "SUBTITLE TOOLS",
        "Subtitle Sync &amp; Cleaner",
        "Timing Shift · FPS Drift · CP1250→UTF-8 · .bak",
        f'''
        <rect x="28" y="116" width="504" height="108" rx="12" fill="#1A1918" stroke="#2E2C29"/>
        <rect x="44" y="134" width="112" height="32" rx="16" fill="#FF6A3D"/>
        <text x="100" y="154" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="#0A0A0A">±1000 ms</text>
        <rect x="166" y="134" width="166" height="32" rx="16" fill="#242321"/>
        <text x="249" y="154" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" fill="#F2F0EC">23.976 ↔ 25 FPS</text>
        <rect x="342" y="134" width="174" height="32" rx="16" fill="#242321"/>
        <text x="429" y="154" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" fill="#A6A29B">CP1250 → UTF-8</text>
        <text x="44" y="198" font-family="{FONT_MONO}" font-size="11.5" fill="#A6A29B">Strips watermark ads &amp; optional [SDH] · Keeps .bak copy</text>
        ''',
    )

    return cards


def _tv_frame(topbar_title: str, topbar_sub: str, inner_svg: str) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" width="1280" height="720" role="img" aria-label="{html.escape(topbar_title)}">
  <defs>
    <radialGradient id="tvglow" cx="82%" cy="18%" r="58%">
      <stop offset="0%" stop-color="#FF6A3D" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#0A0A0A" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="tvclip"><rect width="1280" height="720" rx="18"/></clipPath>
  </defs>
  <g clip-path="url(#tvclip)">
    <rect width="1280" height="720" fill="#0A0A0A"/>
    <rect width="1280" height="720" fill="url(#tvglow)"/>
    <text x="64" y="64" font-family="{FONT_SANS}" font-size="28" font-weight="800" fill="#F2F0EC">{html.escape(topbar_title)}</text>
    <text x="64" y="90" font-family="{FONT_MONO}" font-size="13" fill="#7F7B74">{html.escape(topbar_sub)}</text>
    <text x="1216" y="64" text-anchor="end" font-family="{FONT_MONO}" font-size="18" fill="#A6A29B">20:42</text>
    {inner_svg}
  </g>
</svg>
'''


def build_tv_screens() -> dict:
    screens = {}

    # 1. Kodi Toolbox Hub & Afterglow Installer
    hub_tiles = ""
    tile_names = [
        ("Toolbox Hub", "v3.0.0", True),
        ("Afterglow Repo", "v1.0.0", False),
        ("Library Doctor", "v3.0.0", False),
        ("Subtitle Sync", "v3.0.0", False),
        ("What to Watch", "v3.0.0", False),
        ("Quick Backup", "v3.0.0", False),
    ]
    for idx, (lbl, ver, focused) in enumerate(tile_names):
        x = 64 + idx * 194
        stroke = "#F2F0EC" if focused else "#2A2826"
        sw = "3" if focused else "1.5"
        bg = "#1F1E1C" if focused else "#141413"
        dot_c = "#FF6A3D" if focused else "#A6A29B"
        hub_tiles += f'''
        <rect x="{x}" y="388" width="174" height="174" rx="16" fill="{bg}" stroke="{stroke}" stroke-width="{sw}"/>
        <rect x="{x+22}" y="390" width="54" height="4" rx="2" fill="{dot_c}"/>
        <circle cx="{x+87}" cy="472" r="34" fill="#0A0A0A" stroke="{dot_c}" stroke-width="3"/>
        <text x="{x}" y="590" font-family="{FONT_SANS}" font-size="15" font-weight="700" fill="#F2F0EC">{html.escape(lbl)}</text>
        <text x="{x}" y="612" font-family="{FONT_MONO}" font-size="12" fill="#7F7B74">{ver}</text>
        '''
    screens["screen-hub.svg"] = _tv_frame(
        "Kodi Toolbox Hub",
        "Afterglow Installer · 13 Add-ons · Kodi Toolbox Repository v3.0.0",
        f'''
        <circle cx="70" cy="146" r="6" fill="#FF6A3D"/>
        <text x="88" y="151" font-family="{FONT_MONO}" font-size="13" fill="#A6A29B">CONTROL CENTER  ·  KODI TOOLBOX V3.0.0</text>
        <text x="64" y="210" font-family="{FONT_SANS}" font-size="48" font-weight="800" fill="#F2F0EC">Kodi Toolbox Hub &amp; Afterglow</text>
        <text x="64" y="244" font-family="{FONT_MONO}" font-size="14" fill="#7F7B74">BMKoscak · v3.0.0 · 1-Click Afterglow Repository + Skin Setup</text>
        <text x="64" y="282" font-family="{FONT_SANS}" font-size="17" fill="#CFCBC4">Install repository.afterglow, deploy 5 curated bundles, or inspect system health in one view.</text>
        <rect x="64" y="316" width="188" height="36" rx="14" fill="#FF6A3D"/>
        <text x="158" y="339" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="#0A0A0A">Install Afterglow Repo</text>
        <rect x="264" y="316" width="164" height="36" rx="14" fill="#1C1B1A"/>
        <text x="346" y="339" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" fill="#F2F0EC">Curated Bundles (5)</text>
        {hub_tiles}
        ''',
    )

    # 2. What to Watch Custom Spotlight Card
    screens["screen-spotlight.svg"] = _tv_frame(
        "What to Watch",
        "Custom Late Show WindowXMLDialog · 1080i Overlay",
        f'''
        <rect x="170" y="130" width="940" height="510" rx="22" fill="#141413" stroke="#2D2B28" stroke-width="2"/>
        <rect x="210" y="130" width="130" height="5" rx="2" fill="#FF6A3D"/>
        <rect x="210" y="170" width="270" height="405" rx="14" fill="#1E1D1B" stroke="#363330"/>
        <circle cx="345" cy="360" r="46" fill="#0A0A0A" stroke="#FF6A3D" stroke-width="3"/>
        <polygon points="333,340 333,380 368,360" fill="#F2F0EC"/>
        <text x="516" y="196" font-family="{FONT_MONO}" font-size="13" fill="#FF6A3D">WHAT TO WATCH · TONIGHT'S PICK</text>
        <text x="516" y="256" font-family="{FONT_SANS}" font-size="40" font-weight="800" fill="#F2F0EC">Blade Runner (1982)</text>
        <rect x="516" y="278" width="92" height="28" rx="14" fill="#FF6A3D"/>
        <text x="562" y="297" text-anchor="middle" font-family="{FONT_MONO}" font-size="13" font-weight="700" fill="#0A0A0A">★ 8.1</text>
        <text x="624" y="297" font-family="{FONT_MONO}" font-size="15" fill="#A6A29B">117 min  ·  Sci-Fi, Thriller  ·  Unwatched</text>
        <text x="516" y="352" font-family="{FONT_SANS}" font-size="18" fill="#CFCBC4">A blade runner must pursue and terminate four replicants</text>
        <text x="516" y="380" font-family="{FONT_SANS}" font-size="18" fill="#CFCBC4">who stole a ship in space and have returned to Earth to</text>
        <text x="516" y="408" font-family="{FONT_SANS}" font-size="18" fill="#CFCBC4">find their creator in futuristic Los Angeles.</text>
        <rect x="516" y="514" width="136" height="52" rx="26" fill="#FF6A3D"/>
        <text x="584" y="546" text-anchor="middle" font-family="{FONT_SANS}" font-size="15" font-weight="700" fill="#0A0A0A">Play Now</text>
        <rect x="664" y="514" width="136" height="52" rx="26" fill="#242321"/>
        <text x="732" y="546" text-anchor="middle" font-family="{FONT_SANS}" font-size="15" fill="#F2F0EC">Spin Again</text>
        <rect x="812" y="514" width="128" height="52" rx="26" fill="#242321"/>
        <text x="876" y="546" text-anchor="middle" font-family="{FONT_SANS}" font-size="15" fill="#A6A29B">Exclude</text>
        <rect x="952" y="514" width="120" height="52" rx="26" fill="#242321"/>
        <text x="1012" y="546" text-anchor="middle" font-family="{FONT_SANS}" font-size="15" fill="#7F7B74">Cancel</text>
        ''',
    )

    # 3. Network & Cache Tuner
    screens["screen-tuner.svg"] = _tv_frame(
        "Network &amp; Cache Tuner",
        "Kodi 21+ Settings API · Jitter &amp; RAM Safe Budget",
        f'''
        <rect x="150" y="146" width="980" height="476" rx="22" fill="#141413" stroke="#2D2B28" stroke-width="2"/>
        <rect x="190" y="146" width="120" height="5" rx="2" fill="#FF6A3D"/>
        <text x="200" y="210" font-family="{FONT_MONO}" font-size="14" fill="#A6A29B">NAS SMB SHARE BENCHMARK  ·  SOURCES.XML</text>
        <text x="200" y="286" font-family="{FONT_MONO}" font-size="68" font-weight="700" fill="#FF6A3D">184.2 Mbps</text>
        <text x="640" y="266" font-family="{FONT_MONO}" font-size="16" fill="#F2F0EC">Peak: 196.4 Mbps  ·  Min: 172.0 Mbps</text>
        <text x="640" y="294" font-family="{FONT_MONO}" font-size="16" fill="#A6A29B">Jitter: 4.2%  ·  Tier: 4K HDR Remux Ready</text>
        <rect x="200" y="328" width="880" height="14" rx="7" fill="#242321"/>
        <rect x="200" y="328" width="730" height="14" rx="7" fill="#FF6A3D"/>
        <rect x="200" y="376" width="278" height="128" rx="14" fill="#1A1918" stroke="#2E2C29"/>
        <text x="224" y="416" font-family="{FONT_MONO}" font-size="12" fill="#7F7B74">MEMORYSIZE</text>
        <text x="224" y="466" font-family="{FONT_MONO}" font-size="34" font-weight="700" fill="#F2F0EC">256 MB</text>
        <rect x="500" y="376" width="278" height="128" rx="14" fill="#1A1918" stroke="#2E2C29"/>
        <text x="524" y="416" font-family="{FONT_MONO}" font-size="12" fill="#7F7B74">READFACTOR</text>
        <text x="524" y="466" font-family="{FONT_MONO}" font-size="34" font-weight="700" fill="#FF6A3D">6.0×</text>
        <rect x="800" y="376" width="280" height="128" rx="14" fill="#1A1918" stroke="#2E2C29"/>
        <text x="824" y="416" font-family="{FONT_MONO}" font-size="12" fill="#7F7B74">BUFFERMODE</text>
        <text x="824" y="466" font-family="{FONT_MONO}" font-size="34" font-weight="700" fill="#F2F0EC">ALL (1)</text>
        <rect x="200" y="534" width="248" height="50" rx="25" fill="#FF6A3D"/>
        <text x="324" y="565" text-anchor="middle" font-family="{FONT_SANS}" font-size="15" font-weight="700" fill="#0A0A0A">Apply to Kodi 21+</text>
        ''',
    )

    # 4. Fast In-Kodi Web & Video Browser
    screens["screen-browser.svg"] = _tv_frame(
        "Fast Web &amp; Video Browser",
        "https://studio.blender.org/films/ · Extracted 100% Inside Kodi",
        f'''
        <rect x="64" y="138" width="1152" height="54" rx="14" fill="#141413" stroke="#2E2C29"/>
        <text x="90" y="171" font-family="{FONT_MONO}" font-size="15" fill="#A6A29B">URL  https://studio.blender.org/films/   ·   HLS + MP4 + READER READY</text>
        <rect x="64" y="216" width="730" height="64" rx="14" fill="#FF6A3D"/>
        <text x="92" y="255" font-family="{FONT_SANS}" font-size="19" font-weight="700" fill="#0A0A0A">Play HLS Stream (Adaptive 1080p)</text>
        <text x="766" y="255" text-anchor="end" font-family="{FONT_MONO}" font-size="13" font-weight="700" fill="#0A0A0A">STREAM · HLS</text>
        <rect x="64" y="294" width="730" height="64" rx="14" fill="#141413" stroke="#2E2C29"/>
        <text x="92" y="333" font-family="{FONT_SANS}" font-size="18" fill="#F2F0EC">Queue All 6 Streams on This Page</text>
        <text x="766" y="333" text-anchor="end" font-family="{FONT_MONO}" font-size="13" fill="#A6A29B">PLAYLIST</text>
        <rect x="64" y="372" width="730" height="64" rx="14" fill="#141413" stroke="#2E2C29"/>
        <text x="92" y="411" font-family="{FONT_SANS}" font-size="18" fill="#F2F0EC">Reader View: Blender Studio Open Movies</text>
        <text x="766" y="411" text-anchor="end" font-family="{FONT_MONO}" font-size="13" fill="#A6A29B">READER</text>
        <rect x="64" y="450" width="730" height="64" rx="14" fill="#141413" stroke="#2E2C29"/>
        <text x="92" y="489" font-family="{FONT_SANS}" font-size="18" fill="#F2F0EC">Big Buck Bunny (Archive.org MP4)</text>
        <text x="766" y="489" text-anchor="end" font-family="{FONT_MONO}" font-size="13" fill="#A6A29B">ARCHIVE</text>
        <rect x="826" y="216" width="390" height="390" rx="18" fill="#141413" stroke="#2E2C29"/>
        <text x="854" y="262" font-family="{FONT_MONO}" font-size="13" fill="#FF6A3D">HLS QUALITY PICKER</text>
        <text x="854" y="310" font-family="{FONT_MONO}" font-size="16" fill="#F2F0EC">● 1080p (4.5 Mbps)</text>
        <text x="854" y="346" font-family="{FONT_MONO}" font-size="16" fill="#A6A29B">○ 720p (2.2 Mbps)</text>
        <text x="854" y="382" font-family="{FONT_MONO}" font-size="16" fill="#7F7B74">○ 480p (0.9 Mbps)</text>
        <text x="854" y="450" font-family="{FONT_SANS}" font-size="15" fill="#A6A29B">Runs 100% in Kodi on Raspberry Pi</text>
        <text x="854" y="476" font-family="{FONT_SANS}" font-size="15" fill="#A6A29B">and LibreELEC—zero external browser</text>
        <text x="854" y="502" font-family="{FONT_SANS}" font-size="15" fill="#A6A29B">required for open MP4/HLS streams.</text>
        ''',
    )

    return screens


def generate_social_preview_png(path: str) -> None:
    """Generate a crisp 1280x640 RGB OpenGraph social-preview.png with 10 Late Show tiles."""
    w, h = 1280, 640
    stride = w * 3
    row_stride = stride + 1
    out = bytearray(row_stride * h)
    accent = (255, 106, 61)
    ivory = (242, 240, 236)
    muted = (166, 162, 155)
    card_bg = (22, 22, 21)

    cx, cy = int(w * 0.80), int(h * 0.30)
    max_r = 520.0
    for y in range(h):
        row_off = y * row_stride
        out[row_off] = 0
        out[row_off + 1 : row_off + 1 + stride] = b"\x0a\x0a\x0a" * w

        dy = y - cy
        if abs(dy) < max_r:
            dy2 = dy * dy
            max_dx = int(math.sqrt(max_r * max_r - dy2))
            for x in range(max(0, cx - max_dx), min(w - 1, cx + max_dx) + 1):
                dist = math.sqrt((x - cx) ** 2 + dy2)
                t = 1.0 - dist / max_r
                if t > 0.0:
                    alpha = (t * t) * 0.25
                    idx = row_off + 1 + x * 3
                    inv = 1.0 - alpha
                    out[idx] = int(out[idx] * inv + accent[0] * alpha)
                    out[idx + 1] = int(out[idx + 1] * inv + accent[1] * alpha)
                    out[idx + 2] = int(out[idx + 2] * inv + accent[2] * alpha)

        if 48 <= y <= 54:
            for x in range(88, 280):
                idx = row_off + 1 + x * 3
                out[idx : idx + 3] = bytes(accent)

        # Ten stylized addon badge tiles along bottom (2 rows of 5)
        if 418 <= y <= 486 or 502 <= y <= 570:
            row_idx = 0 if y <= 486 else 1
            y_top = 418 if row_idx == 0 else 502
            y_bot = 486 if row_idx == 0 else 570
            for i in range(5):
                x0 = 88 + i * 226
                x1 = x0 + 206
                is_hi = (row_idx == 0 and i == 0)
                col = accent if is_hi else card_bg
                border = accent if is_hi else (52, 50, 47)
                for x in range(x0, x1):
                    idx = row_off + 1 + x * 3
                    if y in (y_top, y_top + 1, y_bot - 1, y_bot) or x in (x0, x0 + 1, x1 - 2, x1 - 1):
                        out[idx : idx + 3] = bytes(border)
                    else:
                        out[idx : idx + 3] = bytes(col)

        if abs(dy) <= 155:
            for x in range(cx - 155, cx + 156):
                if 0 <= x < w:
                    r = math.hypot(x - cx, dy)
                    if 138 <= r <= 146 or 42 <= r <= 48:
                        idx = row_off + 1 + x * 3
                        out[idx : idx + 3] = bytes(accent if r < 60 else ivory)
                    elif r < 14:
                        idx = row_off + 1 + x * 3
                        out[idx : idx + 3] = bytes(muted)

    os.makedirs(os.path.dirname(path), exist_ok=True)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(out), level=6)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + struct.pack(">I", len(ihdr)) + b"IHDR" + ihdr + struct.pack(">I", zlib.crc32(b"IHDR" + ihdr) & 0xFFFFFFFF)
        + struct.pack(">I", len(idat)) + b"IDAT" + idat + struct.pack(">I", zlib.crc32(b"IDAT" + idat) & 0xFFFFFFFF)
        + struct.pack(">I", 0) + b"IEND" + struct.pack(">I", zlib.crc32(b"IEND") & 0xFFFFFFFF)
    )
    with open(path, "wb") as f:
        f.write(png)


def generate_all(if_missing: bool = False) -> list:
    generated = []

    banner_path = os.path.join(DOCS_DIR, "banner.svg")
    if not if_missing or not os.path.exists(banner_path):
        _write_text(banner_path, build_banner_svg())
        generated.append(banner_path)

    for fname, num, title in SECTION_HEADERS:
        p = os.path.join(DOCS_DIR, fname)
        if not if_missing or not os.path.exists(p):
            _write_text(p, build_section_header_svg(num, title))
            generated.append(p)

    for fname, content in build_cards().items():
        p = os.path.join(CARDS_DIR, fname)
        if not if_missing or not os.path.exists(p):
            _write_text(p, content)
            generated.append(p)

    for fname, content in build_tv_screens().items():
        p = os.path.join(SCREENS_DIR, fname)
        if not if_missing or not os.path.exists(p):
            _write_text(p, content)
            generated.append(p)

    social_path = os.path.join(DOCS_DIR, "social-preview.png")
    if not if_missing or not os.path.exists(social_path):
        generate_social_preview_png(social_path)
        generated.append(social_path)

    return generated


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Late Show SVG docs assets, TV screens, & social-preview.png.")
    parser.add_argument("--if-missing", action="store_true", help="Only write missing files.")
    args = parser.parse_args()
    written = generate_all(if_missing=args.if_missing)
    print(f"Generated {len(written)} docs assets.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
