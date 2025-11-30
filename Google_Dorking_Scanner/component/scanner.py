# component/scanner.py
import time
from component.validator import Validator
from component.search_engines import SearchEngine, SearchResult

class GoogleDorkScanner:
    def __init__(self, target: str, logger, search_engine: SearchEngine, deep_scan: bool = False):
        self.target = target
        self.logger = logger
        self.search_engine = search_engine
        self.deep_scan = deep_scan
        self.results = []
        self.paused = False
        self.stopped = False
        self.validator = Validator(logger) if deep_scan else None

    def scan(self, dork_list: list, callback=None):
        """
        Main scan loop.
        """
        self.logger.info(f"Starting scan for target: {self.target} using {type(self.search_engine).__name__}")
        
        for dork_item in dork_list:
            if self.stopped:
                break
            
            while self.paused:
                time.sleep(1)
                if self.stopped:
                    break

            query = dork_item['full_query']
            
            # The search is now delegated to the search engine
            search_results = self.search_engine.search(query)
            
            if search_results:
                processed_results = self._process_search_results(search_results, dork_item)
                if processed_results:
                    self.logger.info(f"Found {len(processed_results)} results for dork: {dork_item['dork']}")
                    self.results.extend(processed_results)
                    if callback:
                        callback(processed_results)
                else:
                    self.logger.info(f"No new results after processing for dork: {dork_item['dork']}")
            else:
                self.logger.info(f"No results returned from search engine for dork: {dork_item['dork']}")

        self.logger.info("Scan completed.")
        return self.results

    def _process_search_results(self, search_results: list[SearchResult], dork_item: dict) -> list:
        """
        Processes the raw search results, validates them, and formats them.
        """
        processed = []
        for result in search_results:
            item = {
                "category": dork_item['category'],
                "dork": dork_item['dork'],
                "title": result.title,
                "link": result.link,
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "status": "Found"
            }
            
            # Deep Scan Validation
            if self.deep_scan and self.validator:
                is_vuln, vuln_type = self.validator.validate(result.link)
                if is_vuln:
                    item['status'] = f"CRITICAL: {vuln_type}"
                else:
                    item['status'] = f"Checked: {vuln_type}"
                    
            processed.append(item)
        return processed

    def stop(self):
        self.stopped = True
        # If the search engine has a stop method, we could call it here.
        # e.g., if hasattr(self.search_engine, 'stop'): self.search_engine.stop()

    def pause(self):
        self.paused = True

    def resume(self):
        self.paused = False
