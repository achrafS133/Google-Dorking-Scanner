# component/search_engines.py
from abc import ABC, abstractmethod
from typing import List
import requests
from bs4 import BeautifulSoup
import time
import random

# Prefer the modern `ddgs` package but fall back to `duckduckgo_search` if available
try:
    from ddgs import DDGS  # New package name
except ImportError:
    try:
        from duckduckgo_search import DDGS  # Legacy package name
    except ImportError:
        DDGS = None

from utility.utils import get_random_user_agent
from utility.proxy_manager import ProxyManager
from component.google_api import GoogleCustomSearchAPI


class SearchResult:
    """A standard class for a single search result."""
    def __init__(self, title: str, link: str, snippet: str = ""):
        self.title = title
        self.link = link
        self.snippet = snippet

    def to_dict(self):
        return {
            "title": self.title,
            "link": self.link,
            "snippet": self.snippet
        }

class SearchEngine(ABC):
    """Abstract base class for all search engines."""
    
    def __init__(self, logger):
        self.logger = logger
        
    @abstractmethod
    def search(self, query: str) -> List[SearchResult]:
        """
        Performs a search and returns a list of SearchResult objects.
        """
        pass

class GoogleScraperSearchEngine(SearchEngine):
    """A search engine that scrapes Google search results."""

    def __init__(self, logger, proxy_manager: ProxyManager):
        super().__init__(logger)
        self.proxy_manager = proxy_manager
        self.session = requests.Session()

    def search(self, query: str) -> List[SearchResult]:
        self.logger.info(f"Searching Google (Scraper) for: {query}")
        html = self._search_google_web(query)
        if html:
            return self._parse_results(html)
        return []

    def _search_google_web(self, query: str):
        base_url = "https://www.google.com/search"
        params = {'q': query, 'num': 10}
        max_retries = 5
        attempts = 0
        
        while attempts < max_retries:
            headers = {
                'User-Agent': get_random_user_agent(),
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'DNT': '1',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
            }

            if not self.proxy_manager.proxies:
                self.logger.warning("Proxy list exhausted. Fetching more...")
                if self.proxy_manager.fetch_proxies() == 0:
                    self.logger.error("Failed to fetch new proxies. Waiting 60s...")
                    time.sleep(60)
            
            current_proxy = self.proxy_manager.get_proxy()
            
            try:
                delay = random.uniform(2, 5)
                time.sleep(delay)

                response = self.session.get(
                    base_url, 
                    params=params, 
                    headers=headers, 
                    proxies=current_proxy,
                    timeout=10
                )

                if response.status_code == 429:
                    self.logger.warning("Proxy blocked (429). Rotating...")
                    self.proxy_manager.remove_proxy(current_proxy)
                    attempts += 1
                    continue
                
                if response.status_code != 200:
                    self.logger.warning(f"HTTP {response.status_code}. Retrying...")
                    attempts += 1
                    continue

                return response.text

            except requests.exceptions.RequestException as e:
                self.logger.error(f"Proxy failed: {e}")
                self.proxy_manager.remove_proxy(current_proxy)
                attempts += 1
        
        self.logger.error(f"Max retries exceeded for dork: {query}")
        return None

    def _parse_results(self, html: str) -> List[SearchResult]:
        if not html:
            return []

        soup = BeautifulSoup(html, 'html.parser')
        found_items = []
        results_containers = soup.find_all('div', class_='g')

        for container in results_containers:
            try:
                link_tag = container.find('a')
                title_tag = container.find('h3')

                if link_tag and title_tag:
                    link = link_tag['href']
                    title = title_tag.get_text()

                    if link.startswith('/') or 'google.com' in link:
                        continue
                    
                    found_items.append(SearchResult(title=title, link=link))
            except Exception as e:
                self.logger.warning(f"Error parsing a search result: {e}. Container: {container}")
                continue
        
        return found_items

class GoogleAPISearchEngine(SearchEngine):
    """A search engine that uses the Google Custom Search API."""

    def __init__(self, logger, api: GoogleCustomSearchAPI):
        super().__init__(logger)
        self.api = api

    def search(self, query: str) -> List[SearchResult]:
        self.logger.info(f"Searching Google (API) for: {query}")
        if not self.api or not self.api.is_configured():
            self.logger.warning("Google API is not configured.")
            return []
            
        api_results = self.api.search(query)
        
        if api_results is None:
            self.logger.warning("API failed or quota exceeded.")
            return []

        return [SearchResult(title=r['title'], link=r['link']) for r in api_results]

class DuckDuckGoSearchEngine(SearchEngine):
    """A search engine that uses DuckDuckGo."""

    def __init__(self, logger):
        super().__init__(logger)
        if DDGS is None:
            raise ImportError("DuckDuckGo dependency not installed. Please run: pip install ddgs")

    def search(self, query: str) -> List[SearchResult]:
        self.logger.info(f"Searching DuckDuckGo for: {query}")
        results = []
        try:
            with DDGS() as ddgs:
                # Note: max_results is a soft limit
                for r in ddgs.text(query, safesearch='off', max_results=10):
                    results.append(SearchResult(title=r['title'], link=r['href'], snippet=r['body']))
        except Exception as e:
            self.logger.error(f"DuckDuckGo search failed: {e}")
        return results
