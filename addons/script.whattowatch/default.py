# -*- coding: utf-8 -*-
"""Entry point for What to Watch Randomizer script addon."""

import xbmc
import xbmcaddon
import xbmcgui

from resources.lib import randomizer, ui_dialog


ADDON = xbmcaddon.Addon()
DIALOG = xbmcgui.Dialog()


def _bool_setting(key: str, default: bool = True) -> bool:
    val = ADDON.getSetting(key)
    if val == "":
        return default
    return val.lower() == "true"


def _marathon_count() -> int:
    try:
        idx = int(ADDON.getSetting("marathon_count") or "1")
        return randomizer.MARATHON_CHOICES[idx]
    except (ValueError, IndexError):
        return 4


def _play_video_item(item: dict) -> None:
    if item.get("movieid"):
        randomizer.jsonrpc("Player.Open", {"item": {"movieid": item["movieid"]}})
        return
    if item.get("episodeid"):
        randomizer.jsonrpc("Player.Open", {"item": {"episodeid": item["episodeid"]}})
        return
    path = item.get("file") or item.get("path")
    if path:
        xbmc.Player().play(path)


def _present_pick(pool: list, kind: str = "movie") -> None:
    if not pool:
        DIALOG.ok("What to Watch", "No matching items were found in your Kodi library.")
        return

    state = randomizer.load_state()
    remaining = list(pool)
    addon_path = ADDON.getAddonInfo("path") if hasattr(ADDON, "getAddonInfo") else ""
    while remaining:
        pick = randomizer.pick_random(remaining, state=state)
        pick_kind = pick.get("_kind") or kind
        heading, body = randomizer.format_pick_summary(pick, kind=pick_kind)
        outcome = ui_dialog.show_spotlight_pick(pick, heading, body, addon_path, dialog=DIALOG)
        if outcome == "play":
            randomizer.record_pick(pick)
            _play_video_item(pick)
            return
        if outcome == "exclude":
            randomizer.toggle_exclude(pick)
            state = randomizer.load_state()
            if len(remaining) > 1:
                remaining.remove(pick)
            else:
                DIALOG.ok("Excluded", f"Excluded {heading} from future spins.")
                return
            continue
        if outcome == "spin":
            if len(remaining) > 1:
                remaining.remove(pick)
            continue
        return


def _spin_movie_quick() -> None:
    unwatched_only = _bool_setting("default_unwatched_only", True)
    movies = randomizer.get_movies()
    pool = randomizer.filter_items(movies, unwatched_only=unwatched_only)
    if not pool and unwatched_only and _bool_setting("include_watched_fallback", True):
        pool = movies
    _present_pick(pool, kind="movie")


def _spin_next_episode() -> None:
    pool = randomizer.get_next_unwatched_episodes()
    if not pool and _bool_setting("include_watched_fallback", True):
        pool = randomizer.get_all_episodes()
    _present_pick(pool, kind="episode")


def _spin_any_episode() -> None:
    unwatched_only = _bool_setting("default_unwatched_only", True)
    episodes = randomizer.get_all_episodes()
    pool = randomizer.filter_items(episodes, unwatched_only=unwatched_only)
    if not pool and unwatched_only and _bool_setting("include_watched_fallback", True):
        pool = episodes
    _present_pick(pool, kind="episode")


def _custom_mood_spin() -> None:
    movies = randomizer.get_movies()
    if not movies:
        DIALOG.ok("What to Watch", "No movies found in your Kodi video library.")
        return

    genres = ["Any Genre"] + sorted(randomizer.get_genres("movie"))
    g_idx = DIALOG.select("Filter by Genre", genres)
    if g_idx < 0:
        return
    genre = None if g_idx == 0 else genres[g_idx]

    rt_labels = ["Any Runtime", "Under 90 min", "Under 120 min", "Under 150 min"]
    rt_vals = [None, 90, 120, 150]
    r_idx = DIALOG.select("Maximum Runtime", rt_labels)
    if r_idx < 0:
        return
    max_minutes = rt_vals[r_idx]

    rat_labels = ["Any Rating", "6.0+ Rating", "7.0+ Rating", "8.0+ Rating"]
    rat_vals = [None, 6.0, 7.0, 8.0]
    q_idx = DIALOG.select("Minimum Rating", rat_labels)
    if q_idx < 0:
        return
    min_rating = rat_vals[q_idx]

    dec_labels = ["Any Decade", "2020s", "2010s", "2000s", "1990s", "1980s", "Classic (<1980)"]
    dec_vals = [None, 2020, 2010, 2000, 1990, 1980, None]
    d_idx = DIALOG.select("Release Decade", dec_labels)
    if d_idx < 0:
        return
    decade = dec_vals[d_idx]

    unwatched = _bool_setting("default_unwatched_only", True)
    pool = randomizer.filter_items(
        movies,
        genre=genre,
        max_minutes=max_minutes,
        min_rating=min_rating,
        decade=decade,
        unwatched_only=unwatched,
    )
    if dec_labels[d_idx] == "Classic (<1980)":
        pool = [m for m in pool if int(m.get("year", 9999) or 9999) < 1980]

    if not pool and unwatched and _bool_setting("include_watched_fallback", True):
        pool = randomizer.filter_items(
            movies,
            genre=genre,
            max_minutes=max_minutes,
            min_rating=min_rating,
            decade=decade,
            unwatched_only=False,
        )
        if dec_labels[d_idx] == "Classic (<1980)":
            pool = [m for m in pool if int(m.get("year", 9999) or 9999) < 1980]

    _present_pick(pool, kind="movie")


def _spin_marathon() -> None:
    episodes = randomizer.get_all_episodes()
    if not episodes:
        DIALOG.ok("Mini-Marathon", "No TV episodes found in your Kodi library.")
        return

    shows = sorted({ep.get("showtitle") for ep in episodes if ep.get("showtitle")})
    options = ["Mix All Shows"] + shows
    idx = DIALOG.select("Pick Show for Mini-Marathon", options)
    if idx < 0:
        return
    show_title = None if idx == 0 else options[idx]
    count = _marathon_count()
    queue = randomizer.build_marathon_queue(episodes, count=count, show_title=show_title)
    if not queue:
        DIALOG.ok("Mini-Marathon", "Could not find episodes for that selection.")
        return

    preview = "\n".join(
        f"• {ep.get('showtitle', '')} S{int(ep.get('season', 0) or 0):02d}E{int(ep.get('episode', 0) or 0):02d} — {ep.get('title', '')}"
        for ep in queue[:5]
    )
    if not DIALOG.yesno(f"Queue {len(queue)} Episodes?", preview):
        return

    playlist = xbmc.PlayList(xbmc.PLAYLIST_VIDEO)
    playlist.clear()
    for ep in queue:
        path = ep.get("file")
        if path:
            li = xbmcgui.ListItem(ep.get("title") or "Episode")
            playlist.add(path, li)
    if playlist.size() > 0:
        xbmc.Player().play(playlist)


def _spin_favourite() -> None:
    favs = randomizer.get_favourites()
    if not favs:
        DIALOG.ok("Random Favourite", "Your Kodi Favourites list is empty.")
        return
    pick = randomizer.pick_random(favs)
    title = pick.get("title") or "Favourite"
    if not DIALOG.yesno("Random Favourite", f"Play or open:\n{title}?"):
        return
    window_param = pick.get("windowparameter")
    window = pick.get("window")
    path = pick.get("path")
    if window and window_param:
        xbmc.executebuiltin(f"ActivateWindow({window},{window_param},return)")
    elif path:
        xbmc.Player().play(path)


def _spin_pvr_channel() -> None:
    channels = randomizer.get_pvr_channels()
    if not channels:
        DIALOG.ok("Random Live TV", "No active PVR TV channels found.")
        return
    pick = randomizer.pick_random(channels)
    name = pick.get("label") or pick.get("channel") or "Channel"
    num = pick.get("channelnumber")
    label = f"{num}. {name}" if num else name
    if DIALOG.yesno("Random Live TV", f"Tune into:\n{label}?"):
        randomizer.jsonrpc("Player.Open", {"item": {"channelid": pick["channelid"]}})


def _spin_in_progress() -> None:
    pool = randomizer.get_in_progress_items()
    if not pool:
        DIALOG.ok("Continue Watching", "No partially watched movies or episodes found.")
        return
    _present_pick(pool, kind="movie")


def _spin_double_feature() -> None:
    unwatched_only = _bool_setting("default_unwatched_only", True)
    movies = randomizer.get_movies()
    pair = randomizer.build_double_feature(movies, max_total_minutes=260, unwatched_only=unwatched_only)
    if len(pair) < 2:
        DIALOG.ok("Double Feature", "Need at least 2 movies in your Kodi library.")
        return
    total_mins = int(round(sum(randomizer.runtime_minutes(m) for m in pair)))
    preview = "\n".join(
        f"• {m.get('title', 'Movie')} ({m.get('year', '')}) — {int(round(randomizer.runtime_minutes(m)))} min"
        for m in pair
    )
    if not DIALOG.yesno("Tonight's Double Feature", f"{preview}\n\nTotal runtime: ~{total_mins} min. Queue both?"):
        return
    playlist = xbmc.PlayList(xbmc.PLAYLIST_VIDEO)
    playlist.clear()
    for m in pair:
        path = m.get("file")
        if path:
            playlist.add(path, xbmcgui.ListItem(m.get("title") or "Movie"))
    if playlist.size() > 0:
        xbmc.Player().play(playlist)


def main() -> None:
    menu = [
        "Quick Spin: Random Unwatched Movie",
        "Quick Spin: Next Unwatched TV Episode",
        "Quick Spin: Any Random TV Episode",
        "Custom Mood Spin (Genre, Runtime, Rating, Decade)",
        "Sitcom / Show Mini-Marathon",
        "Spin a Random Kodi Favourite",
        "Spin a Random Live TV / PVR Channel",
        "Continue Watching Roulette (In-Progress)",
        "Tonight's Double Feature (2-Movie Queue)",
        "Clear Recent Spin History",
    ]
    idx = DIALOG.select("What to Watch", menu)
    if idx == 0:
        _spin_movie_quick()
    elif idx == 1:
        _spin_next_episode()
    elif idx == 2:
        _spin_any_episode()
    elif idx == 3:
        _custom_mood_spin()
    elif idx == 4:
        _spin_marathon()
    elif idx == 5:
        _spin_favourite()
    elif idx == 6:
        _spin_pvr_channel()
    elif idx == 7:
        _spin_in_progress()
    elif idx == 8:
        _spin_double_feature()
    elif idx == 9:
        randomizer.save_state({"recent": [], "excluded": []})
        DIALOG.ok("Spin History Cleared", "Recent spin cooldown history has been reset.")


if __name__ == "__main__":
    main()
