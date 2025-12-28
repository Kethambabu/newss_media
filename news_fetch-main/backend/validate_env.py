"""
Environment Variable Validation Script
Run this script to validate your .env configuration
"""

import sys
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from app.utils.env_validator import EnvironmentValidator
from app.config import settings


def main():
    """Main validation function"""
    print("\n" + "=" * 60)
    print("Environment Variable Validation")
    print("=" * 60)
    print()
    
    # Check if .env file exists
    env_file = Path(backend_dir / ".env")
    if not env_file.exists():
        print("[ERROR] .env file not found!")
        print()
        print("To fix this:")
        print("1. Copy .env.example to .env:")
        print("   cp .env.example .env")
        print()
        print("2. Edit .env and add your API keys and configuration")
        print()
        return False
    
    print(f"[OK] Found .env file: {env_file}")
    print()
    
    # Run validation
    phase = "phase_1.5"  # Validate up to Phase 1.5
    is_valid, missing_vars, warnings = EnvironmentValidator.validate_all(phase)
    
    # Print results
    if is_valid:
        print("[OK] All required environment variables are set!")
    else:
        print("[ERROR] Missing required environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
            # Provide helpful hints
            if "MYSQL" in var:
                print(f"     -> Set this in .env: {var}=your_value")
            elif "PINECONE" in var:
                print(f"     -> Get API key from: https://www.pinecone.io/")
            elif "OPENROUTER" in var:
                print(f"     -> Get API key from: https://openrouter.ai/")
            elif "NEWS" in var:
                print(f"     -> Get API key from: https://newsapi.org/ or https://newsdata.io/")
    
    if warnings:
        print()
        print("[WARNING] Warnings:")
        for warning in warnings:
            print(f"   - {warning}")
    
    print()
    print("=" * 60)
    print()
    
    # Show current configuration (without sensitive data)
    print("Current Configuration:")
    print(f"  Environment: {settings.environment}")
    print(f"  Server: {settings.server_host}:{settings.server_port}")
    print(f"  MySQL: {settings.mysql_host}:{settings.mysql_port}/{settings.mysql_database}")
    print(f"  Pinecone: {'[OK] Configured' if settings.pinecone_api_key else '[NOT SET]'}")
    print(f"  OpenRouter: {'[OK] Configured' if settings.openrouter_api_key else '[NOT SET]'}")
    print(f"  News API: {'[OK] Configured' if settings.news_api_key else '[NOT SET]'}")
    print()
    
    return is_valid


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n[WARNING] Validation interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n[ERROR] Error during validation: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

