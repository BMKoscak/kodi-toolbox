# -*- coding: utf-8 -*-
"""EDL, Matroska chapter XML, per-show intro rule engine, and Idle Binge Guard."""

import json
import os
import re
import xml.etree.ElementTree as ET

import xbmc
import xbmcvfs


INTRO_LEN_CHOICES = [60, 85, 90, 120]
BINGE_THRESHOLDS = [0, 3, 4, 5]
INTRO_KEYWORDS = ("intro", "opening", "op", "recap", "previously", "theme")
CREDITS_KEYWORDS = ("credits", "ending", "ed", "outro")


def translate_path(path: str) -> str:
    fn = getattr(xbmcvfs, "translatePath", None) or getattr(xbmc, "translatePath", None)
    return fn(path) if fn else path


def get_rules_path(addon_id: str = "service.introskipper") -> str:
    return os.path.join(translate_path(f"special://profile/addon_data/{addon_id}/"), "rules.json")


def normalize_show_key(title: str) -> str:
    if not title:
        return ""
    cleaned = re.sub(r"\(\d{4}\)", "", str(title))
    return re.sub(r"[^a-z0-9]+", " ", cleaned.lower()).strip()


def _parse_time_str(raw: str) -> float:
    """Parse HH:MM:SS.mmm or seconds float string to seconds."""
    if not raw:
        return 0.0
    txt = str(raw).strip()
    if ":" not in txt:
        try:
            return max(0.0, float(txt))
        except ValueError:
            return 0.0
    parts = txt.split(":")
    try:
        if len(parts) == 3:
            return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
        if len(parts) == 2:
            return int(parts[0]) * 60 + float(parts[1])
    except ValueError:
        return 0.0
    return 0.0


def parse_edl(edl_text: str, total_duration: float = 0.0) -> list:
    """Parse Kodi/MPlayer EDL lines (`start end action`) into intro/credits segments."""
    segments = []
    for line in (edl_text or "").splitlines():
        clean = line.split("#", 1)[0].strip()
        if not clean:
            continue
        parts = clean.split()
        if len(parts) < 3:
            continue
        start = _parse_time_str(parts[0])
        end = _parse_time_str(parts[1])
        try:
            action = int(parts[2])
        except ValueError:
            action = 0
        if end <= start:
            continue
        if action in (0, 3):
            if total_duration > 0 and start >= total_duration * 0.65:
                kind = "credits"
            elif start < 600.0:
                kind = "intro"
            else:
                kind = "credits"
            segments.append({"start": start, "end": end, "kind": kind, "label": f"Skip {kind.title()}"})
    return segments


def parse_chapters_xml(xml_text: str) -> list:
    """Parse Matroska ChapterAtom XML for intro/opening/credits markers."""
    if not xml_text or "<" not in xml_text:
        return []
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return []

    segments = []
    for atom in root.iter():
        if not atom.tag.endswith("ChapterAtom"):
            continue
        start_el = None
        end_el = None
        name_el = None
        for child in atom:
            tag = child.tag.split("}", 1)[-1]
            if tag == "ChapterTimeStart":
                start_el = child
            elif tag == "ChapterTimeEnd":
                end_el = child
            elif tag == "ChapterDisplay":
                for sub in child:
                    if sub.tag.split("}", 1)[-1] == "ChapterString":
                        name_el = sub
                        break
        title = (name_el.text or "").strip() if name_el is not None else ""
        lower = title.lower()
        start = _parse_time_str(start_el.text if start_el is not None else "")
        end = _parse_time_str(end_el.text if end_el is not None else "")
        if end <= start:
            continue
        kind = None
        tokens = set(re.findall(r"[a-z]+", lower))
        if tokens.intersection(INTRO_KEYWORDS):
            kind = "intro"
        elif tokens.intersection(CREDITS_KEYWORDS):
            kind = "credits"
        if kind:
            segments.append({"start": start, "end": end, "kind": kind, "label": title or f"Skip {kind.title()}"})
    return segments


def find_active_segment(segments: list, position_sec: float):
    """Return active segment if position_sec is inside [start, end - 2.0)."""
    for seg in segments or []:
        start = float(seg.get("start", 0.0))
        end = float(seg.get("end", 0.0))
        if start <= position_sec < (end - 2.0):
            return seg
    return None


def load_show_intros(path: str = None) -> dict:
    path = path or get_rules_path()
    if not os.path.isfile(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save_show_intro(show_key: str, title: str, start_sec: float, end_sec: float, path: str = None) -> dict:
    path = path or get_rules_path()
    rules = load_show_intros(path)
    rules[show_key] = {
        "title": title,
        "start": round(max(0.0, float(start_sec)), 1),
        "end": round(max(float(start_sec) + 5.0, float(end_sec)), 1),
    }
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rules, f, indent=2, sort_keys=True)
    return rules[show_key]


def delete_show_intro(show_key: str, path: str = None) -> bool:
    path = path or get_rules_path()
    rules = load_show_intros(path)
    if show_key in rules:
        del rules[show_key]
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(rules, f, indent=2, sort_keys=True)
        return True
    return False


class BingeGuard:
    """Tracks consecutive auto-played episodes and triggers an idle check."""

    def __init__(self, threshold: int = 4):
        self.threshold = max(0, int(threshold))
        self.consecutive = 0

    def reset(self) -> None:
        self.consecutive = 0

    def on_episode_started(self) -> bool:
        if self.threshold <= 0:
            return False
        self.consecutive += 1
        return self.consecutive >= self.threshold
