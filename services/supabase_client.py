"""
Supabase client for backend services.
"""

import os
import sys
from datetime import datetime
from typing import Dict, List, Optional
from supabase import create_client, Client

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import config


class SupabaseClient:
    """Supabase client wrapper for the scraper service."""

    def __init__(self):
        url = os.getenv('SUPABASE_URL')
        key = os.getenv('SUPABASE_SERVICE_KEY')  # Use service key for backend

        if not url or not key:
            raise ValueError("SUPABASE_URL and SUPABASE_SERVICE_KEY must be set")

        self.client: Client = create_client(url, key)

    def upsert_event(self, event_data: Dict) -> Optional[str]:
        """
        Insert or update an event. Returns the event ID.

        event_data should contain:
        - sport_id: str
        - home_team: str
        - away_team: str
        - home_team_normalized: str
        - away_team_normalized: str
        - start_time: datetime or ISO string
        """
        # Check if event already exists
        existing = self.client.table('events').select('id').eq(
            'sport_id', event_data['sport_id']
        ).eq(
            'home_team_normalized', event_data['home_team_normalized']
        ).eq(
            'away_team_normalized', event_data['away_team_normalized']
        ).eq(
            'status', 'upcoming'
        ).execute()

        if existing.data:
            # Update existing event
            event_id = existing.data[0]['id']
            self.client.table('events').update({
                'updated_at': datetime.utcnow().isoformat()
            }).eq('id', event_id).execute()
            return event_id
        else:
            # Insert new event
            result = self.client.table('events').insert(event_data).execute()
            if result.data:
                return result.data[0]['id']
        return None

    def upsert_odds(self, odds_data: Dict) -> bool:
        """
        Insert or update odds for an event.

        odds_data should contain:
        - event_id: str
        - market_type: 'moneyline' | 'spread' | 'total'
        - selection: str ('home', 'away', 'over', 'under')
        - line: float (optional, for spreads/totals)
        - best_price: int (American odds)
        - best_probability: float (optional)
        - best_platform_id: str
        - platform_url: str (optional)
        - all_odds: list of {platform, price, url}
        """
        # Build unique constraint fields
        match_fields = {
            'event_id': odds_data['event_id'],
            'market_type': odds_data['market_type'],
            'selection': odds_data['selection'],
        }

        if odds_data.get('line') is not None:
            match_fields['line'] = odds_data['line']

        # Check if odds already exist
        query = self.client.table('odds').select('id')
        for key, value in match_fields.items():
            query = query.eq(key, value)

        existing = query.execute()

        odds_data['updated_at'] = datetime.utcnow().isoformat()

        if existing.data:
            # Update existing odds
            self.client.table('odds').update(odds_data).eq(
                'id', existing.data[0]['id']
            ).execute()
        else:
            # Insert new odds
            self.client.table('odds').insert(odds_data).execute()

        return True

    def upsert_arbitrage(self, arb_data: Dict) -> bool:
        """
        Insert or update an arbitrage opportunity.
        """
        # Check if similar opportunity exists
        existing = self.client.table('arbitrage_opportunities').select('id').eq(
            'event_id', arb_data['event_id']
        ).eq(
            'market_type', arb_data['market_type']
        ).eq(
            'is_active', True
        ).execute()

        arb_data['detected_at'] = datetime.utcnow().isoformat()

        if existing.data:
            # Update existing
            self.client.table('arbitrage_opportunities').update(arb_data).eq(
                'id', existing.data[0]['id']
            ).execute()
        else:
            # Insert new
            self.client.table('arbitrage_opportunities').insert(arb_data).execute()

        return True

    def mark_finished_events(self, hours_ago: int = 4):
        """Mark events that started more than N hours ago as finished."""
        cutoff = datetime.utcnow().replace(
            hour=datetime.utcnow().hour - hours_ago
        ).isoformat()

        self.client.table('events').update({
            'status': 'finished'
        }).lt('start_time', cutoff).eq('status', 'upcoming').execute()

    def deactivate_old_arbitrage(self):
        """Mark old arbitrage opportunities as inactive."""
        self.client.table('arbitrage_opportunities').update({
            'is_active': False,
            'resolved_at': datetime.utcnow().isoformat()
        }).eq('is_active', True).execute()

    def log_scan(self, scan_data: Dict):
        """Log a scraper scan."""
        self.client.table('scan_logs').insert(scan_data).execute()

    def get_platforms(self) -> List[Dict]:
        """Get all active platforms."""
        result = self.client.table('platforms').select('*').eq('active', True).execute()
        return result.data or []

    def get_platform_id(self, name: str) -> Optional[str]:
        """Get platform ID by name (case-insensitive)."""
        name_lower = name.lower()
        # Map common names to platform IDs
        platform_map = {
            'draftkings': 'draftkings',
            'fanduel': 'fanduel',
            'betmgm': 'betmgm',
            'caesars': 'caesars',
            'pointsbet': 'pointsbet',
            'kalshi': 'kalshi',
            'polymarket': 'polymarket',
        }
        return platform_map.get(name_lower)


# Singleton instance
_client: Optional[SupabaseClient] = None


def get_supabase() -> SupabaseClient:
    """Get the Supabase client singleton."""
    global _client
    if _client is None:
        _client = SupabaseClient()
    return _client
