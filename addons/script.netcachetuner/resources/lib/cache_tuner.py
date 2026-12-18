# -*- coding: utf-8 -*-
"""Network/VFS speed benchmarking, RAM budgeting, and Kodi 19-21+ cache writer."""

import json
import os
import re
import shutil
import time
import urllib.request
import xml.etree.ElementTree as ET

import xbmc
import xbmcvfs


DURATION_CAPS = [6, 10, 12, 20]
RAM_PERCENTS = [10, 15, 20, 25, 30]
KODI21_KEYS = [
    "filecache.buffermode",
    "filecache.memorysize",
    "filecache.readfactor",
    "filecache.chunksize",
]


def translate_path(path: str) -> str:
    fn = getattr(xbmcvfs, "translatePath", None) or getattr(xbmc, "translatePath", None)
    return fn(path) if fn else path


def jsonrpc(method: str, params: dict = None) -> dict:
    payload = {"jsonrpc": "2.0", "method": method, "id": 1}
    if params is not None:
        payload["params"] = params
    raw = xbmc.executeJSONRPC(json.dumps(payload))
    if not raw:
        return {}
    data = json.loads(raw)
    if "error" in data:
        return {"_error": data["error"]}
    return data.get("result", {})


def parse_kodi_major_version(build_version: str) -> int:
    m = re.search(r"(\d+)\.", str(build_version or ""))
    return int(m.group(1)) if m else 20


def parse_memory_mb(label_value: str, fallback_mb: int = 1024) -> int:
    """Parse Kodi System.Memory(free/total) strings like '1450 MB' or '2.0 GB'."""
    if not label_value:
        return fallback_mb
    m = re.search(r"([\d.,]+)\s*(kb|mb|gb)?", str(label_value).strip(), re.I)
    if not m:
        return fallback_mb
    try:
        num = float(m.group(1).replace(",", ""))
    except ValueError:
        return fallback_mb
    unit = (m.group(2) or "mb").lower()
    if unit == "kb":
        return max(1, int(num / 1024.0))
    if unit == "gb":
        return max(1, int(num * 1024.0))
    return max(1, int(num))


def _compute_jitter_stats(samples: list, avg_mbps: float) -> dict:
    if not samples:
        return {"min_mbps": round(avg_mbps, 2), "peak_mbps": round(avg_mbps, 2), "jitter_pct": 0.0}
    mean = sum(samples) / len(samples)
    variance = sum((x - mean) ** 2 for x in samples) / len(samples)
    stddev = variance ** 0.5
    jitter_pct = (stddev / mean * 100.0) if mean > 0 else 0.0
    return {
        "min_mbps": round(min(samples), 2),
        "peak_mbps": round(max(samples), 2),
        "jitter_pct": round(jitter_pct, 1),
    }


def parse_kodi_sources(sources_xml_path: str) -> list:
    """Extract configured video sources from Kodi's sources.xml."""
    if not sources_xml_path or not os.path.isfile(sources_xml_path):
        return []
    try:
        root = ET.parse(sources_xml_path).getroot()
    except Exception:
        return []
    results = []
    video_el = root.find("video")
    if video_el is None:
        return results
    for src in video_el.findall("source"):
        name_el = src.find("name")
        path_el = src.find("path")
        if path_el is not None and path_el.text:
            results.append(
                {
                    "name": (name_el.text or path_el.text).strip() if name_el is not None else path_el.text.strip(),
                    "path": path_el.text.strip(),
                }
            )
    return results


def get_history_path(addon_id: str = "script.netcachetuner") -> str:
    return os.path.join(translate_path(f"special://profile/addon_data/{addon_id}/"), "history.json")


def load_benchmark_history(path: str = None) -> list:
    path = path or get_history_path()
    if not os.path.isfile(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []


def record_benchmark(entry: dict, path: str = None, max_entries: int = 10) -> list:
    path = path or get_history_path()
    history = load_benchmark_history(path)
    record = dict(entry)
    record.setdefault("ts", time.strftime("%Y-%m-%d %H:%M"))
    history.insert(0, record)
    history = history[:max_entries]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)
    return history


def recommend_cache_profile(
    free_ram_mb: int,
    total_ram_mb: int,
    measured_mbps: float,
    max_ram_percent: int = 20,
    jitter_pct: float = 0.0,
) -> dict:
    """Compute safe Kodi cache parameters from device RAM and network throughput."""
    budget = int((max(128, free_ram_mb) * max(5, min(35, max_ram_percent))) / 100.0)
    if total_ram_mb <= 2048:
        cap_mb = 256
    elif total_ram_mb <= 6144:
        cap_mb = 512
    else:
        cap_mb = 1024
    memory_mb = max(20, min(budget, cap_mb))

    # Snap memory_mb to a clean power/step value
    allowed_steps = [20, 32, 64, 96, 128, 192, 256, 384, 512, 768, 1024]
    snapped_mb = max(s for s in allowed_steps if s <= memory_mb) if memory_mb >= 20 else 20

    # Readfactor & chunksize tuned to measured throughput
    if measured_mbps >= 150.0:
        readfactor = 6.0
        chunksize = 131072
        tier = "High-Speed (4K HDR Remux Ready)"
    elif measured_mbps >= 50.0:
        readfactor = 5.0
        chunksize = 131072
        tier = "Fast (4K Streaming Ready)"
    elif measured_mbps >= 20.0:
        readfactor = 4.5
        chunksize = 65536
        tier = "Moderate (1080p Smooth)"
    else:
        readfactor = 4.0
        chunksize = 65536
        tier = "Conservative (Buffer-First)"

    if jitter_pct > 35.0 and readfactor > 4.0:
        readfactor = round(max(4.0, readfactor - 0.5), 1)
        tier += " · High-Jitter Guard"

    return {
        "buffermode": 1,  # Buffer all filesystems (SMB/NFS + HTTP/addons)
        "memorysize_mb": snapped_mb,
        "memorysize_bytes": snapped_mb * 1024 * 1024,
        "readfactor": readfactor,
        "chunksize": chunksize,
        "tier": tier,
        "measured_mbps": round(measured_mbps, 2),
        "jitter_pct": round(jitter_pct, 1),
        "free_ram_mb": free_ram_mb,
        "total_ram_mb": total_ram_mb,
    }


def benchmark_http(url: str, max_seconds: int = 12, progress_cb=None) -> dict:
    """Measure HTTP download throughput in Mbps + jitter using 64 KB chunk streaming."""
    req = urllib.request.Request(url, headers={"User-Agent": "KodiNetCacheTuner/1.1"})
    t0 = time.monotonic()
    total_bytes = 0
    latency_ms = 0.0
    cancelled = False
    samples = []
    win_bytes = 0
    win_start = t0

    with urllib.request.urlopen(req, timeout=10) as resp:
        latency_ms = (time.monotonic() - t0) * 1000.0
        dl_start = time.monotonic()
        win_start = dl_start
        while True:
            now = time.monotonic()
            elapsed = now - dl_start
            if elapsed >= max_seconds:
                break
            chunk = resp.read(65536)
            if not chunk:
                break
            clen = len(chunk)
            total_bytes += clen
            win_bytes += clen
            win_dt = time.monotonic() - win_start
            if win_dt >= 0.25:
                samples.append((win_bytes * 8.0) / (win_dt * 1_000_000.0))
                win_bytes = 0
                win_start = time.monotonic()
            if progress_cb:
                pct = min(99, int((elapsed / max_seconds) * 100))
                if progress_cb(pct, total_bytes, elapsed) is False:
                    cancelled = True
                    break

    duration = max(0.05, time.monotonic() - dl_start if total_bytes else 0.05)
    mbps = (total_bytes * 8.0) / (duration * 1_000_000.0)
    stats = _compute_jitter_stats(samples, mbps)
    return {
        "bytes": total_bytes,
        "seconds": round(duration, 2),
        "mbps": round(mbps, 2),
        "latency_ms": round(latency_ms, 1),
        "min_mbps": stats["min_mbps"],
        "peak_mbps": stats["peak_mbps"],
        "jitter_pct": stats["jitter_pct"],
        "cancelled": cancelled,
    }


def benchmark_vfs(file_path: str, max_bytes: int = 33554432, max_seconds: int = 12, progress_cb=None) -> dict:
    """Measure Kodi VFS (SMB/NFS/local) read throughput in Mbps + jitter via xbmcvfs.File."""
    t0 = time.monotonic()
    total_bytes = 0
    cancelled = False
    samples = []
    win_bytes = 0
    win_start = t0
    vf = xbmcvfs.File(file_path, "r")
    try:
        while total_bytes < max_bytes:
            elapsed = time.monotonic() - t0
            if elapsed >= max_seconds:
                break
            chunk = vf.readBytes(65536) if hasattr(vf, "readBytes") else vf.read(65536)
            if not chunk:
                break
            clen = len(chunk)
            total_bytes += clen
            win_bytes += clen
            win_dt = time.monotonic() - win_start
            if win_dt >= 0.25:
                samples.append((win_bytes * 8.0) / (win_dt * 1_000_000.0))
                win_bytes = 0
                win_start = time.monotonic()
            if progress_cb:
                pct = min(99, int(max(total_bytes / max_bytes, elapsed / max_seconds) * 100))
                if progress_cb(pct, total_bytes, elapsed) is False:
                    cancelled = True
                    break
    finally:
        vf.close()

    duration = max(0.05, time.monotonic() - t0)
    mbps = (total_bytes * 8.0) / (duration * 1_000_000.0)
    stats = _compute_jitter_stats(samples, mbps)
    return {
        "bytes": total_bytes,
        "seconds": round(duration, 2),
        "mbps": round(mbps, 2),
        "min_mbps": stats["min_mbps"],
        "peak_mbps": stats["peak_mbps"],
        "jitter_pct": stats["jitter_pct"],
        "cancelled": cancelled,
    }


def build_kodi21_payloads(profile: dict, settings_meta: dict = None) -> list:
    """Build (setting_id, value) pairs matched to Kodi 21+ setting types/options."""
    settings_meta = settings_meta or {}

    def coerce(setting_id: str, desired):
        meta = settings_meta.get(setting_id) or {}
        options = meta.get("options") or []
        if options:
            # Snap numeric value to closest option value supported by this Kodi build
            numeric_opts = [o.get("value") for o in options if isinstance(o.get("value"), (int, float))]
            if numeric_opts:
                return min(numeric_opts, key=lambda v: abs(v - desired))
        current_val = meta.get("value")
        if isinstance(current_val, int) and not isinstance(current_val, bool):
            return int(round(desired))
        if isinstance(current_val, float):
            return float(desired)
        return desired

    # Note: In Kodi 21 Omega, filecache.memorysize is in MB (e.g. 20, 64, 128, 256).
    return [
        ("filecache.buffermode", coerce("filecache.buffermode", profile["buffermode"])),
        ("filecache.memorysize", coerce("filecache.memorysize", profile["memorysize_mb"])),
        ("filecache.readfactor", coerce("filecache.readfactor", profile["readfactor"])),
        ("filecache.chunksize", coerce("filecache.chunksize", profile["chunksize"])),
    ]


def get_kodi21_settings_meta() -> dict:
    meta = {}
    res = jsonrpc("Settings.GetSettings", {"filter": {"section": "services", "category": "caching"}})
    for item in res.get("settings", []):
        sid = item.get("id")
        if sid:
            meta[sid] = item
    for key in KODI21_KEYS:
        if key not in meta:
            val_res = jsonrpc("Settings.GetSettingValue", {"setting": key})
            if "value" in val_res:
                meta[key] = {"id": key, "value": val_res["value"]}
    return meta


def apply_kodi21_cache_settings(profile: dict) -> dict:
    meta = get_kodi21_settings_meta()
    payloads = build_kodi21_payloads(profile, meta)
    applied = {}
    errors = []
    for key, val in payloads:
        res = jsonrpc("Settings.SetSettingValue", {"setting": key, "value": val})
        if isinstance(res, dict) and "_error" in res:
            errors.append(f"{key}: {res['_error']}")
        else:
            applied[key] = val
    return {"method": "kodi21_jsonrpc", "applied": applied, "errors": errors}


def _indent_xml(elem, level: int = 0) -> None:
    if hasattr(ET, "indent"):
        ET.indent(elem, space="  ")


def merge_advancedsettings_xml(xml_path: str, profile: dict, make_backup: bool = True) -> dict:
    """Non-destructively update <cache> in advancedsettings.xml for Kodi 19/20."""
    os.makedirs(os.path.dirname(xml_path), exist_ok=True)
    if os.path.isfile(xml_path):
        if make_backup:
            shutil.copy2(xml_path, xml_path + ".bak")
        tree = ET.parse(xml_path)
        root = tree.getroot()
    else:
        root = ET.Element("advancedsettings")
        tree = ET.ElementTree(root)

    cache_el = root.find("cache")
    if cache_el is None:
        cache_el = ET.SubElement(root, "cache")

    values = {
        "buffermode": str(profile["buffermode"]),
        "memorysize": str(profile["memorysize_bytes"]),
        "readfactor": str(profile["readfactor"]),
    }
    for tag, text in values.items():
        el = cache_el.find(tag)
        if el is None:
            el = ET.SubElement(cache_el, tag)
        el.text = text

    _indent_xml(root)
    tree.write(xml_path, encoding="utf-8", xml_declaration=True)
    return {"method": "advancedsettings_xml", "path": xml_path, "applied": values}


def reset_cache_defaults(major_version: int, xml_path: str) -> dict:
    if major_version >= 21:
        defaults = {
            "buffermode": 0,
            "memorysize_mb": 20,
            "memorysize_bytes": 20 * 1024 * 1024,
            "readfactor": 4.0,
            "chunksize": 131072,
        }
        return apply_kodi21_cache_settings(defaults)

    if not os.path.isfile(xml_path):
        return {"method": "advancedsettings_xml", "removed": False}
    shutil.copy2(xml_path, xml_path + ".bak")
    tree = ET.parse(xml_path)
    root = tree.getroot()
    cache_el = root.find("cache")
    if cache_el is not None:
        root.remove(cache_el)
        _indent_xml(root)
        tree.write(xml_path, encoding="utf-8", xml_declaration=True)
        return {"method": "advancedsettings_xml", "removed": True}
    return {"method": "advancedsettings_xml", "removed": False}
