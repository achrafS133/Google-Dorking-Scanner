# test_imports.py
"""
Quick test script to verify all imports and basic functionality
"""
import sys

def test_basic_imports():
    """Test that all modules can be imported"""
    print("Testing basic imports...")
    try:
        from component.scanner import GoogleDorkScanner
        from component.validator import Validator
        from component.google_api import GoogleCustomSearchAPI
        from data.dorks import get_dorks, DORKS_CATEGORIES
        from utility.utils import setup_logger, get_random_user_agent
        from utility.proxy_manager import ProxyManager
        print("✓ All component imports successful")
        return True
    except ImportError as e:
        print(f"✗ Import error: {e}")
        return False

def test_dorks_generation():
    """Test dork generation"""
    print("\nTesting dork generation...")
    try:
        from data.dorks import get_dorks
        dorks = get_dorks("example.com")
        print(f"✓ Generated {len(dorks)} dorks")
        print(f"  Sample: {dorks[0]['full_query']}")
        return True
    except Exception as e:
        print(f"✗ Dork generation error: {e}")
        return False

def test_user_agent():
    """Test random user agent"""
    print("\nTesting user agent generation...")
    try:
        from utility.utils import get_random_user_agent
        ua = get_random_user_agent()
        print(f"✓ User agent: {ua[:50]}...")
        return True
    except Exception as e:
        print(f"✗ User agent error: {e}")
        return False

def test_scanner_creation():
    """Test scanner object creation"""
    print("\nTesting scanner creation...")
    try:
        from component.scanner import GoogleDorkScanner
        from component.search_engines import DuckDuckGoSearchEngine
        
        class DummyLogger:
            def info(self, msg): pass
            def warning(self, msg): pass
            def error(self, msg): pass
            def debug(self, msg): pass
        
        logger = DummyLogger()
        search_engine = DuckDuckGoSearchEngine(logger)
        scanner = GoogleDorkScanner("example.com", logger, search_engine)
        print("✓ Scanner object created successfully")
        return True
    except Exception as e:
        print(f"✗ Scanner creation error: {e}")
        return False

if __name__ == "__main__":
    print("="*60)
    print("Google Dorking Scanner - Integration Test")
    print("="*60)
    
    tests = [
        test_basic_imports,
        test_dorks_generation,
        test_user_agent,
        test_scanner_creation
    ]
    
    results = []
    for test in tests:
        results.append(test())
    
    print("\n" + "="*60)
    print(f"Tests passed: {sum(results)}/{len(results)}")
    if all(results):
        print("✓ ALL TESTS PASSED - Application is ready!")
    else:
        print("✗ Some tests failed - check errors above")
    print("="*60)
    
    sys.exit(0 if all(results) else 1)
