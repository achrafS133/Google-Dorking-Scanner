# main.py
import argparse
import sys
import os
import json
import csv

# Component imports
from component.scanner import GoogleDorkScanner
from component.search_engines import (GoogleScraperSearchEngine, 
                                    GoogleAPISearchEngine, 
                                    DuckDuckGoSearchEngine)
from component.google_api import GoogleCustomSearchAPI
from component.search_engine_factory import create_engine

# Data and Utility imports
from data.dorks import get_dorks, DORKS_CATEGORIES
from utility.utils import setup_logger, save_result_file, load_queue, save_queue, load_proxies, load_settings, save_settings, sanitize_domain_for_path
from utility.proxy_manager import ProxyManager


def main():
    parser = argparse.ArgumentParser(description="Google Dorking Scanner - Automated Vulnerability Finder")
    
    # Core arguments
    parser.add_argument("--target", "-u", help="Target domain (e.g., example.com)", required=False)
    parser.add_argument("--gui", "-g", help="Launch GUI mode", action="store_true")
    
    # Engine selection
    parser.add_argument("--engine", "-e", help="Search engine to use (recommended: google_scraper)", 
                        choices=["google", "google_api", "duckduckgo", "google_scraper"], default=None)
    parser.add_argument("--api", "-a", help="DEPRECATED: Use --engine google_api instead. Use Google Custom Search API", action="store_true")

    # Scanning options
    parser.add_argument("--proxy", "-p", help="Single Proxy URL (e.g., http://127.0.0.1:8080)", default=None)
    parser.add_argument("--proxy-file", "-pf", help="File containing list of proxies", default=None)
    parser.add_argument("--use-proxies", help="Proxy usage mode: auto (rotate), off (default), or leave empty to use provided list", default="off")
    parser.add_argument("--resume", "-r", help="Resume scan for target", action="store_true")
    parser.add_argument("--deep", "-d", help="Enable deep scanning (vulnerability validation)", action="store_true")
    parser.add_argument("--save-defaults", help="Save provided options as new defaults (engine, proxy-file, deep)", action="store_true")

    # Dork selection controls
    parser.add_argument("--categories", "-c", help="Comma-separated list of categories to include (e.g., exposed_env,admin)", default=None)
    parser.add_argument("--limit", "-l", type=int, help="Limit total number of dorks to scan (after filtering)", default=None)
    parser.add_argument("--list-categories", help="List available dork categories and exit", action="store_true")
    
    args = parser.parse_args()

    # --- GUI Mode ---
    if args.gui or len(sys.argv) == 1:
        try:
            from ui.gui import run_gui
            run_gui()
        except ImportError as e:
            print(f"Error importing GUI: {e}")
            print("Make sure PySide6 is installed: pip install PySide6")
        return

    # List categories and exit
    if args.list_categories:
        print("Available categories:")
        for name in DORKS_CATEGORIES.keys():
            print(f"- {name}")
        return

    # Load settings and apply defaults where CLI flags are not provided
    settings = load_settings()
    engine = args.engine or settings.get("engine", "duckduckgo")
    proxy_file = args.proxy_file or settings.get("proxy_file")
    deep_mode = args.deep or settings.get("deep", False)

    # Persist defaults if requested
    if args.save_defaults:
        new_settings = {
            "engine": engine,
            "proxy_file": proxy_file,
            "deep": deep_mode
        }
        save_settings(new_settings)

    # --- CLI Mode ---
    if not args.target:
        print("Error: --target is required for CLI mode.")
        return

    logger = setup_logger(args.target)
    logger.info("Starting CLI Mode...")
    
    # Handle deprecated --api flag
    if args.api:
        logger.warning("The --api flag is deprecated. Please use '--engine google_api' in the future.")
        args.engine = "google_api"

    # --- Search Engine Setup ---
    search_engine = None
    engine_name = engine or "google_scraper"
    
    logger.info(f"Using search engine: {engine_name}")

    # Warn if user chose API
    if engine_name == "google_api":
        logger.warning("Google API blocks dorks. Use google_scraper instead.")

    # Create engine via factory (supports google_scraper, google, duckduckgo, google_api)
    search_engine = create_engine(engine_name, logger, proxy=args.proxy, proxy_file=proxy_file, use_proxies=args.use_proxies)
    if search_engine is None:
        return

    # --- Dork Loading ---
    dorks = []
    if args.resume:
        dorks = load_queue(args.target)
        if dorks:
            logger.info(f"Resuming scan for {args.target} with {len(dorks)} dorks remaining.")
        else:
            logger.info("No saved queue found. Starting fresh.")
            dorks = get_dorks(args.target)
    else:
        dorks = get_dorks(args.target)

    # Apply category filtering if requested
    if args.categories:
        wanted = {c.strip().lower() for c in args.categories.split(',') if c.strip()}
        before = len(dorks)
        dorks = [d for d in dorks if d.get('category', '').lower() in wanted]
        logger.info(f"Category filter applied: {sorted(wanted)} -> {len(dorks)}/{before} dorks")
        # warn if unknown category names provided
        known = {k.lower() for k in DORKS_CATEGORIES.keys()}
        unknown = wanted - known
        if unknown:
            logger.warning(f"Unknown categories ignored: {sorted(list(unknown))}")

    # Apply limit if requested
    if args.limit is not None and args.limit >= 0:
        before = len(dorks)
        dorks = dorks[:args.limit]
        logger.info(f"Limit applied: {len(dorks)}/{before} dorks")
    
    # --- Scanner Initialization and Execution ---
    scanner = GoogleDorkScanner(args.target, logger, search_engine, deep_scan=args.deep)
    
    logger.info(f"Target: {args.target}")
    logger.info(f"Loaded {len(dorks)} dorks to scan.")
    logger.info("Starting scan (Press Ctrl+C to stop)...")
    
    def cli_callback(results):
        for item in results:
            save_result_file(item, args.target)
            logger.info(f"Found: {item['title']} - {item['link']}")

    try:
        # We need to manually iterate to save queue state in CLI too
        remaining_dorks = dorks.copy()
        for i, item in enumerate(dorks):
            save_queue(remaining_dorks[i:], args.target)
            scanner.scan([item], callback=cli_callback)
            
    except KeyboardInterrupt:
        logger.warning("Scan interrupted by user.")
    
    logger.info("Scan finished.")
    logger.info(f"Results saved to output/{args.target}/")

    # Export aggregated results to JSON and CSV
    all_results = getattr(scanner, 'results', [])
    try:
        safe_domain = sanitize_domain_for_path(args.target)
        result_dir = os.path.join("output", safe_domain, "result")
        os.makedirs(result_dir, exist_ok=True)

        # JSON export
        json_path = os.path.join(result_dir, "results.json")
        with open(json_path, 'w', encoding='utf-8') as jf:
            json.dump(all_results, jf, indent=2, ensure_ascii=False)

        # CSV export
        csv_path = os.path.join(result_dir, "results.csv")
        fieldnames = ["category", "dork", "title", "link", "timestamp", "status"]
        with open(csv_path, 'w', newline='', encoding='utf-8') as cf:
            writer = csv.DictWriter(cf, fieldnames=fieldnames)
            writer.writeheader()
            for row in all_results:
                writer.writerow({k: row.get(k, "") for k in fieldnames})
        logger.info(f"Also exported JSON and CSV to output/{safe_domain}/result/")
    except Exception as ex:
        logger.error(f"Failed to export JSON/CSV: {ex}")

if __name__ == "__main__":
    main()

