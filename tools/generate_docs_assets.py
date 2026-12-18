#!/usr/bin/env python3
"""Generate Late Show SVG banners, notched section headers, addon UI cards, and social-preview.png.

Pure Python 3 stdlib only (os, html, math, struct, zlib, argparse, xml.etree.ElementTree).
All SVGs are GitHub-safe (CSS @keyframes only, no external @import or <script>).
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

FONT_SANS = "'Inter Tight', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

SECTION_HEADERS = [
    ("h-why.svg", "01", "Why Kodi Toolbox"),
    ("h-addons.svg", "02", "The Seven Add-ons"),
    ("h-afterglow.svg", "03", "Tailored for Afterglow"),
    ("h-install.svg", "04", "Install in 60 Seconds"),
    ("h-reference.svg", "05", "Add-on Deep Dive"),
    ("h-build.svg", "06", "Architecture & Self-Hosting"),
    ("h-faq.svg", "07", "Frequently Asked Questions"),
    ("h-license.svg", "08", "License & Credits"),
]


def _write_text(path: str, content: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # Validate XML strictly before writing
    ET.fromstring(content.encode("utf-8"))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def build_banner_svg() -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 420" width="1280" height="420" role="img" aria-label="kodi toolbox — 7 fast, zero-bloat Kodi add-ons tailored for Afterglow">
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
    <!-- Subtle grid rules -->
    <line x1="72" y1="360" x2="1208" y2="360" stroke="#FFFFFF" stroke-opacity="0.08" stroke-width="1"/>
    <line x1="72" y1="0" x2="72" y2="420" stroke="#FFFFFF" stroke-opacity="0.04" stroke-width="1"/>
    <!-- Top Late Show accent bar -->
    <rect x="72" y="0" width="150" height="5" rx="2" fill="url(#accentGrad)"/>

    <!-- Right-side cinema reel + modular deck -->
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

    <!-- Animated equalizer bars beside reel -->
    <g transform="translate(768 0)">
      <rect class="b1" x="0" y="232" width="8" height="46" rx="4" fill="#FF6A3D"/>
      <rect class="b2" x="14" y="218" width="8" height="60" rx="4" fill="#F2F0EC" fill-opacity="0.85"/>
      <rect class="b3" x="28" y="242" width="8" height="36" rx="4" fill="#FF6A3D" fill-opacity="0.7"/>
      <rect class="b1" x="42" y="226" width="8" height="52" rx="4" fill="#A6A29B"/>
    </g>

    <!-- Notched Ticket Pill -->
    <g transform="translate(72 52)">
      <path d="M0 0 H352 V11 A6 6 0 0 0 352 23 V34 H0 V23 A6 6 0 0 0 0 11 Z" fill="#1A1918" stroke="#2D2B28" stroke-width="1"/>
      <circle cx="20" cy="17" r="4.5" fill="#FF6A3D"/>
      <text x="34" y="21.5" font-family="{FONT_MONO}" font-size="12.5" font-weight="600" fill="#F2F0EC" letter-spacing="1.2">KODI 19-22 · 7 ADD-ONS · V1.1.0</text>
    </g>

    <!-- Hero Title -->
    <text x="72" y="188" font-family="{FONT_SANS}" font-size="78" font-weight="800" fill="#F2F0EC" letter-spacing="-2.5">kodi toolbox<tspan class="dot" fill="#FF6A3D">.</tspan></text>

    <!-- Subtitle -->
    <text x="74" y="238" font-family="{FONT_SANS}" font-size="23" font-weight="500" fill="#A6A29B">Fast, zero-bloat add-ons for Kodi, LibreELEC &amp; Afterglow.</text>
    <text x="74" y="272" font-family="{FONT_SANS}" font-size="17" font-weight="400" fill="#7F7B74">Randomizer · SHA-256 Backup · Auto Audio/Sub · Cache Tuner · Storage Cleaner · Public Feeds · Web Browser</text>

    <!-- Bottom Mono Status Bar -->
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
  <rect x="28" y="22" width="136" height="24" rx="12" fill="#1F1E1C" stroke="#33312E" stroke-width="1"/>
  <circle cx="44" cy="34" r="4" fill="#FF6A3D"/>
  <text x="56" y="38.5" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="#F2F0EC">{html.escape(badge)}</text>
  <text x="28" y="74" font-family="{FONT_SANS}" font-size="22" font-weight="800" fill="#F2F0EC">{html.escape(title)}</text>
  <text x="28" y="96" font-family="{FONT_SANS}" font-size="13" fill="#A6A29B">{html.escape(subtitle)}</text>
  {body_svg}
</svg>
'''


def build_cards() -> dict:
    cards = {}

    # 1. What to Watch
    cards["whattowatch.svg"] = _card_shell(
        "RANDOMIZER",
        "What to Watch",
        "Unwatched · Next Episode · Double Feature · PVR",
        f'''
        <rect x="28" y="116" width="504" height="108" rx="12" fill="#1A1918" stroke="#2E2C29"/>
        <text x="46" y="144" font-family="{FONT_SANS}" font-size="16" font-weight="700" fill="#F2F0EC">Blade Runner (1982)  ·  117 min  ·  ★ 8.1</text>
        <text x="46" y="166" font-family="{FONT_MONO}" font-size="11.5" fill="#A6A29B">Sci-Fi, Thriller  ·  Unwatched Pick  ·  Cooldown Active</text>
        <rect x="46" y="182" width="108" height="28" rx="14" fill="#FF6A3D"/>
        <text x="100" y="200" text-anchor="middle" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#0A0A0A">Play Now</text>
        <rect x="164" y="182" width="108" height="28" rx="14" fill="#242321"/>
        <text x="218" y="200" text-anchor="middle" font-family="{FONT_SANS}" font-size="12" font-weight="600" fill="#F2F0EC">Spin Again</text>
        <rect x="282" y="182" width="128" height="28" rx="14" fill="#242321"/>
        <text x="346" y="200" text-anchor="middle" font-family="{FONT_SANS}" font-size="12" font-weight="600" fill="#A6A29B">Double Feature</text>
        ''',
    )

    # 2. Quick Settings Backup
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

    # 3. Auto Audio & Sub Memory
    cards["autosubaudio.svg"] = _card_shell(
        "AUTO TRACKS",
        "Per-Show Audio & Subs",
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

    # 4. Network & Cache Tuner
    cards["netcachetuner.svg"] = _card_shell(
        "SPEED & RAM",
        "Network & Cache Tuner",
        "HTTP + NAS Benchmark · Jitter · Kodi 21 & 19/20",
        f'''
        <rect x="28" y="116" width="504" height="108" rx="12" fill="#1A1918" stroke="#2E2C29"/>
        <text x="46" y="146" font-family="{FONT_MONO}" font-size="22" font-weight="700" fill="#FF6A3D">184.2 Mbps</text>
        <text x="196" y="145" font-family="{FONT_MONO}" font-size="12" fill="#A6A29B">Jitter 4.2%  ·  NAS SMB Share</text>
        <rect x="46" y="164" width="468" height="8" rx="4" fill="#242321"/>
        <rect x="46" y="164" width="380" height="8" rx="4" fill="#FF6A3D"/>
        <text x="46" y="198" font-family="{FONT_MONO}" font-size="11.5" fill="#F2F0EC">memorysize: 256 MB  ·  readfactor: 6.0  ·  chunk: 128 KB</text>
        ''',
    )

    # 5. Storage & Thumbnail Cleaner
    cards["kodicleaner.svg"] = _card_shell(
        "MAINTENANCE",
        "Storage & Thumbnail Cleaner",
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

    # 6. Public Feeds & Archive
    cards["publicfeeds.svg"] = _card_shell(
        "OPEN MEDIA",
        "Public Feeds & Archive",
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

    # 7. Fast In-Kodi Web Browser
    cards["fastbrowser.svg"] = _card_shell(
        "IN-KODI WEB",
        "Fast Web & Video Browser",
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

    return cards


def generate_social_preview_png(path: str) -> None:
    """Generate a crisp 1280x640 RGB OpenGraph social-preview.png in Late Show palette."""
    w, h = 1280, 640
    stride = w * 3
    row_stride = stride + 1
    out = bytearray(row_stride * h)
    accent = (255, 106, 61)
    ivory = (242, 240, 236)
    muted = (166, 162, 155)
    card_bg = (22, 22, 21)

    cx, cy = int(w * 0.80), int(h * 0.34)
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

        # Top accent stripe
        if 48 <= y <= 54:
            for x in range(88, 280):
                idx = row_off + 1 + x * 3
                out[idx : idx + 3] = bytes(accent)

        # Seven stylized addon badge tiles along bottom
        if 460 <= y <= 552:
            for i in range(7):
                x0 = 88 + i * 160
                x1 = x0 + 138
                col = accent if i == 0 else card_bg
                for x in range(x0, x1):
                    idx = row_off + 1 + x * 3
                    if y in (460, 461, 551, 552) or x in (x0, x0 + 1, x1 - 2, x1 - 1):
                        out[idx : idx + 3] = bytes(accent if i == 0 else (52, 50, 47))
                    else:
                        out[idx : idx + 3] = bytes(col)

        # Cinema reel ring on top-right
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

    social_path = os.path.join(DOCS_DIR, "social-preview.png")
    if not if_missing or not os.path.exists(social_path):
        generate_social_preview_png(social_path)
        generated.append(social_path)

    return generated


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Late Show SVG docs assets & social-preview.png.")
    parser.add_argument("--if-missing", action="store_true", help="Only write missing files.")
    args = parser.parse_args()
    written = generate_all(if_missing=args.if_missing)
    print(f"Generated {len(written)} docs assets.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
