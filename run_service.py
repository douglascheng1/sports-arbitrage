#!/usr/bin/env python3
"""
Sports Arbitrage Service Entry Point

Usage:
    python run_service.py              # Start the scheduler
    python run_service.py --once       # Run a single scan
    python run_service.py --test-alert # Send a test Discord alert
    python run_service.py --init-db    # Initialize the database
"""

import argparse
import sys


def main():
    parser = argparse.ArgumentParser(description='Sports Arbitrage Service')
    parser.add_argument('--once', action='store_true', help='Run a single scan and exit')
    parser.add_argument('--test-alert', action='store_true', help='Send a test Discord alert')
    parser.add_argument('--init-db', action='store_true', help='Initialize the database')
    args = parser.parse_args()

    if args.init_db:
        from services.database import init_db
        init_db()
        print("Database initialized successfully.")
        return

    if args.test_alert:
        from services.alerts import send_test_alert
        success = send_test_alert()
        sys.exit(0 if success else 1)

    if args.once:
        from services.scheduler import run_scan
        from services.database import init_db
        init_db()
        run_scan()
        return

    # Default: start the scheduler
    from services.scheduler import start_scheduler
    start_scheduler()


if __name__ == "__main__":
    main()
