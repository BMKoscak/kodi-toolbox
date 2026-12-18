#!/usr/bin/env python3
"""Static Kodi 19-22 repository & addon linter (pure Python 3 stdlib).

Validates addon.xml metadata, version consistency, PNG dimensions,
settings.xml, strings.po localization files, pure-stdlib Python AST imports,
and Kodi 19+ API compatibility across all packages in addons/.
"""

import ast
import json
import os
import re
import struct
import sys
import xml.etree.ElementTree as ET

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(ROOT_DIR, "repo_config.json")
ADDONS_DIR = os.path.join(ROOT_DIR, "addons")

KODI_BUILTIN_MODULES = {"xbmc", "xbmcaddon", "xbmcgui", "xbmcplugin", "xbmcvfs"}
LOCAL_IMPORT_ROOTS = {"resources", "default", "service", "context"}
STDLIB_MODULES = getattr(sys, "stdlib_module_names", set()) | set(sys.builtin_module_names)


def _check_png_size(path: str, expected_w: int, expected_h: int, errors: list) -> None:
    if not os.path.isfile(path):
        errors.append(f"Missing PNG: {path}")
        return
    with open(path, "rb") as f:
        hdr = f.read(24)
    if len(hdr) < 24 or hdr[:8] != b"\x89PNG\r\n\x1a\n":
        errors.append(f"Invalid PNG header: {path}")
        return
    w, h = struct.unpack(">II", hdr[16:24])
    if (w, h) != (expected_w, expected_h):
        errors.append(f"PNG {path} dimensions {w}x{h} != {expected_w}x{expected_h}")


def _check_po_file(po_path: str, errors: list) -> None:
    if not os.path.isfile(po_path):
        errors.append(f"Missing localization file: {po_path}")
        return
    with open(po_path, "r", encoding="utf-8") as f:
        text = f.read()
    if 'Language: en_GB' not in text or 'msgctxt "#' not in text:
        errors.append(f"Invalid Kodi strings.po structure: {po_path}")


def _check_python_ast(py_path: str, errors: list) -> None:
    try:
        with open(py_path, "r", encoding="utf-8") as f:
            src = f.read()
        tree = ast.parse(src, filename=py_path)
    except SyntaxError as exc:
        errors.append(f"SyntaxError in {py_path}: {exc}")
        return

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                top = alias.name.split(".", 1)[0]
                if top == "cgi":
                    errors.append(f"Forbidden removed module 'cgi' in {py_path}")
                elif top not in STDLIB_MODULES and top not in KODI_BUILTIN_MODULES and top not in LOCAL_IMPORT_ROOTS:
                    errors.append(f"Non-stdlib import '{top}' in {py_path}")
        elif isinstance(node, ast.ImportFrom):
            if node.level == 0 and node.module:
                top = node.module.split(".", 1)[0]
                if top == "cgi":
                    errors.append(f"Forbidden removed module 'cgi' in {py_path}")
                elif top not in STDLIB_MODULES and top not in KODI_BUILTIN_MODULES and top not in LOCAL_IMPORT_ROOTS:
                    errors.append(f"Non-stdlib import '{top}' in {py_path}")

    # Flag bare xbmc.translatePath(...) calls not guarded via getattr(xbmcvfs, ...)
    for idx, line in enumerate(src.splitlines(), 1):
        if "xbmc.translatePath(" in line and "getattr(" not in line:
            errors.append(f"Unguarded xbmc.translatePath at {py_path}:{idx}")


def lint_all(config_path: str = CONFIG_PATH, addons_dir: str = ADDONS_DIR) -> list:
    errors = []
    with open(config_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    expected_version = cfg["repo_version"]
    repo_id = cfg["repo_id"]

    if not os.path.isdir(addons_dir):
        return [f"Missing addons directory: {addons_dir}"]

    for entry in sorted(os.listdir(addons_dir)):
        adir = os.path.join(addons_dir, entry)
        if not os.path.isdir(adir):
            continue
        xml_path = os.path.join(adir, "addon.xml")
        if not os.path.isfile(xml_path):
            errors.append(f"Missing addon.xml in {adir}")
            continue
        try:
            root = ET.parse(xml_path).getroot()
        except ET.ParseError as exc:
            errors.append(f"Invalid XML {xml_path}: {exc}")
            continue

        aid = root.attrib.get("id", "")
        ver = root.attrib.get("version", "")
        if aid != entry:
            errors.append(f"Addon folder '{entry}' != addon.xml id '{aid}'")
        if ver != expected_version:
            errors.append(f"{aid}: version '{ver}' != repo_version '{expected_version}'")

        meta_ext = None
        for ext in root.findall("extension"):
            if ext.attrib.get("point") == "xbmc.addon.metadata":
                meta_ext = ext
                break
        if meta_ext is None:
            errors.append(f"{aid}: missing xbmc.addon.metadata extension")
        else:
            for req_tag in ("summary", "description", "platform"):
                el = meta_ext.find(req_tag)
                if el is None or not (el.text or "").strip():
                    errors.append(f"{aid}: missing metadata <{req_tag}>")
            assets = meta_ext.find("assets")
            if assets is None or assets.find("icon") is None or assets.find("fanart") is None:
                errors.append(f"{aid}: missing <assets><icon>/<fanart>")
            if aid != repo_id:
                for extra_tag in ("license", "website", "source", "news"):
                    el = meta_ext.find(extra_tag)
                    if el is None or not (el.text or "").strip():
                        errors.append(f"{aid}: missing metadata <{extra_tag}>")

        _check_png_size(os.path.join(adir, "icon.png"), 256, 256, errors)
        _check_png_size(os.path.join(adir, "fanart.png"), 1280, 720, errors)

        if aid != repo_id:
            settings_xml = os.path.join(adir, "resources", "settings.xml")
            if not os.path.isfile(settings_xml):
                errors.append(f"{aid}: missing resources/settings.xml")
            else:
                try:
                    ET.parse(settings_xml)
                except ET.ParseError as exc:
                    errors.append(f"{aid}: invalid settings.xml: {exc}")

            po_path = os.path.join(adir, "resources", "language", "resource.language.en_gb", "strings.po")
            _check_po_file(po_path, errors)

        for r, dirs, files in os.walk(adir):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for fn in files:
                fp = os.path.join(r, fn)
                if fn.endswith(".py"):
                    _check_python_ast(fp, errors)
                elif fn.endswith(".xml") and fp != xml_path:
                    try:
                        ET.parse(fp)
                    except ET.ParseError as exc:
                        errors.append(f"{aid}: invalid XML {fp}: {exc}")

    return errors


def main() -> int:
    errs = lint_all()
    if errs:
        for e in errs:
            print(f"ERROR: {e}", file=sys.stderr)
        print(f"Lint failed with {len(errs)} error(s).", file=sys.stderr)
        return 1
    print("Lint passed: all packages, metadata, PNGs, XMLs, strings.po, and Python ASTs clean.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
