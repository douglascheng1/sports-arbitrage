"""
Scheduler service for running periodic odds scans.
Supports both local SQLite (development) and Supabase (production).
"""

import os
import sys
from datetime import datetime, timedelta
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.interval import IntervalTrigger

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import config
from services.alerts import DiscordAlert

# Determine storage backend
USE_SUPABASE = bool(os.getenv('SUPABASE_URL')) and bool(os.getenv('SUPABASE_SERVICE_KEY'))

if USE_SUPABASE:
    print("Using Supabase for storage")
else:
    print("Using local SQLite for storage")


def run_scan():
    """Run a full odds scan and process results."""
    print(f"\n{'='*60}")
    print(f"STARTING SCAN - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")

    scan_started = datetime.utcnow()
    alerts_sent = 0
    error_message = None

    try:
        # Import here to avoid circular imports
        from best_lines import BestLinesFinder

        # Run the scanner
        finder = BestLinesFinder(sports=config.SPORTS_LIST, include_sportsbooks=True)
        finder.fetch_all()
        best = finder.find_best_lines()
        arbs = finder.check_arbitrage(best)

        # Filter by minimum margin
        significant_arbs = [a for a in arbs if a['margin'] >= config.MIN_ARB_MARGIN]

        print(f"\nFound {len(arbs)} total opportunities, {len(significant_arbs)} above {config.MIN_ARB_MARGIN}% threshold")

        # Store results
        if USE_SUPABASE:
            alerts_sent = _store_supabase(finder.events, best, significant_arbs)
        else:
            alerts_sent = _store_local(significant_arbs)

        # Send summary if webhook configured
        alert_service = DiscordAlert()
        if config.DISCORD_WEBHOOK_URL:
            alert_service.send_scan_summary({
                'sports': config.SPORTS_LIST,
                'opportunities': significant_arbs,
                'credits_used': 3
            })

        print(f"\nScan complete. {alerts_sent} alerts sent.")

    except Exception as e:
        error_message = str(e)
        print(f"Scan failed: {e}")
        import traceback
        traceback.print_exc()

    # Log the scan
    _log_scan(scan_started, len(significant_arbs) if 'significant_arbs' in dir() else 0, alerts_sent, error_message)


def _store_local(significant_arbs):
    """Store results in local SQLite database."""
    from services.database import SessionLocal, ArbitrageOpportunity, ScanLog, init_db

    db = SessionLocal()
    alerts_sent = 0
    alert_service = DiscordAlert()

    try:
        for arb in significant_arbs:
            # Check if this opportunity already exists
            existing = db.query(ArbitrageOpportunity).filter(
                ArbitrageOpportunity.event_key == f"{arb['side1']['team']}_vs_{arb['side2']['team']}",
                ArbitrageOpportunity.sport == arb['sport'],
                ArbitrageOpportunity.is_active == True
            ).first()

            if existing:
                # Update existing opportunity
                existing.margin = arb['margin']
                existing.side1_odds = arb['side1']['price']
                existing.side2_odds = arb['side2']['price']
            else:
                # Create new opportunity
                opp = ArbitrageOpportunity(
                    sport=arb['sport'],
                    event_key=f"{arb['side1']['team']}_vs_{arb['side2']['team']}",
                    event_name=arb['event'],
                    market_type=arb['type'],
                    side1_team=arb['side1']['team'],
                    side1_odds=arb['side1']['price'],
                    side1_platform=arb['side1']['platform'],
                    side2_team=arb['side2']['team'],
                    side2_odds=arb['side2']['price'],
                    side2_platform=arb['side2']['platform'],
                    margin=arb['margin'],
                    implied_prob_total=arb['side1'].get('probability', 0) + arb['side2'].get('probability', 0)
                )
                db.add(opp)

                # Send alert for new opportunities
                if config.DISCORD_WEBHOOK_URL:
                    if alert_service.send_arb_alert(arb):
                        alerts_sent += 1
                        opp.alert_sent = True

        # Mark old opportunities as inactive
        db.query(ArbitrageOpportunity).filter(
            ArbitrageOpportunity.is_active == True,
            ArbitrageOpportunity.detected_at < datetime.utcnow() - timedelta(hours=1)
        ).update({'is_active': False, 'resolved_at': datetime.utcnow()})

        db.commit()

    finally:
        db.close()

    return alerts_sent


def _store_supabase(events_data, best_lines, significant_arbs):
    """Store results in Supabase database."""
    from services.supabase_client import get_supabase

    supabase = get_supabase()
    alerts_sent = 0
    alert_service = DiscordAlert()

    # First, deactivate old opportunities
    supabase.deactivate_old_arbitrage()

    # Store events and odds
    for sport, events in events_data.items():
        for event_key, event in events.items():
            # Determine home/away from participant order
            away_team = event.get('participant1', '')
            home_team = event.get('participant2', '')

            if not away_team or not home_team:
                continue

            # Get or create event
            event_id = supabase.upsert_event({
                'sport_id': sport,
                'home_team': home_team.title(),
                'away_team': away_team.title(),
                'home_team_normalized': home_team,
                'away_team_normalized': away_team,
                'start_time': (datetime.utcnow() + timedelta(hours=24)).isoformat(),  # Placeholder
                'status': 'upcoming'
            })

            if not event_id:
                continue

            # Store moneyline odds
            for team, odds_list in event.get('moneyline', {}).items():
                if not odds_list:
                    continue

                best = max(odds_list, key=lambda x: x.get('price', -9999))
                selection = 'home' if team == home_team else 'away'

                supabase.upsert_odds({
                    'event_id': event_id,
                    'market_type': 'moneyline',
                    'selection': selection,
                    'best_price': int(best.get('price', 0)),
                    'best_probability': best.get('probability'),
                    'best_platform_id': supabase.get_platform_id(best.get('platform', '')),
                    'all_odds': odds_list
                })

            # Store spread odds
            for spread_key, spread_data in event.get('spreads', {}).items():
                team = spread_data.get('team', '')
                line = spread_data.get('line')
                selection = 'home' if team == home_team else 'away'

                for side, side_odds in [('cover', spread_data.get('cover', [])), ('miss', spread_data.get('miss', []))]:
                    if not side_odds:
                        continue
                    best = max(side_odds, key=lambda x: x.get('price', -9999))
                    actual_line = -line if side == 'cover' else line

                    supabase.upsert_odds({
                        'event_id': event_id,
                        'market_type': 'spread',
                        'selection': selection,
                        'line': actual_line,
                        'best_price': int(best.get('price', 0)),
                        'best_probability': best.get('probability'),
                        'best_platform_id': supabase.get_platform_id(best.get('platform', '')),
                        'all_odds': side_odds
                    })

            # Store total odds
            for total_key, total_data in event.get('totals', {}).items():
                line = total_data.get('line')

                for selection, side_odds in [('over', total_data.get('over', [])), ('under', total_data.get('under', []))]:
                    if not side_odds:
                        continue
                    best = max(side_odds, key=lambda x: x.get('price', -9999))

                    supabase.upsert_odds({
                        'event_id': event_id,
                        'market_type': 'total',
                        'selection': selection,
                        'line': line,
                        'best_price': int(best.get('price', 0)),
                        'best_probability': best.get('probability'),
                        'best_platform_id': supabase.get_platform_id(best.get('platform', '')),
                        'all_odds': side_odds
                    })

    # Store arbitrage opportunities
    for arb in significant_arbs:
        # Find the event ID (simplified - would need better matching in production)
        event_key = f"{arb['side1']['team']}_vs_{arb['side2']['team']}"

        # For now, just send alerts for new opportunities
        if config.DISCORD_WEBHOOK_URL:
            if alert_service.send_arb_alert(arb):
                alerts_sent += 1

    return alerts_sent


def _log_scan(started_at, opportunities_found, alerts_sent, error_message=None):
    """Log the scan result."""
    if USE_SUPABASE:
        try:
            from services.supabase_client import get_supabase
            supabase = get_supabase()
            supabase.log_scan({
                'started_at': started_at.isoformat(),
                'completed_at': datetime.utcnow().isoformat(),
                'sports_scanned': config.SPORTS_LIST,
                'opportunities_found': opportunities_found,
                'alerts_sent': alerts_sent,
                'api_credits_used': 3,
                'error_message': error_message
            })
        except Exception as e:
            print(f"Failed to log scan to Supabase: {e}")
    else:
        from services.database import SessionLocal, ScanLog
        db = SessionLocal()
        try:
            scan_log = ScanLog(
                started_at=started_at,
                completed_at=datetime.utcnow(),
                sports_scanned=",".join(config.SPORTS_LIST),
                opportunities_found=opportunities_found,
                alerts_sent=alerts_sent,
                api_credits_used=3,
                error_message=error_message
            )
            db.add(scan_log)
            db.commit()
        finally:
            db.close()


def start_scheduler():
    """Start the background scheduler."""
    # Initialize local database if not using Supabase
    if not USE_SUPABASE:
        from services.database import init_db
        init_db()

    scheduler = BlockingScheduler()

    # Add the scan job
    scheduler.add_job(
        run_scan,
        trigger=IntervalTrigger(hours=config.SCHEDULER_INTERVAL_HOURS),
        id='odds_scan',
        name='Periodic Odds Scan',
        replace_existing=True
    )

    print(f"Scheduler started. Running scan every {config.SCHEDULER_INTERVAL_HOURS} hours.")
    print(f"Storage: {'Supabase' if USE_SUPABASE else 'Local SQLite'}")
    print("Press Ctrl+C to exit.\n")

    # Run once immediately
    run_scan()

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        print("\nScheduler stopped.")


if __name__ == "__main__":
    start_scheduler()
