# component/google_scraper_async.py
import asyncio
import random
import time
import sys
from typing import List, Optional, Tuple
from urllib.parse import urlparse, parse_qs, urlunparse

import aiohttp
from aiohttp.resolver import ThreadedResolver
from bs4 import BeautifulSoup

from .search_engines import SearchEngine, SearchResult
from utility.proxy_manager import ProxyManager
from utility.utils import get_random_user_agent


DEFAULT_HEADERS_BASE = {
    # Core browser-like headers (Chrome-like)
    "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
    "accept-language": "en-US,en;q=0.9",
    "cache-control": "no-cache",
    "pragma": "no-cache",
    "upgrade-insecure-requests": "1",
    "sec-fetch-dest": "document",
    "sec-fetch-mode": "navigate",
    "sec-fetch-site": "same-origin",
    "sec-fetch-user": "?1",
}


def build_headers() -> dict:
    # Rotate UA and common headers each request
    headers = DEFAULT_HEADERS_BASE.copy()
    headers["user-agent"] = get_random_user_agent()
    headers["referer"] = "https://www.google.com/"
    return headers


def clean_google_url(url: str) -> Optional[str]:
    if not url:
        return None
    # Google sometimes returns redirect links like /url?q=https://target&sa=...
    if url.startswith("/url?"):
        try:
            qs = parse_qs(url.split("?", 1)[1])
            if "q" in qs and qs["q"]:
                return qs["q"][0]
        except Exception:
            return None
        return None
    # Remove tracking params from normal links
    try:
        p = urlparse(url)
        clean = p._replace(query="", fragment="")
        return urlunparse(clean)
    except Exception:
        return url


class GoogleScraperAsyncEngine(SearchEngine):
    """
    Asynchronous Google scraper engine using aiohttp.

    Features:
    - Rotating headers and user agents per request
    - Optional proxy rotation per request (auto-fetch available)
    - Retries with exponential backoff and jitter
    - Random delay per query (1–3 seconds)
    - SERP HTML parsing to extract title, link, snippet
    - Dedup and URL cleaning
    """

    BASE_URL = "https://www.google.com/search"

    def __init__(self, logger, use_proxies: Optional[str] = None, proxies: Optional[List[str]] = None, timeout: int = 15, max_retries: int = 4):
        super().__init__(logger)
        self.timeout = timeout
        self.max_retries = max_retries
        self.use_proxies = use_proxies  # None | "auto" | "off"
        self._proxies = proxies or []
        self._proxy_manager: Optional[ProxyManager] = None
        if self.use_proxies == "auto":
            self._proxy_manager = ProxyManager(self.logger)
            try:
                count = self._proxy_manager.fetch_proxies()
                self.logger.info(f"Auto proxies loaded: {count}")
            except Exception as e:
                self.logger.warning(f"Auto proxy load failed: {e}")
        elif proxies:
            # Normalize list (ensure scheme)
            norm = []
            for p in proxies:
                p = p.strip()
                if not p:
                    continue
                if not p.startswith("http") and not p.startswith("socks"):
                    p = f"http://{p}"
                norm.append(p)
            self._proxies = norm

    def _choose_proxy(self) -> Optional[str]:
        # Return a proxy URL string or None
        try:
            if self._proxy_manager and self._proxy_manager.proxies:
                # ProxyManager stores raw host:port. Add scheme if missing
                raw = random.choice(self._proxy_manager.proxies)
                if raw.startswith("http") or raw.startswith("socks"):
                    return raw
                return f"http://{raw}"
            if self._proxies:
                return random.choice(self._proxies)
        except Exception:
            return None
        return None

    async def _fetch(self, session: aiohttp.ClientSession, url: str, params: dict, attempt: int) -> Optional[str]:
        headers = build_headers()
        proxy = self._choose_proxy()
        proxy_arg = proxy  # aiohttp supports http/https; socks requires aiohttp_socks installed
        try:
            async with session.get(url, params=params, headers=headers, proxy=proxy_arg) as resp:
                # Basic block detection
                if resp.status in (301, 302):
                    # Follow handled by aiohttp, but if here, just proceed
                    pass
                if resp.status == 429:
                    self.logger.warning("HTTP 429 Too Many Requests – backing off")
                    return None
                if resp.status >= 400:
                    self.logger.warning(f"HTTP {resp.status} from Google")
                    return None
                text = await resp.text(errors="ignore")
                return text
        except Exception as e:
            self.logger.warning(f"Request error (attempt {attempt}, proxy={proxy}): {e}")
            return None

    def _parse_html(self, html: str) -> List[SearchResult]:
        results: List[SearchResult] = []
        if not html:
            return results
        soup = BeautifulSoup(html, "html.parser")

        # Two common containers: classic 'div.g' and modern 'div.MjjYud'
        containers = []
        containers.extend(soup.select("div.g"))
        containers.extend(soup.select("div.MjjYud"))

        seen = set()
        for c in containers:
            a = c.select_one("div.yuRUbf > a") or c.find("a")
            h3 = c.find("h3")
            if not a or not h3:
                continue
            href = a.get("href")
            link = clean_google_url(href)
            if not link:
                continue
            if any(host in link for host in ["google.com", "webcache.googleusercontent.com"]):
                continue
            if link in seen:
                continue
            seen.add(link)

            title = h3.get_text(strip=True) if h3 else link
            snippet_tag = c.select_one("div.VwiC3b, div.IsZvec, span.aCOpRe, div.NJo7tc")
            snippet = snippet_tag.get_text(" ", strip=True) if snippet_tag else ""
            results.append(SearchResult(title=title, link=link, snippet=snippet))
        return results

    async def _async_search_once(self, query: str) -> List[SearchResult]:
        params = {
            "q": query,
            "num": "10",
            "hl": "en",
            "safe": "off",
        }
        # Ensure Windows uses SelectorEventLoop if needed
        if sys.platform.startswith("win"):
            try:
                asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
            except Exception:
                pass
        timeout = aiohttp.ClientTimeout(total=self.timeout)
        # Use threaded DNS resolver to avoid aiodns limitations on Windows
        connector = aiohttp.TCPConnector(ssl=False, resolver=ThreadedResolver())
        async with aiohttp.ClientSession(timeout=timeout, connector=connector) as session:
            backoff = 1.0
            for attempt in range(1, self.max_retries + 1):
                html = await self._fetch(session, self.BASE_URL, params, attempt)
                if html:
                    parsed = self._parse_html(html)
                    if parsed:
                        return parsed
                # backoff with jitter
                sleep_for = backoff + random.uniform(0.25, 0.75)
                await asyncio.sleep(sleep_for)
                backoff = min(backoff * 2, 8)
        return []

    def search(self, query: str) -> List[SearchResult]:
        # Random polite delay per query
        delay = random.uniform(1.0, 3.0)
        time.sleep(delay)
        try:
            return asyncio.run(self._async_search_once(query))
        except RuntimeError:
            # If already inside an event loop (rare in our CLI), create a new loop
            loop = asyncio.new_event_loop()
            try:
                return loop.run_until_complete(self._async_search_once(query))
            finally:
                loop.close()
        except Exception as e:
            self.logger.error(f"Async search failed: {e}")
            return []
