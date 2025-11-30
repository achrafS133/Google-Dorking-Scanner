# utility/dependency_checker.py
import importlib.metadata
import re
import os

def check_dependencies(requirements_filename="requirements.txt"):
    """
    Checks if all dependencies from a requirements file are installed.
    """
    requirements_path = os.path.join(os.path.dirname(__file__), '..', requirements_filename)
    
    try:
        with open(requirements_path, 'r') as f:
            requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]
    except FileNotFoundError:
        print(f"Error: {requirements_path} not found.")
        return False

    missing_packages = []
    for req in requirements:
        # Parse requirement string to get name
        match = re.match(r"([a-zA-Z0-9\-_]+)", req)
        if not match:
            continue
            
        package_name = match.group(1)
        
        try:
            # Normalize name for importlib.metadata (e.g., beautifulsoup4 -> beautifulsoup4)
            normalized_name = package_name.lower().replace('_', '-')
            importlib.metadata.version(normalized_name)
        except importlib.metadata.PackageNotFoundError:
            missing_packages.append(package_name)

    if not missing_packages:
        print("✓ All dependencies are installed.")
        return True
    else:
        print("✗ Missing dependencies found:")
        for pkg in missing_packages:
            print(f"  - {pkg}")
        print(f"\nPlease install them using: pip install -r {requirements_filename}")
        return False
