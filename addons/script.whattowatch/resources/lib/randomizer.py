# -*- coding: utf-8 -*-
"""Core JSON-RPC queries, filtering, and random selection for What to Watch."""

import json
import os
import random

import xbmc
import xbmcvfs


MARATHON_CHOICES = [3, 4, 5, 6, 8, 10]


def translate_path(path: str) -> str:
    fn = getattr(xbmcvfs, "translatePath", None) or getattr(xbmc, "translatePath", None)
    return fn(path) if fn else path


def get_state_path(addon_id: str = "script.whattowatch") -> str:
    return os.path.join(translate_path(f"special://profile/addon_data/{addon_id}/"), "state.json")


def load_state(path: str = None) -> dict:
    path = path or get_state_path()
    if not os.path.isfile(path):
        return {"recent": [], "excluded": []}
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return {
                "recent": list(data.get("recent", [])),
                "excluded": list(data.get("excluded", [])),
            }
    except Exception:
        return {"recent": [], "excluded": []}


def save_state(state: dict, path: str = None) -> None:
    path = path or get_state_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


def item_key(item: dict) -> str:
    if item.get("movieid"):
        return f"movie:{item['movieid']}"
    if item.get("episodeid"):
        return f"ep:{item['episodeid']}"
    return f"title:{item.get('title') or item.get('label') or ''}"


def record_pick(item: dict, path: str = None, max_recent: int = 20) -> dict:
    state = load_state(path)
    k = item_key(item)
    recent = [x for x in state["recent"] if x != k]
    recent.insert(0, k)
    state["recent"] = recent[:max_recent]
    save_state(state, path)
    return state


def toggle_exclude(item: dict, path: str = None) -> bool:
    state = load_state(path)
    k = item_key(item)
    if k in state["excluded"]:
        state["excluded"].remove(k)
        excluded = False
    else:
        state["excluded"].append(k)
        excluded = True
    save_state(state, path)
    return excluded


def jsonrpc(method: str, params: dict = None) -> dict:
    """Execute a Kodi JSON-RPC call and return its result dict."""
    payload = {"jsonrpc": "2.0", "method": method, "id": 1}
    if params is not None:
        payload["params"] = params
    raw = xbmc.executeJSONRPC(json.dumps(payload))
    if not raw:
        return {}
    data = json.loads(raw)
    if "error" in data:
        return {}
    return data.get("result", {})


def get_movies() -> list:
    res = jsonrpc(
        "VideoLibrary.GetMovies",
        {
            "properties": [
                "title",
                "year",
                "runtime",
                "rating",
                "genre",
                "plot",
                "playcount",
                "file",
                "resume",
                "art",
            ]
        },
    )
    return res.get("movies", [])


def get_genres(media_type: str = "movie") -> list:
    res = jsonrpc("VideoLibrary.GetGenres", {"type": media_type, "properties": ["title"]})
    return [g.get("title") or g.get("label") for g in res.get("genres", []) if g.get("title") or g.get("label")]


def get_all_episodes() -> list:
    res = jsonrpc(
        "VideoLibrary.GetEpisodes",
        {
            "properties": [
                "title",
                "showtitle",
                "season",
                "episode",
                "runtime",
                "rating",
                "plot",
                "playcount",
                "file",
                "resume",
                "art",
                "tvshowid",
            ]
        },
    )
    return res.get("episodes", [])


def get_next_unwatched_episodes(episodes: list = None) -> list:
    """Return the lowest unwatched (season > 0, episode) per TV show to avoid spoilers."""
    if episodes is None:
        episodes = get_all_episodes()
    by_show = {}
    for ep in episodes:
        if ep.get("playcount", 0) > 0:
            continue
        season = int(ep.get("season", 0) or 0)
        if season <= 0:
            continue
        ep_num = int(ep.get("episode", 0) or 0)
        key = ep.get("tvshowid") or ep.get("showtitle") or "unknown"
        current = by_show.get(key)
        if current is None or (season, ep_num) < (
            int(current.get("season", 0) or 0),
            int(current.get("episode", 0) or 0),
        ):
            by_show[key] = ep
    return list(by_show.values())


def get_favourites() -> list:
    res = jsonrpc(
        "Favourites.GetFavourites",
        {"properties": ["window", "windowparameter", "path", "thumbnail"]},
    )
    return res.get("favourites", [])


def get_pvr_channels() -> list:
    groups_res = jsonrpc("PVR.GetChannelGroups", {"channeltype": "tv"})
    groups = groups_res.get("channelgroups", [])
    channels = []
    seen_ids = set()
    for grp in groups:
        gid = grp.get("channelgroupid")
        if gid is None:
            continue
        ch_res = jsonrpc(
            "PVR.GetChannels",
            {"channelgroupid": gid, "properties": ["channel", "channelnumber", "hidden", "locked"]},
        )
        for ch in ch_res.get("channels", []):
            cid = ch.get("channelid")
            if ch.get("hidden") or ch.get("locked"):
                continue
            if cid not in seen_ids:
                seen_ids.add(cid)
                channels.append(ch)
        if channels:
            break
    return channels


def runtime_minutes(item: dict) -> float:
    """Convert Kodi JSON-RPC runtime (seconds) into minutes."""
    rt = item.get("runtime", 0) or 0
    try:
        rt_val = float(rt)
    except (TypeError, ValueError):
        return 0.0
    if rt_val <= 0:
        return 0.0
    return rt_val / 60.0


def filter_items(
    items: list,
    genre: str = None,
    max_minutes: int = None,
    min_rating: float = None,
    decade: int = None,
    unwatched_only: bool = True,
) -> list:
    """Filter movie or episode dicts using mood criteria."""
    results = []
    genre_lower = genre.lower() if genre else None
    for item in items:
        if unwatched_only and int(item.get("playcount", 0) or 0) > 0:
            continue
        if genre_lower:
            item_genres = [str(g).lower() for g in (item.get("genre") or [])]
            if genre_lower not in item_genres:
                continue
        if max_minutes is not None:
            mins = runtime_minutes(item)
            if mins <= 0 or mins > max_minutes:
                continue
        if min_rating is not None:
            try:
                rating = float(item.get("rating", 0) or 0)
            except (TypeError, ValueError):
                rating = 0.0
            if rating < min_rating:
                continue
        if decade is not None:
            try:
                year = int(item.get("year", 0) or 0)
            except (TypeError, ValueError):
                year = 0
            if not (decade <= year < decade + 10):
                continue
        results.append(item)
    return results


def pick_random(items: list, rng=None, state: dict = None):
    if not items:
        return None
    chooser = rng or random
    pool = items
    if state:
        excluded = set(state.get("excluded", []))
        pool = [i for i in items if item_key(i) not in excluded] or items
        recent = set(state.get("recent", []))
        fresh = [i for i in pool if item_key(i) not in recent]
        if fresh:
            pool = fresh
    return chooser.choice(pool)


def get_in_progress_items(movies: list = None, episodes: list = None) -> list:
    """Return movies and episodes that have a non-zero resume position."""
    movies = get_movies() if movies is None else movies
    episodes = get_all_episodes() if episodes is None else episodes
    results = []
    for m in movies:
        pos = float((m.get("resume") or {}).get("position", 0) or 0)
        if pos > 0:
            item = dict(m)
            item["_kind"] = "movie"
            results.append(item)
    for ep in episodes:
        pos = float((ep.get("resume") or {}).get("position", 0) or 0)
        if pos > 0:
            item = dict(ep)
            item["_kind"] = "episode"
            results.append(item)
    return results


def build_double_feature(
    movies: list,
    max_total_minutes: int = 260,
    unwatched_only: bool = True,
    rng=None,
) -> list:
    """Pick 2 distinct movies whose combined runtime fits within max_total_minutes."""
    pool = filter_items(movies, unwatched_only=unwatched_only)
    if len(pool) < 2:
        pool = list(movies)
    if len(pool) < 2:
        return []
    chooser = rng or random
    shuffled = list(pool)
    chooser.shuffle(shuffled)
    for i, first in enumerate(shuffled):
        m1 = runtime_minutes(first)
        for second in shuffled[i + 1 :]:
            m2 = runtime_minutes(second)
            if m1 > 0 and m2 > 0 and (m1 + m2) <= max_total_minutes:
                return [first, second]
    return shuffled[:2]


def build_marathon_queue(episodes: list, count: int = 4, show_title: str = None, rng=None) -> list:
    """Select up to `count` random episodes (optionally from a single show)."""
    pool = episodes
    if show_title:
        target = show_title.lower()
        pool = [ep for ep in episodes if (ep.get("showtitle") or "").lower() == target]
    if not pool:
        return []
    chooser = rng or random
    k = min(count, len(pool))
    return chooser.sample(pool, k)


def format_pick_summary(item: dict, kind: str = "movie") -> tuple:
    """Return compact (heading, body) <= 6 lines tailored for Afterglow DialogConfirm."""
    title = item.get("title") or item.get("label") or "Unknown"
    if kind == "episode":
        show = item.get("showtitle") or "TV Episode"
        season = int(item.get("season", 0) or 0)
        ep_num = int(item.get("episode", 0) or 0)
        heading = f"{show} · S{season:02d}E{ep_num:02d}"
        meta_parts = [title]
    else:
        year = item.get("year")
        heading = f"{title} ({year})" if year else title
        meta_parts = []

    mins = int(round(runtime_minutes(item)))
    if mins > 0:
        meta_parts.append(f"{mins} min")
    rating = float(item.get("rating", 0) or 0)
    if rating > 0:
        meta_parts.append(f"★ {rating:.1f}")
    genres = item.get("genre") or []
    if genres:
        meta_parts.append(", ".join(genres[:3]))

    meta_line = " · ".join(meta_parts) if meta_parts else "Ready to play"
    plot = (item.get("plot") or "").strip().replace("\n", " ")
    if len(plot) > 220:
        plot = plot[:217].rstrip() + "..."
    body = f"{meta_line}\n\n{plot}" if plot else meta_line
    return heading[:48], body
