# -*- coding: utf-8 -*-
"""Pure-Python library health, NAS offline-share guard, duplicate & artwork auditor."""

import collections
import re
from urllib.parse import urlsplit

VIRTUAL_SCHEMES = ("plugin://", "pvr://", "http://", "https://", "videodb://", "musicdb://")


def is_virtual_path(file_path: str) -> bool:
    low = (file_path or "").strip().lower()
    return not low or low.startswith(VIRTUAL_SCHEMES)


def extract_share_prefix(file_path: str) -> str:
    """Extract network/mount share root prefix so batch NAS outages group together."""
    raw = (file_path or "").strip()
    if not raw:
        return "unknown"

    low = raw.lower()
    if low.startswith(("smb://", "nfs://", "ftp://", "ftps://", "dav://", "davs://")):
        parts = urlsplit(raw)
        segments = [s for s in parts.path.split("/") if s]
        root_seg = f"{segments[0]}/" if segments else ""
        return f"{parts.scheme}://{parts.netloc}/{root_seg}"

    # Windows drive path e.g. D:\Movies\... or D:/Movies/...
    m_win = re.match(r"^([A-Za-z]:)[\\/]([^\\/]+)[\\/]", raw)
    if m_win:
        return f"{m_win.group(1).upper()}/{m_win.group(2)}/"

    m_drv = re.match(r"^([A-Za-z]:)[\\/]", raw)
    if m_drv:
        return f"{m_drv.group(1).upper()}/"

    # POSIX mount root e.g. /mnt/media/..., /media/nas/...
    if raw.startswith("/"):
        segs = [s for s in raw.split("/") if s]
        if len(segs) >= 2 and segs[0] in ("mnt", "media", "volumes", "storage"):
            return f"/{segs[0]}/{segs[1]}/"
        if segs:
            return f"/{segs[0]}/"
    return raw


def _unwrap_stack_paths(file_path: str) -> list:
    raw = (file_path or "").strip()
    if raw.startswith("stack://"):
        return [p.strip() for p in raw[len("stack://"):].split(" , ") if p.strip()]
    return [raw] if raw else []


def audit_missing_files(
    movies: list,
    episodes: list,
    exists_fn,
    offline_threshold_pct: int = 50,
) -> dict:
    """Check movies/episodes on disk or VFS and flag offline NAS shares before cleaning."""
    missing_movies = []
    missing_episodes = []
    share_totals = collections.Counter()
    share_missing = collections.Counter()

    for m in movies or ():
        fp = m.get("file") or ""
        if is_virtual_path(fp):
            continue
        share = extract_share_prefix(fp)
        share_totals[share] += 1
        targets = _unwrap_stack_paths(fp)
        if not targets or not all(bool(exists_fn(t)) for t in targets):
            share_missing[share] += 1
            missing_movies.append(
                {
                    "title": m.get("title") or "Untitled",
                    "year": m.get("year") or "",
                    "file": fp,
                    "share": share,
                }
            )

    for ep in episodes or ():
        fp = ep.get("file") or ""
        if is_virtual_path(fp):
            continue
        share = extract_share_prefix(fp)
        share_totals[share] += 1
        targets = _unwrap_stack_paths(fp)
        if not targets or not all(bool(exists_fn(t)) for t in targets):
            share_missing[share] += 1
            missing_episodes.append(
                {
                    "showtitle": ep.get("showtitle") or "Unknown Show",
                    "season": ep.get("season", 0),
                    "episode": ep.get("episode", 0),
                    "title": ep.get("title") or "",
                    "file": fp,
                    "share": share,
                }
            )

    offline_shares = []
    threshold = max(1, min(100, int(offline_threshold_pct or 50)))
    for share, total in sorted(share_totals.items()):
        miss = share_missing[share]
        if total >= 2:
            pct = (miss * 100.0) / total
            if pct >= threshold:
                offline_shares.append(
                    {
                        "share": share,
                        "missing": miss,
                        "total": total,
                        "missing_pct": round(pct, 1),
                    }
                )

    return {
        "checked_total": sum(share_totals.values()),
        "missing_movies": missing_movies,
        "missing_episodes": missing_episodes,
        "offline_shares": offline_shares,
        "safe_to_clean": len(offline_shares) == 0,
    }


def audit_missing_artwork_and_meta(movies: list, tvshows: list) -> dict:
    """Find movies and TV shows missing poster, fanart, plot, or year (Afterglow Wall Check)."""
    movie_gaps = []
    for m in movies or ():
        art = m.get("art") or {}
        gaps = []
        if not (art.get("poster") or art.get("thumb")):
            gaps.append("poster")
        if not art.get("fanart"):
            gaps.append("fanart")
        if not (m.get("plot") or "").strip():
            gaps.append("plot")
        if not m.get("year"):
            gaps.append("year")
        if gaps:
            movie_gaps.append(
                {
                    "title": m.get("title") or "Untitled",
                    "year": m.get("year") or "",
                    "gaps": gaps,
                }
            )

    show_gaps = []
    for s in tvshows or ():
        art = s.get("art") or {}
        gaps = []
        if not (art.get("poster") or art.get("thumb")):
            gaps.append("poster")
        if not art.get("fanart"):
            gaps.append("fanart")
        if not (s.get("plot") or "").strip():
            gaps.append("plot")
        if not s.get("year"):
            gaps.append("year")
        if gaps:
            show_gaps.append(
                {
                    "title": s.get("title") or "Untitled",
                    "year": s.get("year") or "",
                    "gaps": gaps,
                }
            )

    return {
        "movie_gaps": movie_gaps,
        "show_gaps": show_gaps,
        "total_gaps": len(movie_gaps) + len(show_gaps),
    }


def _norm_title(title: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", (title or "").lower())).strip()


def find_duplicates(movies: list, episodes: list) -> dict:
    """Group duplicate movies (uniqueid or title+year) and duplicate TV episodes (season>0)."""
    movie_groups = collections.defaultdict(list)
    for m in movies or ():
        uids = m.get("uniqueid") or {}
        imdb = str(uids.get("imdb") or "").strip().lower()
        tmdb = str(uids.get("tmdb") or "").strip()
        if imdb:
            key = ("imdb", imdb)
        elif tmdb:
            key = ("tmdb", tmdb)
        else:
            key = ("title_year", _norm_title(m.get("title") or ""), str(m.get("year") or ""))
        movie_groups[key].append(
            {
                "title": m.get("title") or "Untitled",
                "year": m.get("year") or "",
                "file": m.get("file") or "",
            }
        )

    dup_movies = [items for items in movie_groups.values() if len(items) > 1]

    ep_groups = collections.defaultdict(list)
    for ep in episodes or ():
        season = int(ep.get("season") or 0)
        ep_num = int(ep.get("episode") or 0)
        if season <= 0 or ep_num <= 0:
            continue
        show_key = ep.get("tvshowid") or _norm_title(ep.get("showtitle") or "")
        ep_groups[(show_key, season, ep_num)].append(
            {
                "showtitle": ep.get("showtitle") or "Unknown Show",
                "season": season,
                "episode": ep_num,
                "title": ep.get("title") or "",
                "file": ep.get("file") or "",
            }
        )

    dup_episodes = [items for items in ep_groups.values() if len(items) > 1]
    return {
        "duplicate_movies": dup_movies,
        "duplicate_episodes": dup_episodes,
        "total_groups": len(dup_movies) + len(dup_episodes),
    }


def format_audit_report(missing_res: dict, art_res: dict, dup_res: dict) -> str:
    """Format a readable multi-section health report for Kodi's textviewer."""
    lines = [
        "LIBRARY & ARTWORK DOCTOR — AUDIT REPORT",
        "=" * 46,
        f"Files checked     : {missing_res.get('checked_total', 0)}",
        f"Missing movies    : {len(missing_res.get('missing_movies', []))}",
        f"Missing episodes  : {len(missing_res.get('missing_episodes', []))}",
        f"Offline shares    : {len(missing_res.get('offline_shares', []))}",
        f"Safe to clean?    : {'YES' if missing_res.get('safe_to_clean', True) else 'NO — NAS SHARE OFFLINE!'}",
        f"Duplicate groups  : {dup_res.get('total_groups', 0)}",
        f"Artwork/meta gaps : {art_res.get('total_gaps', 0)}",
        "",
    ]

    if missing_res.get("offline_shares"):
        lines.append("[!] OFFLINE SHARE WARNING (Clean Blocked)")
        for sh in missing_res["offline_shares"]:
            lines.append(
                f"  • {sh['share']} — {sh['missing']}/{sh['total']} missing ({sh['missing_pct']}%)"
            )
        lines.append("")

    if missing_res.get("missing_movies"):
        lines.append("Missing Movies (first 15):")
        for m in missing_res["missing_movies"][:15]:
            lines.append(f"  • {m['title']} ({m['year']}) -> {m['file']}")
        lines.append("")

    if missing_res.get("missing_episodes"):
        lines.append("Missing Episodes (first 15):")
        for ep in missing_res["missing_episodes"][:15]:
            lines.append(
                f"  • {ep['showtitle']} S{ep['season']:02d}E{ep['episode']:02d} -> {ep['file']}"
            )
        lines.append("")

    if dup_res.get("duplicate_movies"):
        lines.append("Duplicate Movies:")
        for grp in dup_res["duplicate_movies"][:10]:
            head = grp[0]
            lines.append(f"  • {head['title']} ({head['year']}) x{len(grp)}")
            for item in grp:
                lines.append(f"      - {item['file']}")
        lines.append("")

    if dup_res.get("duplicate_episodes"):
        lines.append("Duplicate TV Episodes:")
        for grp in dup_res["duplicate_episodes"][:10]:
            head = grp[0]
            lines.append(
                f"  • {head['showtitle']} S{head['season']:02d}E{head['episode']:02d} x{len(grp)}"
            )
            for item in grp:
                lines.append(f"      - {item['file']}")
        lines.append("")

    if art_res.get("movie_gaps") or art_res.get("show_gaps"):
        lines.append("Missing Artwork / Metadata (Afterglow Poster Wall):")
        for m in art_res.get("movie_gaps", [])[:15]:
            lines.append(f"  • Movie: {m['title']} ({m['year']}) — missing {', '.join(m['gaps'])}")
        for s in art_res.get("show_gaps", [])[:15]:
            lines.append(f"  • Show : {s['title']} ({s['year']}) — missing {', '.join(s['gaps'])}")
        lines.append("")

    if (
        not missing_res.get("missing_movies")
        and not missing_res.get("missing_episodes")
        and not dup_res.get("total_groups")
        and not art_res.get("total_gaps")
    ):
        lines.append("All clear! No dead files, duplicates, or artwork gaps found.")

    return "\n".join(lines)
