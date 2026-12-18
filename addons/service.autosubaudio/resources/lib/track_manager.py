# -*- coding: utf-8 -*-
"""Per-show audio and subtitle matching + rule persistence."""

import json
import os
import re

import xbmc
import xbmcvfs


LANG_ALIASES = {
    "en": "eng", "eng": "eng", "english": "eng",
    "ja": "jpn", "jp": "jpn", "jpn": "jpn", "japanese": "jpn",
    "es": "spa", "spa": "spa", "spanish": "spa",
    "fr": "fre", "fra": "fre", "fre": "fre", "french": "fre",
    "de": "ger", "deu": "ger", "ger": "ger", "german": "ger",
    "it": "ita", "ita": "ita", "italian": "ita",
    "pt": "por", "por": "por", "portuguese": "por",
    "ko": "kor", "kor": "kor", "korean": "kor",
    "zh": "chi", "zho": "chi", "chi": "chi", "chinese": "chi",
    "ru": "rus", "rus": "rus", "russian": "rus",
    "ar": "ara", "ara": "ara", "arabic": "ara",
    "nl": "dut", "nld": "dut", "dut": "dut", "dutch": "dut",
    "pl": "pol", "pol": "pol", "polish": "pol",
    "sv": "swe", "swe": "swe", "swedish": "swe",
}

COMMON_LANGUAGES = [
    ("eng", "English (eng)"),
    ("jpn", "Japanese (jpn)"),
    ("spa", "Spanish (spa)"),
    ("fre", "French (fre)"),
    ("ger", "German (ger)"),
    ("kor", "Korean (kor)"),
    ("chi", "Chinese (chi)"),
    ("ita", "Italian (ita)"),
    ("por", "Portuguese (por)"),
    ("rus", "Russian (rus)"),
    ("ara", "Arabic (ara)"),
    ("dut", "Dutch (dut)"),
]

_EPISODE_MARKER_RE = re.compile(r"(?:^|[\s._\-\[])(?:S\d{1,2}E\d{1,3}|\d{1,2}x\d{2,3})(?:$|[\s._\-\]])", re.I)
_SEASON_DIR_RE = re.compile(r"^(?:season|series|s)\s*\d+$", re.I)


def translate_path(path: str) -> str:
    fn = getattr(xbmcvfs, "translatePath", None) or getattr(xbmc, "translatePath", None)
    return fn(path) if fn else path


def get_rules_path(addon_id: str = "service.autosubaudio") -> str:
    profile_dir = translate_path(f"special://profile/addon_data/{addon_id}/")
    return os.path.join(profile_dir, "rules.json")


def normalize_lang(lang: str) -> str:
    if not lang:
        return ""
    cleaned = re.split(r"[\-_/\s]+", str(lang).strip().lower())[0]
    return LANG_ALIASES.get(cleaned, cleaned)


def normalize_show_key(title: str) -> str:
    if not title:
        return ""
    cleaned = re.sub(r"\(\d{4}\)", "", title)
    cleaned = re.sub(r"[^a-z0-9]+", " ", cleaned.lower()).strip()
    return cleaned


def derive_show_key(item_info: dict = None, infolabel_showtitle: str = "", filepath: str = "") -> tuple:
    """Resolve (normalized_key, display_title) for TV episodes across library, SMB, and addons."""
    item_info = item_info or {}
    item_type = (item_info.get("type") or "").lower()
    showtitle = (item_info.get("showtitle") or "").strip()
    if showtitle:
        return normalize_show_key(showtitle), showtitle

    if item_type == "movie":
        return None, None

    if infolabel_showtitle and infolabel_showtitle.strip():
        st = infolabel_showtitle.strip()
        return normalize_show_key(st), st

    if filepath:
        norm_path = filepath.replace("\\", "/")
        basename = os.path.splitext(norm_path.rstrip("/").split("/")[-1])[0]
        match = _EPISODE_MARKER_RE.search(basename)
        if match:
            candidate = basename[: match.start()].replace(".", " ").replace("_", " ").strip(" -")
            if candidate:
                return normalize_show_key(candidate), candidate
            # Fallback to parent folders (skip Season XX folder)
            parts = [p for p in norm_path.split("/") if p]
            for parent in reversed(parts[:-1]):
                if _SEASON_DIR_RE.match(parent):
                    continue
                if parent.lower() in {"tv", "tv shows", "shows", "series", "anime", "video"}:
                    break
                clean_parent = parent.replace(".", " ").replace("_", " ").strip()
                if clean_parent:
                    return normalize_show_key(clean_parent), clean_parent
    return None, None


def is_forced_subtitle_stream(stream: dict) -> bool:
    if stream.get("isforced"):
        return True
    name = (stream.get("name") or "").lower()
    return any(tok in name for tok in ("forced", "signs", "songs"))


def select_best_audio_stream(streams: list, rule: dict):
    """Return matching audio stream index or None."""
    target_lang = normalize_lang(rule.get("audio_lang", ""))
    if not target_lang or not streams:
        return None
    prefer_commentary = bool(rule.get("prefer_commentary", False))

    matching = [s for s in streams if normalize_lang(s.get("language", "")) == target_lang]
    if not matching:
        return None

    if not prefer_commentary:
        non_commentary = [s for s in matching if "commentary" not in (s.get("name") or "").lower()]
        if non_commentary:
            matching = non_commentary

    # Prefer higher channel count (e.g. 5.1 over 2.0), then default track within matching language
    matching.sort(
        key=lambda s: (int(s.get("channels", 0) or 0), 1 if s.get("isdefault") else 0),
        reverse=True,
    )
    return matching[0].get("index")


def select_best_subtitle_stream(streams: list, rule: dict, prefer_sdh: bool = False) -> dict:
    """Return {'enabled': bool, 'index': int|None} for a saved rule."""
    mode = (rule.get("subtitle_mode") or "").lower()
    if not mode:
        if rule.get("subtitle_enabled") is False:
            mode = "off"
        elif rule.get("forced_only"):
            mode = "forced"
        else:
            mode = "full"

    if mode == "off":
        return {"enabled": False, "index": None}

    target_lang = normalize_lang(rule.get("subtitle_lang", ""))
    if not target_lang or not streams:
        return {"enabled": False, "index": None}

    matching = [s for s in streams if normalize_lang(s.get("language", "")) == target_lang]
    if not matching:
        return {"enabled": False, "index": None}

    if mode == "forced":
        forced = [s for s in matching if is_forced_subtitle_stream(s)]
        if forced:
            return {"enabled": True, "index": forced[0].get("index")}
        return {"enabled": False, "index": None}

    # mode == "full": respect prefer_sdh, preferring non-forced first
    non_forced = [s for s in matching if not is_forced_subtitle_stream(s)]
    pool = non_forced or matching
    sdh_tracks = [s for s in pool if any(w in (s.get("name") or "").lower() for w in ("sdh", "hearing"))]
    non_sdh = [s for s in pool if s not in sdh_tracks]
    if prefer_sdh or rule.get("prefer_sdh"):
        chosen = (sdh_tracks or pool)[0]
    else:
        chosen = (non_sdh or pool)[0]
    return {"enabled": True, "index": chosen.get("index")}


def load_rules(path: str = None) -> dict:
    path = path or get_rules_path()
    if not os.path.isfile(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save_rules(rules: dict, path: str = None) -> None:
    path = path or get_rules_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rules, f, indent=2, sort_keys=True)


def upsert_rule(
    show_key: str,
    display_title: str,
    audio_lang: str = "",
    subtitle_lang: str = "",
    subtitle_mode: str = "full",
    path: str = None,
) -> dict:
    rules = load_rules(path)
    rules[show_key] = {
        "title": display_title,
        "audio_lang": normalize_lang(audio_lang),
        "subtitle_lang": normalize_lang(subtitle_lang),
        "subtitle_mode": subtitle_mode,
    }
    save_rules(rules, path)
    return rules[show_key]


def delete_rule(show_key: str, path: str = None) -> bool:
    rules = load_rules(path)
    if show_key in rules:
        del rules[show_key]
        save_rules(rules, path)
        return True
    return False
