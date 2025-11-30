# component/search_engine_factory.py
from typing import Optional, List

from .search_engines import GoogleScraperSearchEngine, DuckDuckGoSearchEngine
from .google_api import GoogleCustomSearchAPI
from .google_scraper_async import GoogleScraperAsyncEngine
from utility.proxy_manager import ProxyManager
from utility.utils import load_proxies


def create_engine(engine_name: str, logger, proxy: Optional[str] = None, proxy_file: Optional[str] = None, use_proxies: Optional[str] = None):
    engine_name = (engine_name or "").lower()

    if engine_name == "google_api":
        logger.warning("Google API blocks dorks. Use google_scraper instead.")
        api = GoogleCustomSearchAPI(logger)
        if not api.is_configured():
            logger.error("Google API is not configured. Create config.json first.")
            return None
        # We still return API engine for backward compatibility
        from .search_engines import GoogleAPISearchEngine
        return GoogleAPISearchEngine(logger, api)

    if engine_name in ("google_scraper", "google", "google_async"):
        # New async scraper
        proxies: List[str] = []
        if proxy_file:
            proxies = load_proxies(proxy_file)
        elif proxy:
            proxies = [proxy]
        return GoogleScraperAsyncEngine(logger, use_proxies=use_proxies, proxies=proxies)

    if engine_name == "duckduckgo":
        return DuckDuckGoSearchEngine(logger)

    logger.error(f"Unknown search engine: {engine_name}")
    return None
