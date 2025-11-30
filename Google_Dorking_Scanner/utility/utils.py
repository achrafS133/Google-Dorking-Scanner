# utility/utils.py
import logging
import os
import json
import csv
import random
import re
from datetime import datetime

def sanitize_domain_for_path(domain):
    """
    Sanitize domain name to be safe for use in file paths.
    Removes protocol, invalid characters, and normalizes the string.
    """
    # Remove protocol (http://, https://, etc.)
    domain = re.sub(r'^https?://', '', domain)
    # Remove trailing slashes
    domain = domain.rstrip('/')
    # Replace invalid filename characters with underscore
    domain = re.sub(r'[<>:"/\\|?*]', '_', domain)
    return domain

# Setup Logging
def setup_logger(target_domain, output_dir="output"):
    # Create target specific directory
    safe_domain = sanitize_domain_for_path(target_domain)
    target_dir = os.path.join(output_dir, safe_domain)
    if not os.path.exists(target_dir):
        os.makedirs(target_dir)
        
    log_filename = os.path.join(target_dir, "log.txt")
    error_log_filename = os.path.join(target_dir, "error_log.txt")
    
    logger = logging.getLogger("GoogleDorkScanner")
    logger.setLevel(logging.DEBUG)
    
    # Clear existing handlers to avoid duplicates on resume
    if logger.hasHandlers():
        logger.handlers.clear()
    
    # File Handler (Success/Info)
    fh = logging.FileHandler(log_filename, encoding='utf-8')
    fh.setLevel(logging.INFO)
    
    # File Handler (Errors)
    eh = logging.FileHandler(error_log_filename, encoding='utf-8')
    eh.setLevel(logging.ERROR)
    
    # Console Handler
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    fh.setFormatter(formatter)
    eh.setFormatter(formatter)
    ch.setFormatter(formatter)
    
    logger.addHandler(fh)
    logger.addHandler(eh)
    logger.addHandler(ch)
    
    return logger

# User Agents List (Anti-block)
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:90.0) Gecko/20100101 Firefox/90.0",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1"
]

def get_random_user_agent():
    return random.choice(USER_AGENTS)

# Export Functions
def save_result_file(result_item, target_domain, output_dir="output"):
    """
    Appends a single result to the category-specific file in output/<target>/result/
    """
    safe_domain = sanitize_domain_for_path(target_domain)
    target_dir = os.path.join(output_dir, safe_domain, "result")
    if not os.path.exists(target_dir):
        os.makedirs(target_dir)
        
    # Clean category name for filename
    filename = f"{result_item['category']}.txt"
    filepath = os.path.join(target_dir, filename)
    
    with open(filepath, 'a', encoding='utf-8') as f:
        f.write(f"Title: {result_item['title']}\n")
        f.write(f"Link: {result_item['link']}\n")
        f.write(f"Dork: {result_item['dork']}\n")
        f.write("-" * 40 + "\n")

def save_queue(queue, target_domain, output_dir="output"):
    safe_domain = sanitize_domain_for_path(target_domain)
    target_dir = os.path.join(output_dir, safe_domain)
    if not os.path.exists(target_dir):
        os.makedirs(target_dir)
    
    filepath = os.path.join(target_dir, "queue.json")
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(queue, f, indent=4)

def load_queue(target_domain, output_dir="output"):
    safe_domain = sanitize_domain_for_path(target_domain)
    filepath = os.path.join(output_dir, safe_domain, "queue.json")
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None


def load_proxies(filename):
    """
    Loads proxies from a text file (one per line).
    Format: ip:port or user:pass@ip:port
    """
    if not os.path.exists(filename):
        return []
    with open(filename, 'r') as f:
        proxies = [line.strip() for line in f if line.strip()]
    return proxies

def get_random_proxy(proxies_list):
    """
    Returns a proxy dict for requests.
    """
    if not proxies_list:
        return None
    proxy_url = random.choice(proxies_list)
    # Ensure scheme is present
    if not proxy_url.startswith("http"):
        proxy_url = f"http://{proxy_url}"
    return {"http": proxy_url, "https": proxy_url}

# Simple settings persistence
SETTINGS_FILE = "settings.json"

def load_settings():
    """Load application default settings from settings.json if present."""
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_settings(settings: dict) -> bool:
    """Save application default settings to settings.json"""
    try:
        with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(settings, f, indent=4)
        return True
    except Exception:
        return False

