# component/google_api.py
import requests
import json
import os

class GoogleCustomSearchAPI:
    def __init__(self, logger, api_key=None, cx=None):
        self.logger = logger
        self.api_key = api_key
        self.cx = cx
        self.base_url = "https://www.googleapis.com/customsearch/v1"
        self.daily_quota = 100
        self.queries_used = 0
        self.config_path = None
        
        # Load config if not provided
        if not api_key or not cx:
            self.load_config()
    
    def load_config(self):
        """Load API credentials from config.json (robust path resolution)"""
        candidates = []
        # Current working directory
        candidates.append(os.path.join(os.getcwd(), "config.json"))
        candidates.append(os.path.join(os.getcwd(), "google_api.json"))
        # Project root (one level above this file's directory)
        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        candidates.append(os.path.join(project_root, "config.json"))
        candidates.append(os.path.join(project_root, "google_api.json"))
        
        for path in candidates:
            if os.path.exists(path):
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        config = json.load(f)
                        self.api_key = config.get('api_key')
                        self.cx = config.get('cx')
                        self.config_path = path
                        self.logger.info(f"Loaded API credentials from {os.path.basename(path)}")
                        return True
                except Exception as e:
                    self.logger.error(f"Failed to load config from {path}: {e}")
                    # continue to next candidate
        return False
    
    def save_config(self, api_key, cx):
        """Save API credentials to config.json"""
        config = {
            "api_key": api_key,
            "cx": cx
        }
        try:
            # Determine save path (prefer detected project root)
            if self.config_path:
                save_path = self.config_path
            else:
                project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
                save_path = os.path.join(project_root, "config.json")
            with open(save_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4)
            self.api_key = api_key
            self.cx = cx
            self.config_path = save_path
            self.logger.info(f"API credentials saved successfully to {save_path}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to save config: {e}")
            return False
    
    def is_configured(self):
        """Check if API is properly configured"""
        return bool(self.api_key and self.cx)
    
    def search(self, query):
        """
        Perform a Google search using Custom Search API.
        Returns list of result dicts: [{"title": "...", "link": "..."}]
        """
        if not self.is_configured():
            self.logger.error("API not configured. Please setup API key and CX.")
            return None
        
        if self.queries_used >= self.daily_quota:
            self.logger.warning(f"Daily API quota ({self.daily_quota}) exceeded. Switch to proxy mode.")
            return None
        
        params = {
            'key': self.api_key,
            'cx': self.cx,
            'q': query,
            'num': 10
        }
        
        try:
            response = requests.get(self.base_url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                self.queries_used += 1
                
                results = []
                for item in data.get('items', []):
                    results.append({
                        'title': item.get('title', ''),
                        'link': item.get('link', '')
                    })
                
                self.logger.info(f"API: Found {len(results)} results. Quota: {self.queries_used}/{self.daily_quota}")
                return results
            
            elif response.status_code == 429:
                self.logger.error("API quota exceeded for today.")
                self.queries_used = self.daily_quota
                return None
            
            else:
                self.logger.error(f"API error {response.status_code}: {response.text}")
                return None
                
        except Exception as e:
            self.logger.error(f"API request failed: {e}")
            return None
