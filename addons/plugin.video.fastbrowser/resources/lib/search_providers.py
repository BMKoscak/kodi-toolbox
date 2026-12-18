# -*- coding: utf-8 -*-
"""Web search providers (Google Custom Search API, DuckDuckGo Lite HTML, SearXNG)."""

import html
from html.parser import HTMLParser
import json
import re
import urllib.error
import urllib.parse
import urllib.request


USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)

CAPTCHA_MARKERS = (
    "captcha",
    "verify you are human",
    "unusual traffic",
    "cloudflare",
    "cf-turnstile",
    "hcaptcha",
    "recaptcha",
    "bot check",
)


class _DDGLiteParser(HTMLParser):
    """Parse DuckDuckGo Lite / HTML search results without external dependencies."""

    def __init__(self):
        super().__init__()
        self.results = []
        self._in_result_link = False
        self._in_snippet = False
        self._cur_title = []
        self._cur_href = ""
        self._cur_snippet = []

    def handle_starttag(self, tag, attrs):
        attr_map = dict(attrs)
        cls = attr_map.get("class", "")
        if tag == "a" and ("result-link" in cls or "result__a" in cls):
            self._in_result_link = True
            self._cur_title = []
            self._cur_href = attr_map.get("href", "")
        elif tag in ("td", "a", "div", "span") and ("result-snippet" in cls or "result__snippet" in cls):
            self._in_snippet = True
            self._cur_snippet = []

    def handle_endtag(self, tag):
        if tag == "a" and self._in_result_link:
            self._in_result_link = False
            title = html.unescape("".join(self._cur_title)).strip()
            href = _unwrap_ddg_href(self._cur_href)
            if title and href.startswith(("http://", "https://")):
                self.results.append({"title": title, "url": href, "snippet": ""})
        elif self._in_snippet and tag in ("td", "a", "div", "span"):
            self._in_snippet = False
            snippet = re.sub(r"\s+", " ", html.unescape("".join(self._cur_snippet))).strip()
            if self.results and not self.results[-1]["snippet"]:
                self.results[-1]["snippet"] = snippet

    def handle_data(self, data):
        if self._in_result_link:
            self._cur_title.append(data)
        elif self._in_snippet:
            self._cur_snippet.append(data)


def _unwrap_ddg_href(href: str) -> str:
    if not href:
        return ""
    if href.startswith("//"):
        href = "https:" + href
    parsed = urllib.parse.urlparse(href)
    if "duckduckgo.com" in parsed.netloc and parsed.path.startswith("/l/"):
        qs = urllib.parse.parse_qs(parsed.query)
        if "uddg" in qs and qs["uddg"]:
            return qs["uddg"][0]
    return href


def _has_anti_bot_gate(status_code: int, body_text: str) -> bool:
    if status_code in (403, 429):
        return True
    sample = body_text[:8000].lower()
    return any(m in sample for m in CAPTCHA_MARKERS)


def parse_google_cse_json(raw_json: str) -> list:
    data = json.loads(raw_json)
    results = []
    for item in data.get("items", []):
        link = item.get("link", "")
        if link:
            results.append(
                {
                    "title": item.get("title") or link,
                    "url": link,
                    "snippet": item.get("snippet") or "",
                    "provider": "Google",
                }
            )
    return results


def parse_searxng_json(raw_json: str) -> list:
    data = json.loads(raw_json)
    results = []
    for item in data.get("results", []):
        link = item.get("url", "")
        if link:
            results.append(
                {
                    "title": item.get("title") or link,
                    "url": link,
                    "snippet": item.get("content") or "",
                    "provider": "SearXNG",
                }
            )
    return results


def parse_ddg_html(raw_html: str) -> list:
    parser = _DDGLiteParser()
    parser.feed(raw_html)
    for r in parser.results:
        r["provider"] = "Web Search"
    return parser.results


def _fetch_text(url: str, timeout: int = 12, data: bytes = None) -> tuple:
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "User-Agent": USER_AGENT,
            "Accept-Language": "en-US,en;q=0.9",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = getattr(resp, "status", 200)
            body = resp.read(1024 * 1024).decode("utf-8", errors="replace")
            return status, body
    except urllib.error.HTTPError as err:
        body = ""
        try:
            body = err.read(65536).decode("utf-8", errors="replace")
        except Exception:
            pass
        return err.code, body


def search_google_cse(query: str, api_key: str, cx: str, safe: str = "medium", timeout: int = 12) -> dict:
    safe_map = {"off": "off", "moderate": "medium", "strict": "high"}
    params = urllib.parse.urlencode(
        {
            "key": api_key,
            "cx": cx,
            "q": query,
            "safe": safe_map.get(safe.lower(), "medium"),
            "num": 10,
        }
    )
    status, body = _fetch_text(f"https://www.googleapis.com/customsearch/v1?{params}", timeout=timeout)
    if status != 200:
        return {"results": [], "blocked": False, "error": f"Google API returned HTTP {status}"}
    return {"results": parse_google_cse_json(body), "blocked": False, "error": ""}


def search_searxng(query: str, base_url: str, timeout: int = 12) -> dict:
    endpoint = base_url.rstrip("/") + "/search?" + urllib.parse.urlencode({"q": query, "format": "json"})
    status, body = _fetch_text(endpoint, timeout=timeout)
    if _has_anti_bot_gate(status, body):
        return {"results": [], "blocked": True, "error": f"SearXNG endpoint returned anti-bot/HTTP {status}."}
    if status != 200:
        return {"results": [], "blocked": False, "error": f"SearXNG returned HTTP {status}"}
    return {"results": parse_searxng_json(body), "blocked": False, "error": ""}


def search_ddg_lite(query: str, timeout: int = 12) -> dict:
    payload = urllib.parse.urlencode({"q": query}).encode("utf-8")
    status, body = _fetch_text("https://lite.duckduckgo.com/lite/", timeout=timeout, data=payload)
    if _has_anti_bot_gate(status, body):
        return {
            "results": [],
            "blocked": True,
            "error": (
                "Search provider returned an anti-bot or rate-limit gate. "
                "Configure your free Google Custom Search API key or a SearXNG URL in addon settings."
            ),
        }
    if status != 200:
        return {"results": [], "blocked": False, "error": f"Web search returned HTTP {status}"}
    return {"results": parse_ddg_html(body), "blocked": False, "error": ""}


def search_web(query: str, settings: dict) -> dict:
    """Execute search according to addon settings without ever bypassing anti-bot gates."""
    mode = int(settings.get("search_engine", 0) or 0)
    api_key = (settings.get("google_api_key") or "").strip()
    cx = (settings.get("google_cx") or "").strip()
    searxng_url = (settings.get("searxng_url") or "").strip()
    safe_idx = int(settings.get("safe_search", 1) or 1)
    safe_str = ["off", "moderate", "strict"][min(2, max(0, safe_idx))]
    timeout = int(settings.get("request_timeout", 12) or 12)

    if mode == 1:  # Explicit Google Custom Search API
        if not (api_key and cx):
            return {
                "results": [],
                "blocked": False,
                "error": "Set both Google Custom Search API Key and Engine ID (cx) in Settings.",
            }
        return search_google_cse(query, api_key, cx, safe=safe_str, timeout=timeout)

    if mode == 3:  # Explicit SearXNG
        if not searxng_url:
            return {"results": [], "blocked": False, "error": "Set your SearXNG base URL in Settings."}
        return search_searxng(query, searxng_url, timeout=timeout)

    if mode == 2:  # Explicit DuckDuckGo Lite
        return search_ddg_lite(query, timeout=timeout)

    # Auto mode: prefer Google CSE if configured, else SearXNG if configured, else DuckDuckGo Lite
    if api_key and cx:
        res = search_google_cse(query, api_key, cx, safe=safe_str, timeout=timeout)
        if res["results"] or not res["error"]:
            return res
    if searxng_url:
        res = search_searxng(query, searxng_url, timeout=timeout)
        if res["results"]:
            return res
    return search_ddg_lite(query, timeout=timeout)
