#!/usr/bin/env python3
"""
Setup script for Sports Arbitrage Platform.
Run this to check your environment and configure the application.
"""

import os
import sys
import subprocess
from pathlib import Path

# Colors for terminal output
class Colors:
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}\n")

def print_ok(text):
    print(f"{Colors.GREEN}[OK]{Colors.END} {text}")

def print_warn(text):
    print(f"{Colors.YELLOW}[WARN]{Colors.END} {text}")

def print_error(text):
    print(f"{Colors.RED}[ERROR]{Colors.END} {text}")

def print_info(text):
    print(f"{Colors.BLUE}[INFO]{Colors.END} {text}")

def check_python():
    """Check Python version."""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 9:
        print_ok(f"Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print_error(f"Python {version.major}.{version.minor} (need 3.9+)")
        return False

def check_node():
    """Check Node.js version."""
    try:
        result = subprocess.run(['node', '--version'], capture_output=True, text=True)
        version = result.stdout.strip()
        major = int(version.replace('v', '').split('.')[0])
        if major >= 20:
            print_ok(f"Node.js {version}")
            return True
        else:
            print_warn(f"Node.js {version} (need v20+ for frontend)")
            print_info("  Download from: https://nodejs.org/")
            return False
    except FileNotFoundError:
        print_error("Node.js not installed (need v20+ for frontend)")
        print_info("  Download from: https://nodejs.org/")
        return False

def check_env_file():
    """Check if .env file exists and has required variables."""
    env_path = Path('.env')
    if not env_path.exists():
        print_warn(".env file not found")
        print_info("  Run: cp .env.example .env")
        return False

    # Load and check actual environment values
    from dotenv import load_dotenv
    load_dotenv()

    required = ['ODDS_API_KEY']
    optional = ['SUPABASE_URL', 'SUPABASE_SERVICE_KEY', 'DISCORD_WEBHOOK_URL']

    missing_required = []
    missing_optional = []

    for var in required:
        val = os.getenv(var, '')
        if not val or val.startswith('your_'):
            missing_required.append(var)

    for var in optional:
        val = os.getenv(var, '')
        if not val or val.startswith('your_') or 'YOUR_PROJECT' in val:
            missing_optional.append(var)

    if missing_required:
        print_error(f".env missing required: {', '.join(missing_required)}")
        return False
    else:
        print_ok(".env file configured")

    if missing_optional:
        print_warn(f".env missing optional: {', '.join(missing_optional)}")
        if 'SUPABASE_URL' in missing_optional:
            print_info("  Supabase not configured - will use local SQLite")
        if 'DISCORD_WEBHOOK_URL' in missing_optional:
            print_info("  Discord not configured - alerts disabled")

    return True

def check_dependencies():
    """Check if Python dependencies are installed."""
    try:
        import requests
        import sqlalchemy
        import apscheduler
        print_ok("Python dependencies installed")
        return True
    except ImportError as e:
        print_error(f"Missing Python dependency: {e.name}")
        print_info("  Run: pip install -r requirements.txt")
        return False

def check_supabase():
    """Check Supabase connection."""
    try:
        from supabase import create_client
        url = os.getenv('SUPABASE_URL')
        key = os.getenv('SUPABASE_SERVICE_KEY')

        if not url or not key or 'YOUR' in url:
            print_warn("Supabase not configured")
            return False

        client = create_client(url, key)
        # Try a simple query
        result = client.table('sports').select('id').limit(1).execute()
        print_ok("Supabase connection working")
        return True
    except Exception as e:
        print_error(f"Supabase connection failed: {e}")
        return False

def check_odds_api():
    """Check Odds API key."""
    from dotenv import load_dotenv
    load_dotenv()

    key = os.getenv('ODDS_API_KEY')
    if not key or key == 'your_odds_api_key_here':
        print_error("ODDS_API_KEY not set")
        print_info("  Get a key from: https://the-odds-api.com/")
        return False

    # Test the key
    import requests
    try:
        resp = requests.get(
            'https://api.the-odds-api.com/v4/sports',
            params={'apiKey': key},
            timeout=10
        )
        if resp.status_code == 200:
            remaining = resp.headers.get('x-requests-remaining', '?')
            print_ok(f"Odds API key valid ({remaining} credits remaining)")
            return True
        elif resp.status_code == 401:
            print_error("Odds API key invalid")
            return False
        else:
            print_warn(f"Odds API returned status {resp.status_code}")
            return False
    except Exception as e:
        print_error(f"Odds API check failed: {e}")
        return False

def check_discord():
    """Check Discord webhook."""
    from dotenv import load_dotenv
    load_dotenv()

    url = os.getenv('DISCORD_WEBHOOK_URL')
    if not url or 'your_webhook' in url:
        print_warn("Discord webhook not configured (alerts disabled)")
        return False

    print_ok("Discord webhook configured")
    return True

def init_local_db():
    """Initialize local SQLite database."""
    try:
        from services.database import init_db
        init_db()
        print_ok("Local database initialized")
        return True
    except Exception as e:
        print_error(f"Database init failed: {e}")
        return False

def run_test_scan():
    """Run a test scan."""
    print_info("Running test scan (this may take a minute)...")
    try:
        result = subprocess.run(
            [sys.executable, 'run_service.py', '--once'],
            capture_output=True,
            text=True,
            timeout=180
        )
        if result.returncode == 0:
            # Count opportunities found
            if 'opportunities' in result.stdout.lower():
                print_ok("Test scan completed successfully")
                return True
            else:
                print_ok("Test scan completed")
                return True
        else:
            print_error("Test scan failed")
            print(result.stderr[:500] if result.stderr else result.stdout[:500])
            return False
    except subprocess.TimeoutExpired:
        print_error("Test scan timed out")
        return False
    except Exception as e:
        print_error(f"Test scan error: {e}")
        return False

def main():
    print_header("Sports Arbitrage Platform - Setup Check")

    # Load environment
    from dotenv import load_dotenv
    load_dotenv()

    results = {}

    # Check environment
    print_header("Environment")
    results['python'] = check_python()
    results['node'] = check_node()
    results['env'] = check_env_file()
    results['deps'] = check_dependencies()

    # Check services
    print_header("Services")
    results['odds_api'] = check_odds_api()
    results['discord'] = check_discord()
    results['supabase'] = check_supabase()

    # Initialize
    print_header("Initialization")
    results['db'] = init_local_db()

    # Summary
    print_header("Summary")

    critical_ok = results['python'] and results['env'] and results['deps'] and results['odds_api']

    if critical_ok:
        print_ok("Backend ready to run!")
        print_info("  Start scheduler: python run_service.py")
        print_info("  Single scan:     python run_service.py --once")
        print_info("  Test alerts:     python run_service.py --test-alert")
    else:
        print_error("Backend not ready - fix errors above")

    if not results['node']:
        print_warn("Frontend requires Node.js v20+")
        print_info("  1. Install Node.js from https://nodejs.org/")
        print_info("  2. cd frontend && npm install")
        print_info("  3. npm run dev")

    if not results['supabase']:
        print_warn("Supabase not configured - using local SQLite")
        print_info("  For production, set up Supabase:")
        print_info("  1. Create project at https://supabase.com")
        print_info("  2. Run migration in SQL Editor")
        print_info("  3. Add SUPABASE_URL and SUPABASE_SERVICE_KEY to .env")

    # Offer to run test scan
    if critical_ok:
        print()
        response = input("Run a test scan now? [y/N] ").strip().lower()
        if response == 'y':
            print()
            run_test_scan()

    print()

if __name__ == "__main__":
    main()
