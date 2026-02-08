"""
Polymarket API Scraper for sports prediction markets
Supports multiple sports via sports_config.py
Docs: https://docs.polymarket.com/developers/gamma-markets-api/overview
"""

import sys
import requests
import json
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta, timezone

from base_scraper import BaseScraper

# Import sports config (handle both direct run and module import)
try:
    from sports_config import get_polymarket_config, get_sport_config, list_active_polymarket_sports
except ImportError:
    sys.path.insert(0, '..')
    from sports_config import get_polymarket_config, get_sport_config, list_active_polymarket_sports


class PolymarketScraper(BaseScraper):
    """Scraper for Polymarket sports prediction markets"""

    GAMMA_API = "https://gamma-api.polymarket.com"
    CLOB_API = "https://clob.polymarket.com"

    # Sport to standard sport key mapping
    SPORT_KEYS = {
        'nba': 'basketball_nba',
        'nfl': 'football_nfl',
        'mlb': 'baseball_mlb',
        'nhl': 'hockey_nhl',
        'ufc': 'mma_ufc',
        'mma': 'mma_ufc',
        'tennis': 'tennis',
        'boxing': 'boxing',
        'golf': 'golf',
        'soccer': 'soccer',
    }

    def __init__(self, sport: str = 'nba'):
        """
        Initialize scraper for a specific sport.

        Args:
            sport: Sport key (nba, nfl, mlb, nhl, ufc, tennis, boxing, golf, soccer)
        """
        super().__init__("polymarket")
        self.sport = sport.lower()
        self.sport_config = get_sport_config(self.sport)
        self.poly_config = get_polymarket_config(self.sport)

    def _get_events_by_series_id(self, series_id: str, limit: int = 100) -> List[Dict]:
        """Fetch events using series_id."""
        url = f"{self.GAMMA_API}/events"
        params = {
            'series_id': series_id,
            'active': 'true',
            'closed': 'false',
            'limit': limit
        }

        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching Polymarket events by series_id: {e}")
            return []

    def _get_events_by_tag_slug(self, tag_slug: str, limit: int = 100) -> List[Dict]:
        """Fetch events using tag_slug."""
        url = f"{self.GAMMA_API}/events"
        params = {
            'tag_slug': tag_slug,
            'active': 'true',
            'closed': 'false',
            'limit': limit
        }

        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching Polymarket events by tag_slug: {e}")
            return []

    def _get_markets_by_slug(self, slug: str, limit: int = 100) -> List[Dict]:
        """Fetch markets using tag slug directly."""
        url = f"{self.GAMMA_API}/markets"
        params = {
            'tag_slug': slug,
            'active': 'true',
            'closed': 'false',
            'limit': limit
        }

        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching Polymarket markets: {e}")
            return []

    def _get_clob_price(self, token_id: str) -> Optional[Dict]:
        """Get price from CLOB API for a specific token."""
        url = f"{self.CLOB_API}/price"
        params = {'token_id': token_id}

        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException:
            return None

    def fetch_odds(self, game_markets_only: bool = True) -> List[Dict[str, Any]]:
        """
        Fetch game odds from Polymarket for the configured sport.

        Args:
            game_markets_only: If True, only return moneyline/spread/total markets (not props)

        Returns:
            List of raw market data
        """
        all_markets = []

        series_id = self.poly_config.get('series_id')
        tag_slug = self.poly_config.get('tag_slug')
        alt_tag = self.poly_config.get('alt_tag')

        print(f"Fetching Polymarket {self.sport.upper()} events...")

        events = []

        # Try series_id first (more reliable for some sports)
        if series_id:
            print(f"  Using series_id: {series_id}")
            events = self._get_events_by_series_id(series_id)

        # Fall back to tag_slug if no events found
        if not events and tag_slug:
            print(f"  Using tag_slug: {tag_slug}")
            events = self._get_events_by_tag_slug(tag_slug)

        # Try alternate tag if available
        if not events and alt_tag:
            print(f"  Using alt_tag: {alt_tag}")
            events = self._get_events_by_tag_slug(alt_tag)

        print(f"  Found {len(events)} {self.sport.upper()} events")

        if not events:
            # Last resort: try getting markets directly by tag_slug
            if tag_slug:
                print(f"  Trying direct market fetch by tag_slug...")
                markets = self._get_markets_by_slug(tag_slug)
                if markets:
                    print(f"  Found {len(markets)} markets directly")
                    for m in markets:
                        m['_event_title'] = m.get('question', '')
                        m['_sport'] = self.sport
                    all_markets = markets

        else:
            # Filter to events ending today or in the future
            now = datetime.now()
            today_str = now.strftime('%Y-%m-%d')

            # Extract markets from events
            for event in events:
                event_title = event.get('title', '')
                end_date_str = event.get('endDate', '')

                # Skip events that ended before today
                if end_date_str:
                    event_date = end_date_str[:10]
                    if event_date < today_str:
                        continue

                event_markets = event.get('markets', [])

                for market in event_markets:
                    market['_event_title'] = event_title
                    market['_event_id'] = event.get('id')
                    market['_event_start'] = event.get('startDate')
                    market['_event_end'] = event.get('endDate')
                    market['_sport'] = self.sport
                    all_markets.append(market)

            print(f"  Total markets from events: {len(all_markets)}")

        # Filter to game markets only (moneyline, spread, O/U - not props)
        if game_markets_only and all_markets:
            game_market_keywords = ['spread', 'o/u', 'winner', 'win', 'moneyline', 'vs', 'fight', 'match']
            prop_keywords = ['points', 'assists', 'rebounds', '3-pointers', 'steals',
                           'blocks', 'double', 'triple', 'first scorer', 'last scorer',
                           'mvp', 'rushing', 'passing', 'receiving', 'touchdowns',
                           'home runs', 'strikeouts', 'goals scored by']

            filtered = []
            for m in all_markets:
                question = m.get('question', '').lower()
                event_title = m.get('_event_title', '').lower()

                # Include if it looks like a game market
                is_game_market = any(kw in question or kw in event_title for kw in game_market_keywords)
                is_prop = any(kw in question for kw in prop_keywords)

                # Also include markets with "vs" in the title (fights, matches)
                has_vs = ' vs ' in question or ' vs. ' in question

                if (is_game_market or has_vs) and not is_prop:
                    filtered.append(m)

            print(f"  Filtered to {len(filtered)} game markets (excluding props)")
            all_markets = filtered

        self.set_last_fetch_time(datetime.now(timezone.utc))
        return all_markets

    def normalize_data(self, raw_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Normalize Polymarket data to standard format.

        Polymarket prices are probabilities (0-1).
        """
        normalized = []
        sport_key = self.SPORT_KEYS.get(self.sport, self.sport)

        for market in raw_data:
            condition_id = market.get('conditionId') or market.get('condition_id', '')
            question = market.get('question', '')
            event_title = market.get('_event_title', '')

            # Get outcome prices - may be JSON string or list
            outcomes_raw = market.get('outcomes', [])
            prices_raw = market.get('outcomePrices', [])

            # Parse outcomes
            if isinstance(outcomes_raw, str):
                try:
                    outcomes_data = json.loads(outcomes_raw)
                except json.JSONDecodeError:
                    outcomes_data = []
            else:
                outcomes_data = outcomes_raw

            # Parse prices
            if isinstance(prices_raw, str):
                try:
                    outcome_prices = json.loads(prices_raw)
                except json.JSONDecodeError:
                    outcome_prices = []
            else:
                outcome_prices = prices_raw

            # Convert prices to floats
            prices = []
            for p in outcome_prices:
                try:
                    prices.append(float(p))
                except (ValueError, TypeError):
                    prices.append(0.5)

            while len(prices) < 2:
                prices.append(0.5)

            # Get outcome labels
            labels = []
            for o in outcomes_data:
                if isinstance(o, str):
                    labels.append(o)
                elif isinstance(o, dict):
                    labels.append(o.get('name', 'Unknown'))
                else:
                    labels.append('Unknown')

            while len(labels) < 2:
                labels.append('Unknown')

            # Parse end date
            end_date = None
            end_date_str = market.get('_event_end') or market.get('endDate') or market.get('end_date_iso')
            if end_date_str:
                try:
                    end_date = datetime.fromisoformat(end_date_str.replace('Z', '+00:00'))
                except (ValueError, TypeError):
                    end_date = datetime.now(timezone.utc) + timedelta(days=1)

            # Determine market type from question
            question_lower = question.lower()
            if 'spread' in question_lower:
                market_type = 'spreads'
            elif 'o/u' in question_lower or 'over' in question_lower or 'total' in question_lower:
                market_type = 'totals'
            else:
                market_type = 'h2h'

            # Parse volume
            volume = market.get('volume', 0) or market.get('volumeNum', 0)
            try:
                volume = float(volume)
            except (ValueError, TypeError):
                volume = 0

            # Build outcomes list
            outcomes_list = []
            for label, prob in zip(labels, prices):
                prob = max(0.01, min(0.99, prob))
                odds = self._probability_to_american(prob)

                outcomes_list.append({
                    'selection': label,
                    'price': odds,
                    'probability': prob,
                    'raw_price': prob
                })

            normalized_market = {
                'game_id': condition_id,
                'event_title': event_title,
                'sport': sport_key,
                'sport_key': self.sport,
                'title': question,
                'subtitle': market.get('description', ''),
                'commence_time': end_date,
                'source': 'polymarket',
                'market_type': market_type,
                'volume': volume,
                'liquidity': market.get('liquidity', 0),
                'odds': [
                    {
                        'bookmaker': 'polymarket',
                        'market_type': market_type,
                        'outcomes': outcomes_list
                    }
                ]
            }

            normalized.append(normalized_market)

        return normalized

    @staticmethod
    def _probability_to_american(probability: float) -> float:
        """Convert probability (0-1) to American odds."""
        if probability >= 0.99:
            return -10000
        elif probability <= 0.01:
            return 10000
        elif probability >= 0.5:
            return round(-100 * probability / (1 - probability))
        else:
            return round(100 * (1 - probability) / probability)

    def group_by_event(self, normalized_data: List[Dict]) -> Dict[str, List[Dict]]:
        """
        Group markets by event (game).

        Returns a dict mapping event_title to list of markets for that event.
        """
        events = {}

        for market in normalized_data:
            event_title = market.get('event_title', 'Unknown')
            if event_title not in events:
                events[event_title] = []
            events[event_title].append(market)

        return events


# Quick test
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='Polymarket Sports Scraper')
    parser.add_argument('--sport', '-s', default='nba',
                        choices=list_active_polymarket_sports(),
                        help='Sport to fetch (default: nba)')
    args = parser.parse_args()

    print(f"=" * 70)
    print(f"POLYMARKET {args.sport.upper()} SCRAPER")
    print(f"=" * 70)

    scraper = PolymarketScraper(sport=args.sport)

    print(f"\nFetching Polymarket {args.sport.upper()} markets...")
    raw = scraper.fetch_odds()

    if raw:
        print(f"\nNormalizing {len(raw)} markets...")
        normalized = scraper.normalize_data(raw)

        print(f"\nGrouping by event...")
        events = scraper.group_by_event(normalized)

        print(f"\n{args.sport.upper()} Events ({len(events)} events):")
        print("-" * 70)

        for event_title, markets in sorted(events.items()):
            print(f"\n{event_title}")

            # Show moneyline / winner markets
            h2h = [m for m in markets if m['market_type'] == 'h2h']
            if h2h:
                main_h2h = max(h2h, key=lambda x: x['volume'])
                outcomes = main_h2h['odds'][0]['outcomes']
                print(f"  Winner:")
                for o in outcomes:
                    print(f"    {o['selection']:20s} {o['price']:+6.0f} ({o['probability']:.0%})")

            # Show spread markets
            spreads = [m for m in markets if m['market_type'] == 'spreads' and '1H' not in m['title']]
            if spreads:
                main_spread = max(spreads, key=lambda x: x['volume'])
                outcomes = main_spread['odds'][0]['outcomes']
                spread_title = main_spread['title'].split(':')[-1].strip() if ':' in main_spread['title'] else main_spread['title']
                print(f"  Spread: {spread_title[:40]}")
                for o in outcomes:
                    print(f"    {o['selection']:20s} {o['price']:+6.0f} ({o['probability']:.0%})")

            # Show totals
            totals = [m for m in markets if m['market_type'] == 'totals' and '1H' not in m['title']]
            if totals:
                main_total = max(totals, key=lambda x: x['volume'])
                outcomes = main_total['odds'][0]['outcomes']
                line = main_total['title'].split('O/U')[-1].strip() if 'O/U' in main_total['title'] else ''
                print(f"  O/U {line}:")
                for o in outcomes:
                    print(f"    {o['selection']:20s} {o['price']:+6.0f} ({o['probability']:.0%})")
    else:
        print("No markets found")

    print()
