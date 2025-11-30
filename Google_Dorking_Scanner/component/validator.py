# component/validator.py
import requests
import re
from utility.utils import get_random_user_agent

class Validator:
    def __init__(self, logger):
        self.logger = logger
        self.session = requests.Session()
        
        # Regex patterns for sensitive data
        self.patterns = {
            "AWS API Key": r"AKIA[0-9A-Z]{16}",
            "Generic API Key": r"(api_key|apikey|access_token)[\s:=]+([a-zA-Z0-9\-_]{20,})",
            "DB Password": r"(DB_PASSWORD|DB_PASS|db_password)[\s:=]+([^\s]+)",
            "Private Key": r"-----BEGIN PRIVATE KEY-----",
            "Environment File": r"DB_HOST|DB_USERNAME|APP_KEY"
        }

    def validate(self, url):
        """
        Visits the URL and checks for sensitive content.
        Returns: (is_vulnerable, detected_type)
        """
        try:
            headers = {'User-Agent': get_random_user_agent()}
            # Stream=True to avoid downloading massive files, just check first chunk
            response = self.session.get(url, headers=headers, timeout=10, stream=True)
            
            if response.status_code != 200:
                return False, "Unreachable"

            # Read first 10KB
            content = ""
            for chunk in response.iter_content(chunk_size=1024):
                content += chunk.decode('utf-8', errors='ignore')
                if len(content) > 10240:
                    break
            
            # Check patterns
            for name, pattern in self.patterns.items():
                if re.search(pattern, content, re.IGNORECASE):
                    return True, name
            
            return False, "Safe"

        except Exception as e:
            # self.logger.error(f"Validation error for {url}: {e}")
            return False, "Error"
