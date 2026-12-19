# -*- coding: utf-8 -*-
"""Pure-Python SRT/VTT subtitle timing shifter, FPS rescaler, encoding fixer & cleaner."""

import re

_TIME_RE = re.compile(
    r"^\s*(?:(\d{1,2}):)?(\d{1,2}):(\d{2})[,.](\d{1,3})\s*$"
)
_CUE_LINE_RE = re.compile(
    r"^\s*((?:\d{1,2}:)?\d{1,2}:\d{2}[,.]\d{1,3})\s*-->\s*((?:\d{1,2}:)?\d{1,2}:\d{2}[,.]\d{1,3})(.*?)$"
)
_WATERMARK_RE = re.compile(
    r"(?:opensubtitles|subscene|yify|addic7ed|podnapisi|titlovi\.com|"
    r"downloaded\s+from|synced?\s+(?:and|&)\s+corrected\s+by|"
    r"support\s+us\s+and\s+become\s+vip|www\.\S+|https?://\S+)",
    re.IGNORECASE,
)
_SDH_INLINE_RE = re.compile(r"\[[^\]]*\]|\([^\)]*\)")


def decode_subtitle_bytes(raw: bytes, fallback_encoding: str = "cp1250") -> tuple:
    """Decode subtitle bytes into (text, encoding_name), repairing legacy encodings."""
    if raw.startswith(b"\xef\xbb\xbf"):
        return raw[3:].decode("utf-8", errors="replace"), "utf-8-sig"
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16", errors="replace"), "utf-16"

    try:
        return raw.decode("utf-8", errors="strict"), "utf-8"
    except UnicodeDecodeError:
        pass

    candidates = []
    for enc in (fallback_encoding, "cp1250", "cp1252", "iso-8859-2", "latin-1"):
        if enc and enc.lower() not in [c.lower() for c in candidates]:
            candidates.append(enc)

    for enc in candidates:
        try:
            return raw.decode(enc, errors="strict"), enc
        except (LookupError, UnicodeDecodeError):
            continue

    return raw.decode("latin-1", errors="replace"), "latin-1"


def parse_timestamp_ms(ts: str) -> int:
    m = _TIME_RE.match(ts or "")
    if not m:
        raise ValueError(f"Invalid subtitle timestamp: {ts!r}")
    hours = int(m.group(1) or 0)
    minutes = int(m.group(2))
    seconds = int(m.group(3))
    frac = m.group(4).ljust(3, "0")[:3]
    millis = int(frac)
    return ((hours * 3600) + (minutes * 60) + seconds) * 1000 + millis


def format_timestamp_ms(ms: int) -> str:
    clamped = max(0, int(round(ms)))
    hours, rem = divmod(clamped, 3600_000)
    minutes, rem = divmod(rem, 60_000)
    seconds, millis = divmod(rem, 1000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{millis:03d}"


def _split_cues(srt_text: str) -> list:
    """Parse normalized SRT/VTT text into a list of dicts: {start, end, lines}."""
    norm = (srt_text or "").replace("\r\n", "\n").replace("\r", "\n")
    blocks = re.split(r"\n{2,}", norm.strip())
    cues = []
    for block in blocks:
        lines = block.split("\n")
        if not lines:
            continue
        first = lines[0].strip()
        if first.upper().startswith(("WEBVTT", "NOTE", "STYLE", "REGION")):
            continue
        cue_idx = None
        m = None
        for i, line in enumerate(lines[:3]):
            mm = _CUE_LINE_RE.match(line)
            if mm:
                cue_idx = i
                m = mm
                break
        if m is None:
            continue
        start_ms = parse_timestamp_ms(m.group(1))
        end_ms = parse_timestamp_ms(m.group(2))
        body_lines = [ln for ln in lines[cue_idx + 1 :]]
        cues.append({"start": start_ms, "end": end_ms, "lines": body_lines})
    return cues


def _render_cues(cues: list) -> str:
    out_blocks = []
    for idx, cue in enumerate(cues, 1):
        ts_line = f"{format_timestamp_ms(cue['start'])} --> {format_timestamp_ms(cue['end'])}"
        body = "\n".join(cue["lines"])
        if body:
            out_blocks.append(f"{idx}\n{ts_line}\n{body}")
        else:
            out_blocks.append(f"{idx}\n{ts_line}")
    return "\n\n".join(out_blocks) + ("\n" if out_blocks else "")


def vtt_to_srt(text: str) -> str:
    """Convert WEBVTT (or messy SRT) content into clean numbered SRT format."""
    return _render_cues(_split_cues(text))


def shift_srt_timestamps(srt_text: str, offset_ms: int) -> str:
    """Shift all cue start/end timestamps by offset_ms (+ delays, - hastens)."""
    delta = int(offset_ms)
    cues = _split_cues(srt_text)
    for cue in cues:
        cue["start"] = max(0, cue["start"] + delta)
        cue["end"] = max(cue["start"], cue["end"] + delta)
    return _render_cues(cues)


def rescale_srt_fps(srt_text: str, src_fps: float, dst_fps: float, anchor_ms: int = 0) -> str:
    """Linearly rescale subtitle timing for PAL/NTSC FPS drift (e.g. 23.976 <-> 25.0)."""
    if src_fps <= 0 or dst_fps <= 0:
        raise ValueError("FPS values must be positive")
    ratio = float(src_fps) / float(dst_fps)
    cues = _split_cues(srt_text)
    for cue in cues:
        cue["start"] = max(0, int(round(anchor_ms + (cue["start"] - anchor_ms) * ratio)))
        cue["end"] = max(cue["start"], int(round(anchor_ms + (cue["end"] - anchor_ms) * ratio)))
    return _render_cues(cues)


def rescale_two_point(srt_text: str, sub1_ms: int, vid1_ms: int, sub2_ms: int, vid2_ms: int) -> str:
    """Fit a linear transform mapping (sub1_ms -> vid1_ms) and (sub2_ms -> vid2_ms)."""
    if sub2_ms == sub1_ms:
        raise ValueError("Reference subtitle timestamps must differ")
    scale = (vid2_ms - vid1_ms) / float(sub2_ms - sub1_ms)
    cues = _split_cues(srt_text)
    for cue in cues:
        cue["start"] = max(0, int(round(vid1_ms + (cue["start"] - sub1_ms) * scale)))
        cue["end"] = max(cue["start"], int(round(vid1_ms + (cue["end"] - sub1_ms) * scale)))
    return _render_cues(cues)


def clean_srt_text(srt_text: str, strip_watermarks: bool = True, strip_sdh: bool = False) -> dict:
    """Strip ad/watermark cues and optional [SDH]/(sfx) tags, then renumber cues."""
    cues = _split_cues(srt_text)
    kept = []
    removed = 0
    for cue in cues:
        joined = " ".join(cue["lines"])
        if strip_watermarks and _WATERMARK_RE.search(joined):
            removed += 1
            continue
        lines = list(cue["lines"])
        if strip_sdh:
            cleaned_lines = []
            for ln in lines:
                stripped = re.sub(r"\s{2,}", " ", _SDH_INLINE_RE.sub("", ln)).strip()
                if stripped and stripped not in ("-", "–"):
                    cleaned_lines.append(stripped)
            lines = cleaned_lines
            if not lines:
                removed += 1
                continue
        kept.append({"start": cue["start"], "end": cue["end"], "lines": lines})
    return {"text": _render_cues(kept), "removed_cues": removed}


def _read_vfs_bytes(vfs_module, path: str) -> bytes:
    fh = vfs_module.File(path, "r")
    try:
        if hasattr(fh, "readBytes"):
            return bytes(fh.readBytes(0)) if False else bytes(fh.readBytes())
        data = fh.read()
        return data if isinstance(data, (bytes, bytearray)) else str(data).encode("utf-8")
    except TypeError:
        chunks = []
        while True:
            chunk = fh.readBytes(65536)
            if not chunk:
                break
            chunks.append(bytes(chunk))
        return b"".join(chunks)
    finally:
        fh.close()


def _write_vfs_bytes(vfs_module, path: str, data: bytes) -> None:
    fh = vfs_module.File(path, "w")
    try:
        if hasattr(fh, "write"):
            fh.write(data)
        else:
            fh._f.write(data)
    finally:
        fh.close()


def process_subtitle_file_vfs(
    vfs_module,
    path: str,
    transform_fn,
    keep_backup: bool = True,
    fallback_encoding: str = "cp1250",
) -> dict:
    """Read subtitle via xbmcvfs, back up to .bak once, apply transform_fn, write UTF-8."""
    raw = _read_vfs_bytes(vfs_module, path)
    bak_path = path + ".bak"
    backed_up = False
    if keep_backup and not vfs_module.exists(bak_path):
        _write_vfs_bytes(vfs_module, bak_path, raw)
        backed_up = True

    decoded, detected_enc = decode_subtitle_bytes(raw, fallback_encoding=fallback_encoding)
    result = transform_fn(decoded)
    if isinstance(result, dict):
        out_text = result["text"]
        extra = {k: v for k, v in result.items() if k != "text"}
    else:
        out_text = str(result)
        extra = {}

    _write_vfs_bytes(vfs_module, path, out_text.encode("utf-8"))
    info = {
        "path": path,
        "backup_path": bak_path if (backed_up or vfs_module.exists(bak_path)) else "",
        "backed_up_now": backed_up,
        "detected_encoding": detected_enc,
        "bytes_written": len(out_text.encode("utf-8")),
    }
    info.update(extra)
    return info
