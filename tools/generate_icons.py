#!/usr/bin/env python3
"""Pure-Python PNG artwork generator in Afterglow 'Late Show' palette.

Generates 256x256 icon.png and 1280x720 fanart.png for the repository addon
and all 6 addons using only Python 3 stdlib (zlib, struct, math, json, os).
"""

import argparse
import json
import math
import os
import struct
import zlib

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADDONS_DIR = os.path.join(ROOT_DIR, "addons")

# Afterglow "Late Show" palette
BG_OUTER = (10, 10, 10)       # #0A0A0A
BG_PANEL = (20, 20, 19)       # #141413
BG_CARD = (26, 25, 24)        # #1A1918
FG_IVORY = (242, 240, 236)    # #F2F0EC
FG_MUTED = (166, 162, 155)    # #A6A29B
ACCENT = (255, 106, 61)       # #FF6A3D
ACCENT2 = (229, 84, 42)       # #E5542A
ACCENT_WARM = (255, 207, 138) # #FFCF8A

ADDON_SPECS = {
    "koditoolbox": {"glyph": "hub_spark", "tint": (255, 106, 61)},
    "whattowatch": {"glyph": "dice_play", "tint": (255, 106, 61)},
    "quickbackup": {"glyph": "shield_vault", "tint": (255, 128, 76)},
    "autosubaudio": {"glyph": "wave_cc", "tint": (255, 106, 61)},
    "subtitlesync": {"glyph": "sub_sync", "tint": (255, 134, 80)},
    "netcachetuner": {"glyph": "gauge", "tint": (255, 138, 84)},
    "publicfeeds": {"glyph": "archive_reel", "tint": (255, 106, 61)},
    "fastbrowser": {"glyph": "globe_play", "tint": (255, 118, 70)},
    "kodicleaner": {"glyph": "broom_spark", "tint": (255, 114, 66)},
    "librarydoctor": {"glyph": "library_pulse", "tint": (255, 122, 72)},
    "introskipper": {"glyph": "skip_chapter", "tint": (255, 106, 61)},
    "webhookbridge": {"glyph": "bridge_pulse", "tint": (255, 124, 74)},
    "keymapdoctor": {"glyph": "remote_medic", "tint": (255, 110, 64)},
}


def _png_chunk(tag: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(tag + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)


def write_png_rgb(path: str, width: int, height: int, raw_scanlines: bytes) -> None:
    """Write an RGB PNG file from raw scanlines (each row prefixed with filter byte 0)."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    idat = zlib.compress(raw_scanlines, level=6)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", idat)
        + _png_chunk(b"IEND", b"")
    )
    with open(path, "wb") as f:
        f.write(png)


def _blend(dst, src, alpha: float):
    inv = 1.0 - alpha
    return (
        int(dst[0] * inv + src[0] * alpha),
        int(dst[1] * inv + src[1] * alpha),
        int(dst[2] * inv + src[2] * alpha),
    )


class Canvas:
    """Lightweight 256x256 RGB pixel canvas with anti-aliased SDF primitives."""

    def __init__(self, width: int, height: int, bg=(10, 10, 10)):
        self.w = width
        self.h = height
        self.buf = bytearray(bg) * (width * height)

    def blend_pixel(self, x: int, y: int, color, alpha: float) -> None:
        if alpha <= 0.0 or not (0 <= x < self.w and 0 <= y < self.h):
            return
        if alpha > 1.0:
            alpha = 1.0
        idx = (y * self.w + x) * 3
        inv = 1.0 - alpha
        self.buf[idx] = int(self.buf[idx] * inv + color[0] * alpha)
        self.buf[idx + 1] = int(self.buf[idx + 1] * inv + color[1] * alpha)
        self.buf[idx + 2] = int(self.buf[idx + 2] * inv + color[2] * alpha)

    def fill_rounded_rect(self, x0, y0, x1, y1, radius, color, alpha=1.0) -> None:
        ix0 = max(0, int(math.floor(x0)) - 1)
        iy0 = max(0, int(math.floor(y0)) - 1)
        ix1 = min(self.w - 1, int(math.ceil(x1)) + 1)
        iy1 = min(self.h - 1, int(math.ceil(y1)) + 1)
        cx0 = x0 + radius
        cy0 = y0 + radius
        cx1 = x1 - radius
        cy1 = y1 - radius
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                dx = max(cx0 - x, 0.0, x - cx1)
                dy = max(cy0 - y, 0.0, y - cy1)
                dist = math.hypot(dx, dy) - radius
                if dx == 0.0 and dy == 0.0:
                    dist = -min(x - x0, x1 - x, y - y0, y1 - y)
                cov = max(0.0, min(1.0, 0.5 - dist))
                if cov > 0.0:
                    self.blend_pixel(x, y, color, cov * alpha)

    def stroke_rounded_rect(self, x0, y0, x1, y1, radius, thickness, color, alpha=1.0) -> None:
        half = thickness * 0.5
        ix0 = max(0, int(math.floor(x0 - half)) - 2)
        iy0 = max(0, int(math.floor(y0 - half)) - 2)
        ix1 = min(self.w - 1, int(math.ceil(x1 + half)) + 2)
        iy1 = min(self.h - 1, int(math.ceil(y1 + half)) + 2)
        cx0 = x0 + radius
        cy0 = y0 + radius
        cx1 = x1 - radius
        cy1 = y1 - radius
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                dx = max(cx0 - x, 0.0, x - cx1)
                dy = max(cy0 - y, 0.0, y - cy1)
                if dx == 0.0 and dy == 0.0:
                    sdf = -min(x - x0, x1 - x, y - y0, y1 - y)
                else:
                    sdf = math.hypot(dx, dy) - radius
                dist = abs(sdf) - half
                cov = max(0.0, min(1.0, 0.5 - dist))
                if cov > 0.0:
                    self.blend_pixel(x, y, color, cov * alpha)

    def fill_circle(self, cx, cy, r, color, alpha=1.0) -> None:
        ix0 = max(0, int(math.floor(cx - r)) - 1)
        iy0 = max(0, int(math.floor(cy - r)) - 1)
        ix1 = min(self.w - 1, int(math.ceil(cx + r)) + 1)
        iy1 = min(self.h - 1, int(math.ceil(cy + r)) + 1)
        for y in range(iy0, iy1 + 1):
            dy = y - cy
            for x in range(ix0, ix1 + 1):
                dist = math.hypot(x - cx, dy) - r
                cov = max(0.0, min(1.0, 0.5 - dist))
                if cov > 0.0:
                    self.blend_pixel(x, y, color, cov * alpha)

    def stroke_circle(self, cx, cy, r, thickness, color, alpha=1.0) -> None:
        half = thickness * 0.5
        ix0 = max(0, int(math.floor(cx - r - half)) - 2)
        iy0 = max(0, int(math.floor(cy - r - half)) - 2)
        ix1 = min(self.w - 1, int(math.ceil(cx + r + half)) + 2)
        iy1 = min(self.h - 1, int(math.ceil(cy + r + half)) + 2)
        for y in range(iy0, iy1 + 1):
            dy = y - cy
            for x in range(ix0, ix1 + 1):
                dist = abs(math.hypot(x - cx, dy) - r) - half
                cov = max(0.0, min(1.0, 0.5 - dist))
                if cov > 0.0:
                    self.blend_pixel(x, y, color, cov * alpha)

    def draw_segment(self, x0, y0, x1, y1, thickness, color, alpha=1.0) -> None:
        half = thickness * 0.5
        ix0 = max(0, int(math.floor(min(x0, x1) - half)) - 2)
        iy0 = max(0, int(math.floor(min(y0, y1) - half)) - 2)
        ix1 = min(self.w - 1, int(math.ceil(max(x0, x1) + half)) + 2)
        iy1 = min(self.h - 1, int(math.ceil(max(y0, y1) + half)) + 2)
        vx = x1 - x0
        vy = y1 - y0
        len_sq = vx * vx + vy * vy or 1.0
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                t = max(0.0, min(1.0, ((x - x0) * vx + (y - y0) * vy) / len_sq))
                px = x0 + t * vx
                py = y0 + t * vy
                dist = math.hypot(x - px, y - py) - half
                cov = max(0.0, min(1.0, 0.5 - dist))
                if cov > 0.0:
                    self.blend_pixel(x, y, color, cov * alpha)

    def fill_triangle(self, p0, p1, p2, color, alpha=1.0) -> None:
        xs = [p0[0], p1[0], p2[0]]
        ys = [p0[1], p1[1], p2[1]]
        ix0 = max(0, int(math.floor(min(xs))) - 1)
        iy0 = max(0, int(math.floor(min(ys))) - 1)
        ix1 = min(self.w - 1, int(math.ceil(max(xs))) + 1)
        iy1 = min(self.h - 1, int(math.ceil(max(ys))) + 1)

        def edge(a, b, c):
            return (c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])

        area = edge(p0, p1, p2)
        if area == 0:
            return
        sign = 1.0 if area > 0 else -1.0
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                p = (x + 0.5, y + 0.5)
                w0 = sign * edge(p1, p2, p)
                w1 = sign * edge(p2, p0, p)
                w2 = sign * edge(p0, p1, p)
                if w0 >= 0 and w1 >= 0 and w2 >= 0:
                    self.blend_pixel(x, y, color, alpha)

    def to_scanlines(self) -> bytes:
        stride = self.w * 3
        out = bytearray((stride + 1) * self.h)
        for y in range(self.h):
            src_start = y * stride
            dst_start = y * (stride + 1)
            out[dst_start] = 0
            out[dst_start + 1 : dst_start + 1 + stride] = self.buf[src_start : src_start + stride]
        return bytes(out)


def _draw_base_tile(c: Canvas, accent) -> None:
    # Subtle radial glow behind card
    cx, cy = 128, 118
    for y in range(c.h):
        dy = y - cy
        for x in range(c.w):
            dx = x - cx
            r = math.hypot(dx, dy)
            if r < 140:
                glow = (1.0 - r / 140.0) ** 2 * 0.18
                c.blend_pixel(x, y, accent, glow)
    # Rounded card + subtle inner border + signature top Late Show accent bar
    c.fill_rounded_rect(14, 14, 242, 242, 34, BG_PANEL, 0.96)
    c.stroke_rounded_rect(14, 14, 242, 242, 34, 2.5, (48, 46, 43), 1.0)
    c.fill_rounded_rect(42, 16, 116, 22, 3, accent, 1.0)


def _draw_glyph(c: Canvas, glyph: str, accent) -> None:
    if glyph == "toolbox":
        # Toolbox crate + wrench/bolt accent
        c.stroke_rounded_rect(64, 88, 192, 186, 18, 9, FG_IVORY, 1.0)
        c.stroke_rounded_rect(98, 62, 158, 92, 10, 8, FG_IVORY, 1.0)
        c.draw_segment(68, 128, 188, 128, 7, accent, 1.0)
        c.fill_rounded_rect(116, 116, 140, 140, 5, accent, 1.0)
    elif glyph == "dice_play":
        # Cinema ticket/die with play triangle
        c.stroke_rounded_rect(62, 62, 194, 194, 26, 8, FG_IVORY, 1.0)
        c.fill_circle(88, 88, 9, accent, 1.0)
        c.fill_circle(168, 168, 9, accent, 1.0)
        c.fill_triangle((106, 98), (106, 158), (160, 128), FG_IVORY, 1.0)
    elif glyph == "shield_vault":
        # Shield / vault lock
        c.stroke_rounded_rect(68, 72, 188, 184, 26, 8, FG_IVORY, 1.0)
        c.fill_circle(128, 124, 22, accent, 1.0)
        c.fill_circle(128, 124, 10, BG_PANEL, 1.0)
        c.fill_rounded_rect(121, 134, 135, 162, 4, accent, 1.0)
    elif glyph == "wave_cc":
        # Audio equalizer bars + subtitle pill
        bars = [(78, 112, 156), (102, 86, 156), (128, 70, 156), (154, 94, 156), (178, 116, 156)]
        for bx, by0, by1 in bars:
            c.draw_segment(bx, by0, bx, by1, 11, FG_IVORY if bx != 128 else accent, 1.0)
        c.fill_rounded_rect(76, 172, 180, 190, 9, accent, 1.0)
        c.fill_rounded_rect(90, 178, 130, 184, 3, BG_OUTER, 1.0)
        c.fill_rounded_rect(138, 178, 166, 184, 3, BG_OUTER, 1.0)
    elif glyph == "gauge":
        # Speedometer arc + needle
        for deg in range(145, 396, 3):
            rad = math.radians(deg)
            x = 128 + math.cos(rad) * 64
            y = 142 + math.sin(rad) * 64
            col = accent if deg >= 300 else FG_IVORY
            c.fill_circle(x, y, 5.5, col, 1.0)
        c.draw_segment(128, 142, 172, 102, 9, accent, 1.0)
        c.fill_circle(128, 142, 13, FG_IVORY, 1.0)
        c.fill_rounded_rect(92, 178, 164, 188, 5, FG_MUTED, 0.85)
    elif glyph == "archive_reel":
        # Film reel / archive broadcast rings
        c.stroke_circle(128, 128, 62, 8, FG_IVORY, 1.0)
        c.fill_circle(128, 128, 14, accent, 1.0)
        for deg in (0, 90, 180, 270):
            rad = math.radians(deg)
            c.fill_circle(128 + math.cos(rad) * 36, 128 + math.sin(rad) * 36, 11, FG_IVORY, 1.0)
        c.fill_circle(176, 80, 10, accent, 1.0)
    elif glyph == "globe_play":
        # Fast browser globe + play cursor
        c.stroke_circle(124, 126, 56, 8, FG_IVORY, 1.0)
        c.draw_segment(68, 126, 180, 126, 6, FG_MUTED, 0.8)
        c.draw_segment(124, 70, 124, 182, 6, FG_MUTED, 0.8)
        c.fill_circle(164, 164, 30, BG_PANEL, 1.0)
        c.fill_circle(164, 164, 24, accent, 1.0)
        c.fill_triangle((156, 152), (156, 176), (178, 164), BG_OUTER, 1.0)
    elif glyph == "broom_spark":
        # Storage layers + sweep spark
        c.stroke_rounded_rect(64, 72, 170, 114, 12, 7, FG_IVORY, 1.0)
        c.stroke_rounded_rect(64, 128, 170, 170, 12, 7, FG_MUTED, 0.9)
        c.fill_circle(88, 93, 7, accent, 1.0)
        c.fill_circle(88, 149, 7, FG_IVORY, 1.0)
        # Sparkle / sweep badge
        c.fill_circle(176, 166, 26, BG_PANEL, 1.0)
        c.fill_circle(176, 166, 20, accent, 1.0)
        c.draw_segment(176, 154, 176, 178, 5, BG_OUTER, 1.0)
        c.draw_segment(164, 166, 188, 166, 5, BG_OUTER, 1.0)
    elif glyph == "skip_chapter":
        # Double fast-forward / chapter skip bar
        c.fill_triangle((72, 92), (72, 164), (124, 128), FG_IVORY, 1.0)
        c.fill_triangle((118, 92), (118, 164), (170, 128), accent, 1.0)
        c.fill_rounded_rect(174, 92, 188, 164, 5, FG_IVORY, 1.0)
    elif glyph == "bridge_pulse":
        # Connected smart home / webhook nodes
        c.draw_segment(82, 160, 128, 88, 7, FG_MUTED, 0.9)
        c.draw_segment(128, 88, 174, 160, 7, FG_MUTED, 0.9)
        c.draw_segment(82, 160, 174, 160, 7, accent, 0.95)
        c.fill_circle(128, 88, 20, accent, 1.0)
        c.fill_circle(82, 160, 16, FG_IVORY, 1.0)
        c.fill_circle(174, 160, 16, FG_IVORY, 1.0)
    elif glyph == "remote_medic":
        # Remote silhouette + diagnostic cross
        c.stroke_rounded_rect(88, 58, 168, 198, 22, 8, FG_IVORY, 1.0)
        c.fill_circle(128, 102, 18, accent, 1.0)
        c.fill_circle(128, 102, 7, BG_PANEL, 1.0)
        c.draw_segment(128, 138, 128, 170, 9, FG_IVORY, 1.0)
        c.draw_segment(112, 154, 144, 154, 9, FG_IVORY, 1.0)
    elif glyph == "hub_spark":
        # 2x2 Late Show control tiles + glowing spark tile
        c.fill_rounded_rect(64, 64, 120, 120, 14, FG_IVORY, 1.0)
        c.fill_rounded_rect(136, 64, 192, 120, 14, accent, 1.0)
        c.fill_rounded_rect(64, 136, 120, 192, 14, FG_MUTED, 0.9)
        c.stroke_rounded_rect(136, 136, 192, 192, 14, 8, FG_IVORY, 1.0)
        c.fill_circle(164, 92, 11, BG_OUTER, 1.0)
    elif glyph == "library_pulse":
        # Media frame + diagnostic heartbeat pulse
        c.stroke_rounded_rect(58, 70, 198, 186, 18, 8, FG_IVORY, 1.0)
        c.draw_segment(78, 132, 104, 132, 8, accent, 1.0)
        c.draw_segment(104, 132, 118, 98, 8, accent, 1.0)
        c.draw_segment(118, 98, 138, 162, 8, accent, 1.0)
        c.draw_segment(138, 162, 154, 122, 8, accent, 1.0)
        c.draw_segment(154, 122, 178, 132, 8, accent, 1.0)
    elif glyph == "sub_sync":
        # Caption card + bidirectional timing sync arrows
        c.stroke_rounded_rect(60, 74, 196, 150, 14, 8, FG_IVORY, 1.0)
        c.fill_rounded_rect(82, 98, 174, 108, 4, FG_IVORY, 0.92)
        c.fill_rounded_rect(96, 120, 160, 130, 4, FG_MUTED, 0.9)
        c.draw_segment(76, 178, 180, 178, 8, accent, 1.0)
        c.fill_triangle((64, 178), (88, 164), (88, 192), accent, 1.0)
        c.fill_triangle((192, 178), (168, 164), (168, 192), accent, 1.0)


def generate_icon(path: str, glyph: str, accent=ACCENT) -> None:
    c = Canvas(256, 256, BG_OUTER)
    _draw_base_tile(c, accent)
    _draw_glyph(c, glyph, accent)
    write_png_rgb(path, 256, 256, c.to_scanlines())


def generate_fanart(path: str, accent=ACCENT) -> None:
    """Fast 1280x720 Late Show dark cinema backdrop using row-level bytearray ops."""
    w, h = 1280, 720
    stride = w * 3
    row_stride = stride + 1
    out = bytearray(row_stride * h)

    # Precompute subtle horizontal accent bar + warm right-hand radial cinema glow
    cx, cy = int(w * 0.78), int(h * 0.28)
    max_r = 560.0
    for y in range(h):
        base_r = 10 + int(6 * (1.0 - y / h))
        base_g = 10 + int(5 * (1.0 - y / h))
        base_b = 10 + int(4 * (1.0 - y / h))
        row_off = y * row_stride
        out[row_off] = 0  # PNG filter type 0

        # Fill base row quickly via byte pattern multiplication
        pattern = bytes((base_r, base_g, base_b))
        out[row_off + 1 : row_off + 1 + stride] = pattern * w

        dy = y - cy
        if abs(dy) < max_r:
            dy2 = dy * dy
            max_dx = int(math.sqrt(max_r * max_r - dy2))
            x_start = max(0, cx - max_dx)
            x_end = min(w - 1, cx + max_dx)
            for x in range(x_start, x_end + 1):
                dist = math.sqrt((x - cx) ** 2 + dy2)
                t = 1.0 - dist / max_r
                if t > 0.0:
                    alpha = (t * t) * 0.24
                    idx = row_off + 1 + x * 3
                    inv = 1.0 - alpha
                    out[idx] = int(out[idx] * inv + accent[0] * alpha)
                    out[idx + 1] = int(out[idx + 1] * inv + accent[1] * alpha)
                    out[idx + 2] = int(out[idx + 2] * inv + accent[2] * alpha)

        # Signature Late Show thin top accent stripe on left
        if 38 <= y <= 41:
            for x in range(96, 260):
                idx = row_off + 1 + x * 3
                out[idx] = accent[0]
                out[idx + 1] = accent[1]
                out[idx + 2] = accent[2]

    write_png_rgb(path, w, h, bytes(out))


def generate_all(if_missing: bool = False) -> list:
    config_path = os.path.join(ROOT_DIR, "repo_config.json")
    repo_id = "repository.koditoolbox"
    if os.path.exists(config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            repo_id = json.load(f).get("repo_id", repo_id)

    targets = [(repo_id, "toolbox", ACCENT)]
    for folder in sorted(os.listdir(ADDONS_DIR)) if os.path.isdir(ADDONS_DIR) else []:
        if folder == repo_id or folder.startswith("repository."):
            continue
        short = folder.split(".")[-1]
        spec = ADDON_SPECS.get(short, {"glyph": "toolbox", "tint": ACCENT})
        targets.append((folder, spec["glyph"], spec["tint"]))

    # Also ensure planned addon directories exist when called before addon code
    for folder in [
        "script.koditoolbox",
        "script.whattowatch",
        "script.quickbackup",
        "service.autosubaudio",
        "script.subtitlesync",
        "script.netcachetuner",
        "plugin.video.publicfeeds",
        "plugin.video.fastbrowser",
        "script.kodicleaner",
        "script.librarydoctor",
        "service.introskipper",
        "service.webhookbridge",
        "script.keymapdoctor",
    ]:
        if all(t[0] != folder for t in targets):
            short = folder.split(".")[-1]
            spec = ADDON_SPECS.get(short, {"glyph": "toolbox", "tint": ACCENT})
            targets.append((folder, spec["glyph"], spec["tint"]))

    generated = []
    for addon_id, glyph, tint in targets:
        addon_dir = os.path.join(ADDONS_DIR, addon_id)
        icon_path = os.path.join(addon_dir, "icon.png")
        fanart_path = os.path.join(addon_dir, "fanart.png")
        if not if_missing or not os.path.exists(icon_path):
            generate_icon(icon_path, glyph, tint)
            generated.append(icon_path)
        if not if_missing or not os.path.exists(fanart_path):
            generate_fanart(fanart_path, tint)
            generated.append(fanart_path)
    return generated


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Late Show PNG icons and fanart.")
    parser.add_argument("--if-missing", action="store_true", help="Only write missing files.")
    args = parser.parse_args()
    files = generate_all(if_missing=args.if_missing)
    print(f"Generated {len(files)} artwork files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
