"""
Setup script for initializing the backend project
Creates necessary directories and validates setup
"""

import os
import sys
from pathlib import Path

def create_directories():
    """Create necessary directories"""
    directories = [
        "logs",
        "app/database",
        "app/agents",
        "app/services",
        "app/api/routes",
        "app/utils",
        "app/tasks",
        "tests",
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"[OK] Created directory: {directory}")

def check_env_file():
    """Check if .env file exists"""
    if not Path(".env").exists():
        print("[WARNING] .env file not found")
        print("  Please copy .env.example to .env and configure your API keys")
        return False
    return True

def validate_python_version():
    """Validate Python version"""
    if sys.version_info < (3, 10):
        print(f"[ERROR] Python 3.10+ required, found {sys.version}")
        return False
    print(f"[OK] Python version: {sys.version}")
    return True

def main():
    """Main setup function"""
    print("Setting up News & Media Intelligence Platform Backend...")
    print("-" * 60)
    
    # Validate Python version
    if not validate_python_version():
        sys.exit(1)
    
    # Create directories
    print("\nCreating directories...")
    create_directories()
    
    # Check environment file
    print("\nChecking environment configuration...")
    check_env_file()
    
    print("\n" + "-" * 60)
    print("Setup complete!")
    print("\nNext steps:")
    print("1. Copy .env.example to .env and configure your API keys")
    print("2. Install dependencies: pip install -r requirements.txt")
    print("3. Set up MySQL database (see README.md)")
    print("4. Run the application: python -m app.main")

if __name__ == "__main__":
    main()

