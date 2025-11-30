# check_setup.py
import sys
import os

# This is a bit of a hack to make sure we can import from the utility directory
# A better solution would be to structure the project as a proper package
sys.path.append(os.path.join(os.path.dirname(__file__), 'utility'))

try:
    from dependency_checker import check_dependencies
except ImportError:
    print("Error: Could not import 'dependency_checker'. Make sure it exists in the 'utility' directory.")
    sys.exit(1)


def main():
    """
    Runs a series of checks to verify that the application is set up correctly.
    """
    print("="*60)
    print("Google Dorking Scanner - Setup Verification")
    print("="*60)
    
    # --- Check 1: Python Dependencies ---
    print("\n[1/1] Checking Python dependencies...")
    
    # The dependency checker looks for requirements.txt in the parent directory of 'utility'
    dependencies_ok = check_dependencies("requirements.txt")
    
    # --- Summary ---
    print("\n" + "="*60)
    print("Verification Summary:")
    
    if dependencies_ok:
        print("  ✓ Python dependencies are installed.")
        print("\nAll checks passed! The application should be ready to run.")
    else:
        print("  ✗ Some Python dependencies are missing.")
        print("\nPlease review the errors above and install the missing packages.")
    
    print("="*60)
    
    sys.exit(0 if dependencies_ok else 1)

if __name__ == "__main__":
    main()
