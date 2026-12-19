# -*- coding: utf-8 -*-
"""Backup & restore engine for Kodi settings, keymaps, sources, and Afterglow skin data."""

import datetime
import hashlib
import json
import os
import tempfile
import zipfile

import xbmc
import xbmcvfs


SKIP_ADDON_DATA_DIRS = {"cache", "caches", "temp", "tmp", "thumbnails", ".cache", "__pycache__"}
MAX_BACKUPS_VALUES = [3, 5, 10, 20]


def translate_path(path: str) -> str:
    fn = getattr(xbmcvfs, "translatePath", None) or getattr(xbmc, "translatePath", None)
    return fn(path) if fn else path


def get_installed_addons() -> list:
    try:
        raw = xbmc.executeJSONRPC(
            json.dumps(
                {
                    "jsonrpc": "2.0",
                    "method": "Addons.GetAddons",
                    "params": {"properties": ["name", "version", "enabled", "type"]},
                    "id": 1,
                }
            )
        )
        data = json.loads(raw or "{}")
        return data.get("result", {}).get("addons", [])
    except Exception:
        return []


def collect_backup_files(userdata_dir: str, options: dict) -> list:
    """Return list of (abs_src_path, archive_rel_path) under userdata/, never including Thumbnails/Textures."""
    files = []
    seen_rel = set()

    def add_file(abs_path: str, rel_path: str) -> None:
        rel_posix = rel_path.replace(os.sep, "/").lstrip("/")
        # Strictly exclude Thumbnails and Textures databases
        lower = rel_posix.lower()
        if lower.startswith("thumbnails/") or lower.startswith("database/textures"):
            return
        if os.path.isfile(abs_path) and rel_posix not in seen_rel:
            seen_rel.add(rel_posix)
            files.append((abs_path, rel_posix))

    def add_tree(abs_root: str, rel_root: str, skip_caches: bool = True) -> None:
        if not os.path.isdir(abs_root):
            return
        for root, dirs, filenames in os.walk(abs_root):
            if skip_caches:
                dirs[:] = sorted(d for d in dirs if d.lower() not in SKIP_ADDON_DATA_DIRS)
            else:
                dirs.sort()
            for fname in sorted(filenames):
                if fname.lower().endswith((".pyc", ".pyo")) or fname in {".DS_Store", "Thumbs.db"}:
                    continue
                full = os.path.join(root, fname)
                sub_rel = os.path.relpath(full, userdata_dir)
                add_file(full, sub_rel)

    if options.get("include_keymaps", True):
        add_tree(os.path.join(userdata_dir, "keymaps"), "keymaps", skip_caches=False)

    if options.get("include_sources", True):
        for fname in ("sources.xml", "mediasources.xml", "advancedsettings.xml", "favourites.xml"):
            add_file(os.path.join(userdata_dir, fname), fname)

    if options.get("include_passwords", False):
        add_file(os.path.join(userdata_dir, "passwords.xml"), "passwords.xml")

    if options.get("include_guisettings", True):
        for fname in ("guisettings.xml", "profiles.xml"):
            add_file(os.path.join(userdata_dir, fname), fname)

    addon_data_dir = os.path.join(userdata_dir, "addon_data")
    if options.get("include_skin_settings", True) and os.path.isdir(addon_data_dir):
        for entry in sorted(os.listdir(addon_data_dir)):
            if entry.startswith(("skin.", "screensaver.")):
                add_tree(os.path.join(addon_data_dir, entry), f"addon_data/{entry}", skip_caches=True)

    if options.get("include_addon_data", True) and os.path.isdir(addon_data_dir):
        for entry in sorted(os.listdir(addon_data_dir)):
            if entry.lower() in SKIP_ADDON_DATA_DIRS:
                continue
            add_tree(os.path.join(addon_data_dir, entry), f"addon_data/{entry}", skip_caches=True)

    return files


def _join_vfs(dir_path: str, filename: str) -> str:
    if dir_path.startswith(("smb://", "nfs://", "ftp://", "http://", "https://", "special://")):
        return dir_path.rstrip("/") + "/" + filename
    return os.path.join(dir_path, filename)


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def collect_afterglow_snapshot_files(userdata_dir: str) -> list:
    """Collect Afterglow skin/screensaver/sound settings and keymaps only."""
    files = []
    seen = set()

    def add_tree(abs_root: str) -> None:
        if not os.path.isdir(abs_root):
            return
        for root, dirs, filenames in os.walk(abs_root):
            dirs[:] = sorted(d for d in dirs if d.lower() not in SKIP_ADDON_DATA_DIRS)
            for fname in sorted(filenames):
                full = os.path.join(root, fname)
                rel = os.path.relpath(full, userdata_dir).replace(os.sep, "/")
                if rel not in seen:
                    seen.add(rel)
                    files.append((full, rel))

    add_tree(os.path.join(userdata_dir, "keymaps"))
    for aid in (
        "skin.afterglow",
        "screensaver.afterglow",
        "resource.uisounds.afterglow",
        "repository.afterglow",
        "resource.images.moviegenreicons.afterglow",
        "resource.images.weathericons.afterglow",
        "script.koditoolbox",
    ):
        add_tree(os.path.join(userdata_dir, "addon_data", aid))
    return files


def find_missing_addons(manifest_addons: list, installed_addons: list = None) -> list:
    """Compare backed-up installed_addons.json against currently installed addons."""
    installed = installed_addons if installed_addons is not None else get_installed_addons()
    installed_ids = {a.get("addonid") for a in installed if a.get("addonid")}
    missing = []
    for entry in manifest_addons or []:
        aid = entry.get("addonid")
        if aid and aid not in installed_ids:
            missing.append(entry)
    return missing


def create_backup(
    userdata_dir: str,
    dest_dir: str,
    options: dict = None,
    max_backups: int = 5,
    kodi_version: str = "",
    installed_addons: list = None,
    prefix: str = "kodi-backup",
    file_pairs_override: list = None,
) -> dict:
    """Create a staged zip backup with SHA-256 checksums and copy it to dest_dir."""
    options = dict(options or {})
    file_pairs = file_pairs_override if file_pairs_override is not None else collect_backup_files(userdata_dir, options)
    afterglow_detected = any(
        rel.startswith("addon_data/skin.afterglow/") or rel.startswith("addon_data/screensaver.afterglow/")
        for _, rel in file_pairs
    )

    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    zip_name = f"{prefix}-{stamp}.zip"

    if not kodi_version:
        kodi_version = xbmc.getInfoLabel("System.BuildVersion") or "Unknown"

    addons_list = installed_addons if installed_addons is not None else (
        get_installed_addons() if options.get("include_addons_manifest", True) else []
    )
    if any(a.get("addonid") == "skin.afterglow" for a in addons_list):
        afterglow_detected = True

    total_bytes = sum(os.path.getsize(src) for src, _ in file_pairs)
    checksums = {f"userdata/{rel}": _sha256_file(src) for src, rel in file_pairs}
    manifest = {
        "created_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "kodi_version": kodi_version,
        "file_count": len(file_pairs),
        "total_uncompressed_bytes": total_bytes,
        "afterglow_detected": afterglow_detected,
        "categories": [k for k, v in options.items() if v],
        "sha256": checksums,
    }

    xbmcvfs.mkdirs(dest_dir)
    fd, tmp_zip = tempfile.mkstemp(prefix="kqb_", suffix=".zip")
    os.close(fd)
    try:
        with zipfile.ZipFile(tmp_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for abs_src, rel_posix in file_pairs:
                zf.write(abs_src, f"userdata/{rel_posix}")
            zf.writestr("backup_manifest.json", json.dumps(manifest, indent=2))
            if options.get("include_addons_manifest", True):
                zf.writestr("installed_addons.json", json.dumps(addons_list, indent=2))

        dest_path = _join_vfs(dest_dir, zip_name)
        ok = xbmcvfs.copy(tmp_zip, dest_path)
        if not ok:
            raise OSError(f"Failed to write backup to {dest_path}")
        zip_size = os.path.getsize(tmp_zip)
    finally:
        if os.path.exists(tmp_zip):
            os.remove(tmp_zip)

    pruned = prune_old_backups(dest_dir, max_backups=max_backups, prefix="kodi-backup")
    return {
        "zip_name": zip_name,
        "dest_path": dest_path,
        "zip_size": zip_size,
        "manifest": manifest,
        "pruned": pruned,
    }


def list_backups(dest_dir: str) -> list:
    """List backup zip files in dest_dir sorted newest first."""
    if not dest_dir:
        return []
    try:
        _, files = xbmcvfs.listdir(dest_dir)
    except Exception:
        files = os.listdir(dest_dir) if os.path.isdir(dest_dir) else []
    zips = [f for f in files if f.lower().endswith(".zip") and ("backup" in f.lower() or f.startswith("kodi-"))]
    zips.sort(reverse=True)
    return [_join_vfs(dest_dir, f) for f in zips]


def prune_old_backups(dest_dir: str, max_backups: int = 5, prefix: str = "kodi-backup") -> list:
    if max_backups <= 0:
        return []
    try:
        _, files = xbmcvfs.listdir(dest_dir)
    except Exception:
        files = os.listdir(dest_dir) if os.path.isdir(dest_dir) else []
    matching = sorted(
        [f for f in files if f.startswith(prefix) and f.lower().endswith(".zip")],
        reverse=True,
    )
    removed = []
    for old_name in matching[max_backups:]:
        old_path = _join_vfs(dest_dir, old_name)
        try:
            xbmcvfs.delete(old_path)
            removed.append(old_name)
        except Exception:
            pass
    return removed


def _stage_from_vfs(vfs_zip_path: str) -> str:
    fd, tmp_zip = tempfile.mkstemp(prefix="kqb_read_", suffix=".zip")
    os.close(fd)
    if not xbmcvfs.copy(vfs_zip_path, tmp_zip):
        if os.path.isfile(vfs_zip_path):
            with open(vfs_zip_path, "rb") as src, open(tmp_zip, "wb") as dst:
                dst.write(src.read())
        else:
            os.remove(tmp_zip)
            raise FileNotFoundError(f"Cannot read backup {vfs_zip_path}")
    return tmp_zip


def read_backup_manifest(vfs_zip_path: str) -> dict:
    tmp_zip = _stage_from_vfs(vfs_zip_path)
    try:
        with zipfile.ZipFile(tmp_zip, "r") as zf:
            if "backup_manifest.json" in zf.namelist():
                return json.loads(zf.read("backup_manifest.json").decode("utf-8"))
            return {"file_count": len(zf.namelist()), "created_at": "Unknown", "kodi_version": "Unknown"}
    finally:
        if os.path.exists(tmp_zip):
            os.remove(tmp_zip)


def read_backup_addons(vfs_zip_path: str) -> list:
    tmp_zip = _stage_from_vfs(vfs_zip_path)
    try:
        with zipfile.ZipFile(tmp_zip, "r") as zf:
            if "installed_addons.json" in zf.namelist():
                return json.loads(zf.read("installed_addons.json").decode("utf-8"))
            return []
    finally:
        if os.path.exists(tmp_zip):
            os.remove(tmp_zip)


def validate_safe_relpath(member_name: str, expected_prefix: str = "userdata/") -> str:
    """Validate zip member path against zip-slip traversal; return safe relative path or None."""
    norm = member_name.replace("\\", "/")
    if norm.endswith("/"):
        return None
    if norm.startswith("/") or (len(norm) >= 2 and norm[1] == ":"):
        raise ValueError(f"Unsafe absolute path in zip: {member_name}")
    parts = [p for p in norm.split("/") if p]
    if ".." in parts:
        raise ValueError(f"Path traversal detected in zip: {member_name}")
    if expected_prefix:
        if not norm.startswith(expected_prefix):
            return None
        rel = norm[len(expected_prefix):]
    else:
        rel = "/".join(parts)
    if not rel or rel.startswith("/") or ".." in rel.split("/"):
        raise ValueError(f"Invalid relative target in zip: {member_name}")
    return rel


def restore_backup(vfs_zip_path: str, userdata_dir: str) -> dict:
    """Safely extract `userdata/` entries from backup zip into userdata_dir."""
    tmp_zip = _stage_from_vfs(vfs_zip_path)
    restored_files = []
    manifest = {}
    try:
        with zipfile.ZipFile(tmp_zip, "r") as zf:
            if "backup_manifest.json" in zf.namelist():
                manifest = json.loads(zf.read("backup_manifest.json").decode("utf-8"))
            # First pass: validate ALL entries & SHA-256 checksums before writing anything
            expected_hashes = manifest.get("sha256") or {}
            safe_entries = []
            for info in zf.infolist():
                rel = validate_safe_relpath(info.filename, expected_prefix="userdata/")
                if rel is not None:
                    data = zf.read(info)
                    exp = expected_hashes.get(info.filename)
                    if exp and _sha256_bytes(data) != exp:
                        raise ValueError(f"Checksum mismatch in backup for {info.filename}")
                    safe_entries.append((rel, data))

            target_root = os.path.abspath(userdata_dir)
            for rel, data in safe_entries:
                dest_file = os.path.abspath(os.path.join(target_root, *rel.split("/")))
                if os.path.commonpath([target_root, dest_file]) != target_root:
                    raise ValueError(f"Escaped target directory: {rel}")
                os.makedirs(os.path.dirname(dest_file), exist_ok=True)
                with open(dest_file, "wb") as dst:
                    dst.write(data)
                restored_files.append(rel)
    finally:
        if os.path.exists(tmp_zip):
            os.remove(tmp_zip)

    return {"restored_count": len(restored_files), "manifest": manifest, "files": restored_files}
