# demo_scan.py
"""
Simple demo to show scanner in action
This creates a minimal test to demonstrate functionality
"""
from component.scanner import GoogleDorkScanner
from data.dorks import get_dorks

class SimpleLogger:
    def info(self, msg):
        print(f"[INFO] {msg}")
    def warning(self, msg):
        print(f"[WARN] {msg}")
    def error(self, msg):
        print(f"[ERROR] {msg}")
    def debug(self, msg):
        pass

def demo():
    print("="*70)
    print("GOOGLE DORKING SCANNER - DEMO")
    print("="*70)
    
    # Setup
    target = "example.com"
    logger = SimpleLogger()
    
    print(f"\n📍 Target: {target}")
    
    # Get dorks
    dorks = get_dorks(target)
    print(f"📝 Total dorks loaded: {len(dorks)}")
    
    # Show some example dorks
    print(f"\n🔍 Example Dorks (first 5):")
    for i, dork in enumerate(dorks[:5], 1):
        print(f"  {i}. [{dork['category']}] {dork['dork']}")
        print(f"     Query: {dork['full_query']}")
    
    print(f"\n💡 Categories scanned:")
    categories = set(d['category'] for d in dorks)
    for cat in sorted(categories):
        count = sum(1 for d in dorks if d['category'] == cat)
        print(f"  - {cat}: {count} dorks")
    
    print("\n" + "="*70)
    print("DEMO COMPLETE!")
    print("="*70)
    print("\nTo run actual scan:")
    print("  GUI:  python main.py")
    print("  CLI:  python main.py --target yoursite.com")
    print("\nRead EXAMPLES.md for more usage examples!")

if __name__ == "__main__":
    demo()
