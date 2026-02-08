"""
Kalshi API Scraper for sports prediction markets
Supports multiple sports via sports_config.py
API Docs: https://docs.kalshi.com/api-reference/market/get-markets
"""

import re
import sys
import requests
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta, timezone

# Add parent directory for imports
sys.path.insert(0, '..')
from base_scraper import BaseScraper

# Import sports config (handle both direct run and module import)
try:
    from sports_config import get_kalshi_tickers, get_sport_config, list_active_kalshi_sports
except ImportError:
    sys.path.insert(0, '..')
    from sports_config import get_kalshi_tickers, get_sport_config, list_active_kalshi_sports


class KalshiScraper(BaseScraper):
    """Scraper for Kalshi sports prediction markets"""

    BASE_URL = "https://api.elections.kalshi.com/trade-api/v2"

    # Sport to standard sport key mapping
    SPORT_KEYS = {
        'nba': 'basketball_nba',
        'nfl': 'football_nfl',
        'mlb': 'baseball_mlb',
        'nhl': 'hockey_nhl',
        'ufc': 'mma_ufc',
        'tennis': 'tennis',
        'boxing': 'boxing',
        'f1': 'racing_f1',
    }

    def __init__(self, sport: str = 'nba'):
        """
        Initialize scraper for a specific sport.

        Args:
            sport: Sport key (nba, nfl, mlb, nhl, ufc, tennis, boxing, f1)
        """
        super().__init__("kalshi")
        self.sport = sport.lower()
        self.sport_config = get_sport_config(self.sport)
        self.kalshi_config = get_kalshi_tickers(self.sport)

        # Build series tickers from config
        self.series_tickers = {}
        if self.kalshi_config.get('moneyline'):
            self.series_tickers['moneyline'] = self.kalshi_config['moneyline']
        if self.kalshi_config.get('spread'):
            self.series_tickers['spread'] = self.kalshi_config['spread']
        if self.kalshi_config.get('totals'):
            self.series_tickers['totals'] = self.kalshi_config['totals']

    def _get_markets(self, series_ticker: str, status: str = "open", limit: int = 200) -> List[Dict]:
        """
        Fetch markets for a specific series ticker.

        Args:
            series_ticker: The series to fetch (e.g., KXNBAGAME)
            status: Market status filter (open, closed, settled)
            limit: Max results per page

        Returns:
            List of market dictionaries
        """
        url = f"{self.BASE_URL}/markets"
        params = {
            'series_ticker': series_ticker,
            'status': status,
            'limit': limit
        }

        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            return data.get('markets', [])
        except requests.exceptions.RequestException as e:
            print(f"Error fetching Kalshi markets for {series_ticker}: {e}")
            return []

    def fetch_odds(self, markets: List[str] = None, days_ahead: int = 7) -> List[Dict[str, Any]]:
        """
        Fetch game odds from Kalshi for the configured sport.

        Args:
            markets: Market types to fetch (moneyline, spread, totals). Default is all available.
            days_ahead: How many days ahead to include (default 7 for weekly events)

        Returns:
            List of raw market data
        """
        if not self.series_tickers:
            print(f"No Kalshi markets configured for {self.sport}")
            return []

        if markets is None:
            markets = list(self.series_tickers.keys())

        all_markets = []

        for market_type in markets:
            series_ticker = self.series_tickers.get(market_type)
            if not series_ticker:
                continue

            print(f"Fetching Kalshi {self.sport.upper()} {market_type} markets ({series_ticker})...")
            market_data = self._get_markets(series_ticker)

            # Add market type and sport to each record
            for m in market_data:
                m['_market_type'] = market_type
                m['_sport'] = self.sport

            print(f"  Found {len(market_data)} {market_type} markets")
            all_markets.extend(market_data)

        # Filter to events within the specified date range
        # Date is encoded in ticker (e.g., KXNBAGAME-26JAN30DETGSW = Jan 30, 2026)
        now = datetime.now()
        valid_dates = set()

        for i in range(days_ahead):
            date = now + timedelta(days=i)
            # Format: 26JAN28 (year 2026, Jan 28)
            date_str = date.strftime('%y%b%d').upper()
            valid_dates.add(date_str)

        print(f"Filtering for dates: {sorted(list(valid_dates)[:5])}{'...' if len(valid_dates) > 5 else ''}")

        filtered_markets = []
        for m in all_markets:
            ticker = m.get('ticker', '')
            parts = ticker.split('-')
            if len(parts) >= 2:
                # Extract date from ticker (e.g., 26JAN28 from 26JAN28CHIIND)
                date_part = parts[1][:7]
                if date_part in valid_dates:
                    filtered_markets.append(m)
                elif days_ahead > 7:
                    # For longer ranges, include all if date parsing fails
                    filtered_markets.append(m)

        self.set_last_fetch_time(datetime.now(timezone.utc))
        print(f"Total markets for selected dates: {len(filtered_markets)}")

        return filtered_markets

    def normalize_data(self, raw_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Normalize Kalshi data to standard format.

        Kalshi prices are in cents (0-100), representing probability.
        """
        normalized = []
        sport_key = self.SPORT_KEYS.get(self.sport, self.sport)

        for market in raw_data:
            ticker = market.get('ticker', '')
            title = market.get('title', '')
            subtitle = market.get('subtitle', '')
            market_type = market.get('_market_type', 'moneyline')

            # Get bid prices (what you can buy at)
            yes_bid = market.get('yes_bid', 0) or 0  # cents (0-100)
            no_bid = market.get('no_bid', 0) or 0

            # Also get ask prices for better spread info
            yes_ask = market.get('yes_ask', 0) or 0
            no_ask = market.get('no_ask', 0) or 0

            # Use mid-price if available, otherwise bid
            yes_price = (yes_bid + yes_ask) / 2 if yes_ask else yes_bid
            no_price = (no_bid + no_ask) / 2 if no_ask else no_bid

            # Convert cents to probability (0-1)
            yes_prob = yes_price / 100 if yes_price else 0.5
            no_prob = no_price / 100 if no_price else 0.5

            # Ensure valid probabilities
            yes_prob = max(0.01, min(0.99, yes_prob))
            no_prob = max(0.01, min(0.99, no_prob))

            # Convert probability to American odds
            yes_odds = self._probability_to_american(yes_prob)
            no_odds = self._probability_to_american(no_prob)

            # Parse close time
            close_time = None
            close_time_str = market.get('close_time')
            if close_time_str:
                try:
                    close_time = datetime.fromisoformat(close_time_str.replace('Z', '+00:00'))
                except (ValueError, TypeError):
                    close_time = datetime.now(timezone.utc)

            # Extract selection info based on market type
            yes_sub = market.get('yes_sub_title', 'Unknown')

            if market_type == 'moneyline':
                # Moneyline: "Will [Team/Fighter] win?"
                team_name = yes_sub
                yes_selection = f"{team_name} Wins"
                no_selection = f"{team_name} Loses"
                line_value = None
            elif market_type == 'spread':
                # Spread: "Team wins by over X Points"
                match = re.search(r'(.+?) wins by over ([\d.]+)', yes_sub, re.IGNORECASE)
                if match:
                    team_name = match.group(1)
                    line_value = float(match.group(2))
                    yes_selection = f"{team_name} -{line_value}"
                    no_selection = f"{team_name} +{line_value}"
                else:
                    team_name = yes_sub
                    line_value = None
                    yes_selection = "Yes"
                    no_selection = "No"
            elif market_type == 'totals':
                # Totals: "Over X points scored"
                match = re.search(r'Over ([\d.]+)', yes_sub, re.IGNORECASE)
                if match:
                    line_value = float(match.group(1))
                    yes_selection = f"Over {line_value}"
                    no_selection = f"Under {line_value}"
                    team_name = None
                else:
                    line_value = None
                    yes_selection = "Over"
                    no_selection = "Under"
                    team_name = None
            else:
                team_name = yes_sub
                yes_selection = "Yes"
                no_selection = "No"
                line_value = None

            # Map market type to standard format
            standard_market_type = {
                'moneyline': 'h2h',
                'spread': 'spreads',
                'totals': 'totals'
            }.get(market_type, 'h2h')

            # Extract game identifier from ticker for grouping
            ticker_parts = ticker.split('-')
            game_identifier = ticker_parts[1] if len(ticker_parts) >= 2 else ticker

            normalized_market = {
                'game_id': ticker,
                'game_identifier': game_identifier,
                'team': team_name,
                'line': line_value,
                'sport': sport_key,
                'sport_key': self.sport,
                'title': title,
                'subtitle': subtitle,
                'event_ticker': market.get('event_ticker', ''),
                'commence_time': close_time,
                'source': 'kalshi',
                'market_type': standard_market_type,
                'volume': market.get('volume', 0),
                'volume_24h': market.get('volume_24h', 0),
                'open_interest': market.get('open_interest', 0),
                'odds': [
                    {
                        'bookmaker': 'kalshi',
                        'market_type': standard_market_type,
                        'outcomes': [
                            {
                                'selection': yes_selection,
                                'price': yes_odds,
                                'probability': yes_prob,
                                'raw_price': yes_price
                            },
                            {
                                'selection': no_selection,
                                'price': no_odds,
                                'probability': no_prob,
                                'raw_price': no_price
                            }
                        ]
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

    def group_by_game(self, normalized_data: List[Dict]) -> Dict[str, Dict]:
        """
        Group all markets by game, organizing moneyline, spreads, and totals.

        Returns a dict mapping game_identifier to game data with all market types.
        """
        games = {}

        for market in normalized_data:
            game_id = market.get('game_identifier', '')
            if not game_id:
                continue

            market_type = market.get('market_type', 'h2h')

            if game_id not in games:
                games[game_id] = {
                    'game_id': game_id,
                    'title': market.get('title', ''),
                    'sport': market.get('sport', ''),
                    'sport_key': market.get('sport_key', self.sport),
                    'commence_time': market.get('commence_time'),
                    'source': 'kalshi',
                    'moneyline': {},
                    'spreads': [],
                    'totals': []
                }

            outcomes = market.get('odds', [{}])[0].get('outcomes', [])

            if market_type == 'h2h':
                team = market.get('team', 'Unknown')
                for outcome in outcomes:
                    if 'Wins' in outcome.get('selection', ''):
                        games[game_id]['moneyline'][team] = {
                            'price': outcome.get('price'),
                            'probability': outcome.get('probability'),
                            'raw_price': outcome.get('raw_price')
                        }

            elif market_type == 'spreads':
                team = market.get('team', 'Unknown')
                line = market.get('line')
                games[game_id]['spreads'].append({
                    'team': team,
                    'line': line,
                    'volume': market.get('volume', 0),
                    'outcomes': outcomes
                })

            elif market_type == 'totals':
                line = market.get('line')
                games[game_id]['totals'].append({
                    'line': line,
                    'volume': market.get('volume', 0),
                    'outcomes': outcomes
                })

        return games

    def get_formatted_games(self, normalized_data: List[Dict]) -> List[Dict]:
        """
        Get games formatted with odds structure for compatibility.
        """
        grouped = self.group_by_game(normalized_data)
        result = []

        for game_id, game in grouped.items():
            moneyline = game.get('moneyline', {})
            if len(moneyline) >= 2:
                team_names = list(moneyline.keys())
                formatted_game = {
                    'game_id': game_id,
                    'title': game.get('title', ''),
                    'sport': game.get('sport', ''),
                    'sport_key': game.get('sport_key', self.sport),
                    'commence_time': game.get('commence_time'),
                    'source': 'kalshi',
                    'market_type': 'h2h',
                    'odds': [{
                        'bookmaker': 'kalshi',
                        'market_type': 'h2h',
                        'outcomes': [
                            {
                                'selection': team_names[0],
                                'price': moneyline[team_names[0]]['price'],
                                'probability': moneyline[team_names[0]]['probability']
                            },
                            {
                                'selection': team_names[1],
                                'price': moneyline[team_names[1]]['price'],
                                'probability': moneyline[team_names[1]]['probability']
                            }
                        ]
                    }]
                }
                result.append(formatted_game)

        return result


# Quick test
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='Kalshi Sports Scraper')
    parser.add_argument('--sport', '-s', default='nba',
                        choices=list_active_kalshi_sports(),
                        help='Sport to fetch (default: nba)')
    parser.add_argument('--days', '-d', type=int, default=3,
                        help='Days ahead to fetch (default: 3)')
    args = parser.parse_args()

    print(f"=" * 70)
    print(f"KALSHI {args.sport.upper()} SCRAPER")
    print(f"=" * 70)

    scraper = KalshiScraper(sport=args.sport)

    print(f"\nFetching Kalshi {args.sport.upper()} markets...")
    raw = scraper.fetch_odds(days_ahead=args.days)

    if raw:
        print(f"\nNormalizing {len(raw)} markets...")
        normalized = scraper.normalize_data(raw)

        print(f"\nGrouping into events...")
        games = scraper.group_by_game(normalized)

        print(f"\n{args.sport.upper()} Events ({len(games)} found):")
        print("-" * 70)

        for game_id, game in sorted(games.items()):
            print(f"\n{game['title']}")

            # Show moneyline
            moneyline = game.get('moneyline', {})
            if len(moneyline) >= 1:
                print("  Moneyline:")
                for team, data in moneyline.items():
                    prob = data['probability']
                    price = data['price']
                    print(f"    {team:25s} {price:+6.0f} ({prob:.0%})")

            # Show spreads
            spreads = game.get('spreads', [])
            if spreads:
                spreads_sorted = sorted(spreads, key=lambda x: x.get('volume', 0), reverse=True)
                main_spread = spreads_sorted[0]
                line = main_spread.get('line')
                team = main_spread.get('team', 'Unknown')
                if line:
                    print(f"  Spread: {team} {line:+.1f}")
                    for outcome in main_spread.get('outcomes', []):
                        sel = outcome.get('selection', '')
                        prob = outcome.get('probability', 0)
                        price = outcome.get('price', 0)
                        print(f"    {sel:25s} {price:+6.0f} ({prob:.0%})")

            # Show totals
            totals = game.get('totals', [])
            if totals:
                totals_sorted = sorted(totals, key=lambda x: x.get('volume', 0), reverse=True)
                main_total = totals_sorted[0]
                line = main_total.get('line')
                if line:
                    print(f"  O/U {line}:")
                    for outcome in main_total.get('outcomes', []):
                        sel = outcome.get('selection', '')
                        prob = outcome.get('probability', 0)
                        price = outcome.get('price', 0)
                        print(f"    {sel:25s} {price:+6.0f} ({prob:.0%})")
    else:
        print("No markets found")

    print()
