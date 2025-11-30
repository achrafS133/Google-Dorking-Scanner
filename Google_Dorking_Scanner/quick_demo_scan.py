# quick_demo_scan.py
"""
Live demo scan on a safe test target
This will show you exactly how the scanner works
"""
from component.scanner import GoogleDorkScanner
from component.search_engines import DuckDuckGoSearchEngine
from data.dorks import get_dorks
import time

class DemoLogger:
    def info(self, msg):
        print(f"ℹ️  {msg}")
    def warning(self, msg):
        print(f"⚠️  {msg}")
    def error(self, msg):
        print(f"❌ {msg}")
    def debug(self, msg):
        pass

def results_callback(results):
    """Called when results are found"""
    for item in results:
        print(f"\n🎯 FOUND!")
        print(f"   Category: {item['category']}")
        print(f"   Title: {item['title']}")
        print(f"   Link: {item['link']}")
        print(f"   Dork: {item['dork']}")

def run_demo_scan():
    print("="*70)
    print("🔍 LIVE DEMO SCAN")
    print("="*70)
    
    # Use a safe test target
    target = "testhtml5.vulnweb.com"  # Public vulnerable test site
    
    print(f"\n📍 Target: {target}")
    print("⚠️  This is a SAFE test site designed for security testing\n")
    
    # Setup
    logger = DemoLogger()
    search_engine = DuckDuckGoSearchEngine(logger)
    scanner = GoogleDorkScanner(target, logger, search_engine)
    
    # Get dorks (but only test first 3 for demo)
    all_dorks = get_dorks(target)
    demo_dorks = all_dorks[:3]  # Just test 3 dorks for demo
    
    print(f"📝 Testing {len(demo_dorks)} dorks (out of {len(all_dorks)} total)")
    print("⏱️  This will take about 20-30 seconds...\n")
    
    for i, dork in enumerate(demo_dorks, 1):
        print(f"[{i}/{len(demo_dorks)}] Testing: {dork['dork']}")
    
    print("\n" + "-"*70)
    print("Starting scan...")
    print("-"*70 + "\n")
    
    # Run the scan
    try:
        results = scanner.scan(demo_dorks, callback=results_callback)
        
        print("\n" + "="*70)
        print("✅ SCAN COMPLETE!")
        print("="*70)
        print(f"\n📊 Total results found: {len(results)}")
        
        if results:
            print("\n📁 Results would be saved to: output/{target}/result/")
        else:
            print("\n💡 No results found (this is normal - Google may block/limit)")
            print("   Try using proxies or API mode for better results!")
            
    except KeyboardInterrupt:
        print("\n\n⚠️  Scan stopped by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
    
    print("\n" + "="*70)
    print("DEMO NOTES:")
    print("="*70)
    print("• Google often blocks/limits scraping - this is NORMAL")
    print("• For real scans, use:")
    print("  - 'Auto Proxies' button in GUI")
    print("  - 'Use API' mode (100 free searches/day)")
    print("  - Your own proxy list")
    print("\n• Full scan tests 28 dorks across 8 categories")
    print("• To run full scan: python main.py --target yoursite.com")
    print("="*70)

if __name__ == "__main__":
    run_demo_scan()
