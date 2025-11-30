# utility/proxy_manager.py
import requests
import random
import logging

class ProxyManager:
    def __init__(self, logger=None):
        self.proxies = []
        self.logger = logger or logging.getLogger("ProxyManager")
        self.api_url = "https://api.proxyscrape.com/v2/?request=getproxies&protocol=http&timeout=10000&country=all&ssl=all&anonymity=all"

    def fetch_proxies(self):
        """
        Downloads fresh proxies from ProxyScrape.
        """
        try:
            self.logger.info("Fetching fresh proxies...")
            response = requests.get(self.api_url, timeout=10)
            if response.status_code == 200:
                proxy_list = response.text.splitlines()
                # Filter empty lines
                self.proxies = [p.strip() for p in proxy_list if p.strip()]
                self.logger.info(f"Successfully fetched {len(self.proxies)} proxies.")
                return len(self.proxies)
        except Exception as e:
            self.logger.error(f"Failed to fetch proxies: {e}")
        return 0

    def load_from_file(self, filename):
        try:
            with open(filename, 'r') as f:
                self.proxies = [line.strip() for line in f if line.strip()]
            return len(self.proxies)
        except Exception as e:
            self.logger.error(f"Error loading proxies: {e}")
            return 0

    def get_proxy(self):
        """
        Returns a random proxy dict.
        """
        if not self.proxies:
            return None
        
        proxy_url = random.choice(self.proxies)
        if not proxy_url.startswith("http"):
            proxy_url = f"http://{proxy_url}"
            
        return {"http": proxy_url, "https": proxy_url}

    def remove_proxy(self, proxy_dict):
        """
        Removes a bad proxy from the list.
        """
        if not proxy_dict:
            return

        # Extract IP:Port from dict
        url = proxy_dict.get("http", "").replace("http://", "")
        
        if url in self.proxies:
            self.proxies.remove(url)
            # self.logger.debug(f"Removed bad proxy: {url}. Remaining: {len(self.proxies)}")
