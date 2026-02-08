"""
Best Lines Finder - Multi-Sport Edition
Compares odds across Kalshi, Polymarket, and traditional sportsbooks to find the best available lines.
Even without arbitrage, this helps find the best value for any bet.
"""

import sys
import re
import argparse
sys.path.insert(0, 'scrapers')

from kalshi_scraper import KalshiScraper
from polymarket_scraper import PolymarketScraper
from odds_api_scraper import OddsAPIScraper
from sports_config import (
    get_team_aliases, list_active_kalshi_sports,
    list_active_polymarket_sports, get_odds_api_key, SPORTS
)
from config import config
from typing import Dict, List, Tuple, Optional


def get_all_team_aliases() -> Dict[str, List[str]]:
    """Get combined team aliases from all sports."""
    all_aliases = {}
    for sport in SPORTS.values():
        teams = sport.get('teams', {})
        for canonical, aliases in teams.items():
            if canonical not in all_aliases:
                all_aliases[canonical] = []
            all_aliases[canonical].extend(aliases)
    return all_aliases


def normalize_name(name: str, sport: str = None) -> str:
    """Normalize team/fighter name to canonical form for matching."""
    name_lower = name.lower().strip()

    # Get aliases for specific sport or all sports
    if sport:
        aliases = get_team_aliases(sport)
    else:
        aliases = get_all_team_aliases()

    # First pass: try exact matches (name equals an alias)
    for canonical, alias_list in aliases.items():
        if name_lower in alias_list or name_lower == canonical:
            return canonical

    # Second pass: try longer aliases first to avoid partial matches
    # Sort aliases by length (longest first) to match "los angeles clippers" before "los angeles"
    all_matches = []
    for canonical, alias_list in aliases.items():
        for alias in alias_list:
            if alias in name_lower:
                all_matches.append((len(alias), canonical, alias))

    if all_matches:
        # Return the canonical name for the longest matching alias
        all_matches.sort(key=lambda x: -x[0])  # Sort by length descending
        return all_matches[0][1]

    return name_lower


def extract_participants_from_title(title: str, sport: str = None) -> Tuple[Optional[str], Optional[str]]:
    """Extract team/fighter names from event title."""
    title_clean = title.lower().replace(' winner?', '').replace(' winner', '')

    # Try "Team A at Team B" format
    if ' at ' in title_clean:
        parts = title_clean.split(' at ')
        if len(parts) == 2:
            return normalize_name(parts[0], sport), normalize_name(parts[1], sport)

    # Try "Team A vs Team B" or "Team A vs. Team B" format
    for sep in [' vs. ', ' vs ']:
        if sep in title_clean:
            parts = title_clean.split(sep)
            if len(parts) == 2:
                return normalize_name(parts[0], sport), normalize_name(parts[1], sport)

    return None, None


class BestLinesFinder:
    """Finds best available lines across multiple platforms for multiple sports."""

    def __init__(self, sports: List[str] = None, include_sportsbooks: bool = True):
        """
        Initialize finder for specified sports.

        Args:
            sports: List of sport keys to fetch (default: ['nba'])
            include_sportsbooks: Whether to include traditional sportsbooks (requires ODDS_API_KEY)
        """
        self.sports = sports or ['nba']
        self.events = {}  # Unified event data by sport
        self.include_sportsbooks = include_sportsbooks and bool(config.ODDS_API_KEY)

    def fetch_all(self) -> Dict:
        """Fetch odds from all platforms for all configured sports."""
        print("=" * 70)
        print("FETCHING ODDS FROM ALL PLATFORMS")
        print("=" * 70)

        if self.include_sportsbooks:
            print("(Including sportsbooks via The Odds API)")
        else:
            print("(Sportsbooks disabled - set ODDS_API_KEY to enable)")

        for sport in self.sports:
            print(f"\n{'='*70}")
            print(f"SPORT: {sport.upper()}")
            print(f"{'='*70}")

            self.events[sport] = {}

            # Check if sport has Kalshi markets
            kalshi_sports = list_active_kalshi_sports()
            if sport in kalshi_sports:
                print(f"\n[Kalshi - {sport.upper()}]")
                try:
                    kalshi = KalshiScraper(sport=sport)
                    kalshi_raw = kalshi.fetch_odds()
                    if kalshi_raw:
                        kalshi_normalized = kalshi.normalize_data(kalshi_raw)
                        kalshi_games = kalshi.group_by_game(kalshi_normalized)
                        self._process_kalshi(kalshi_games, sport)
                except Exception as e:
                    print(f"  Error fetching Kalshi: {e}")
            else:
                print(f"\n[Kalshi - {sport.upper()}] No markets available")

            # Check if sport has Polymarket markets
            poly_sports = list_active_polymarket_sports()
            if sport in poly_sports:
                print(f"\n[Polymarket - {sport.upper()}]")
                try:
                    poly = PolymarketScraper(sport=sport)
                    poly_raw = poly.fetch_odds()
                    if poly_raw:
                        poly_normalized = poly.normalize_data(poly_raw)
                        poly_events = poly.group_by_event(poly_normalized)
                        self._process_polymarket(poly_events, sport)
                except Exception as e:
                    print(f"  Error fetching Polymarket: {e}")
            else:
                print(f"\n[Polymarket - {sport.upper()}] No markets available")

            # Fetch from traditional sportsbooks if enabled
            if self.include_sportsbooks:
                odds_api_key = get_odds_api_key(sport)
                if odds_api_key:
                    print(f"\n[Sportsbooks - {sport.upper()}]")
                    try:
                        sportsbook = OddsAPIScraper()
                        sb_raw = sportsbook.fetch_odds(odds_api_key, ['h2h', 'spreads', 'totals'])
                        if sb_raw:
                            sb_normalized = sportsbook.normalize_data(sb_raw)
                            print(f"  Found {len(sb_normalized)} games from sportsbooks")
                            self._process_sportsbooks(sb_normalized, sport)
                    except Exception as e:
                        print(f"  Error fetching sportsbooks: {e}")
                else:
                    print(f"\n[Sportsbooks - {sport.upper()}] No API key configured")

        return self.events

    def _process_kalshi(self, kalshi_games: Dict, sport: str):
        """Process Kalshi games into unified format."""
        for game_id, game in kalshi_games.items():
            participant1, participant2 = extract_participants_from_title(game.get('title', ''), sport)
            if not participant1 or not participant2:
                # For individual sports (UFC, tennis, boxing), try different parsing
                title = game.get('title', '')
                if ' vs ' in title.lower() or ' vs. ' in title.lower():
                    participant1, participant2 = extract_participants_from_title(title, sport)

            if not participant1 or not participant2:
                continue

            event_key = f"{participant1}_vs_{participant2}"

            if event_key not in self.events[sport]:
                self.events[sport][event_key] = {
                    'participant1': participant1,
                    'participant2': participant2,
                    'title': game.get('title', ''),
                    'sport': sport,
                    'moneyline': {},
                    'spreads': {},
                    'totals': {}
                }

            # Add moneyline odds
            for team, data in game.get('moneyline', {}).items():
                team_norm = normalize_name(team, sport)
                if team_norm not in self.events[sport][event_key]['moneyline']:
                    self.events[sport][event_key]['moneyline'][team_norm] = []
                self.events[sport][event_key]['moneyline'][team_norm].append({
                    'platform': 'Kalshi',
                    'price': data.get('price'),
                    'probability': data.get('probability')
                })

            # Add spread odds
            for spread in game.get('spreads', []):
                team = normalize_name(spread.get('team', ''), sport)
                line = spread.get('line')
                if line is None:
                    continue

                spread_key = f"{team}_{line}"
                if spread_key not in self.events[sport][event_key]['spreads']:
                    self.events[sport][event_key]['spreads'][spread_key] = {
                        'team': team,
                        'line': line,
                        'cover': [],
                        'miss': []
                    }

                for outcome in spread.get('outcomes', []):
                    sel = outcome.get('selection', '')
                    entry = {
                        'platform': 'Kalshi',
                        'price': outcome.get('price'),
                        'probability': outcome.get('probability')
                    }
                    if f"-{line}" in sel:
                        self.events[sport][event_key]['spreads'][spread_key]['cover'].append(entry)
                    elif f"+{line}" in sel:
                        self.events[sport][event_key]['spreads'][spread_key]['miss'].append(entry)

            # Add totals odds
            for total in game.get('totals', []):
                line = total.get('line')
                if line is None:
                    continue

                total_key = str(line)
                if total_key not in self.events[sport][event_key]['totals']:
                    self.events[sport][event_key]['totals'][total_key] = {
                        'line': line,
                        'over': [],
                        'under': []
                    }

                for outcome in total.get('outcomes', []):
                    sel = outcome.get('selection', '').lower()
                    entry = {
                        'platform': 'Kalshi',
                        'price': outcome.get('price'),
                        'probability': outcome.get('probability')
                    }
                    if 'over' in sel:
                        self.events[sport][event_key]['totals'][total_key]['over'].append(entry)
                    elif 'under' in sel:
                        self.events[sport][event_key]['totals'][total_key]['under'].append(entry)

    def _process_polymarket(self, poly_events: Dict, sport: str):
        """Process Polymarket events into unified format."""
        for event_title, markets in poly_events.items():
            participant1, participant2 = extract_participants_from_title(event_title, sport)
            if not participant1 or not participant2:
                continue

            event_key = f"{participant1}_vs_{participant2}"

            if event_key not in self.events[sport]:
                self.events[sport][event_key] = {
                    'participant1': participant1,
                    'participant2': participant2,
                    'title': event_title,
                    'sport': sport,
                    'moneyline': {},
                    'spreads': {},
                    'totals': {}
                }

            for market in markets:
                market_type = market.get('market_type')
                outcomes = market.get('odds', [{}])[0].get('outcomes', [])

                if market_type == 'h2h':
                    for outcome in outcomes:
                        team = normalize_name(outcome.get('selection', ''), sport)
                        if team not in self.events[sport][event_key]['moneyline']:
                            self.events[sport][event_key]['moneyline'][team] = []
                        self.events[sport][event_key]['moneyline'][team].append({
                            'platform': 'Polymarket',
                            'price': outcome.get('price'),
                            'probability': outcome.get('probability')
                        })

                elif market_type == 'spreads':
                    title = market.get('title', '')
                    match = re.search(r'\(([+-]?\d+\.?\d*)\)', title)
                    if match:
                        line = abs(float(match.group(1)))

                        for outcome in outcomes:
                            team = normalize_name(outcome.get('selection', ''), sport)
                            spread_key = f"{team}_{line}"

                            if spread_key not in self.events[sport][event_key]['spreads']:
                                self.events[sport][event_key]['spreads'][spread_key] = {
                                    'team': team,
                                    'line': line,
                                    'cover': [],
                                    'miss': []
                                }

                            entry = {
                                'platform': 'Polymarket',
                                'price': outcome.get('price'),
                                'probability': outcome.get('probability')
                            }

                            title_team = normalize_name(title.split(':')[-1].split('(')[0].strip(), sport)
                            if team == title_team:
                                self.events[sport][event_key]['spreads'][spread_key]['cover'].append(entry)
                            else:
                                self.events[sport][event_key]['spreads'][spread_key]['miss'].append(entry)

                elif market_type == 'totals':
                    title = market.get('title', '')
                    match = re.search(r'O/U\s*(\d+\.?\d*)', title)
                    if match:
                        line = float(match.group(1))
                        total_key = str(line)

                        if total_key not in self.events[sport][event_key]['totals']:
                            self.events[sport][event_key]['totals'][total_key] = {
                                'line': line,
                                'over': [],
                                'under': []
                            }

                        for outcome in outcomes:
                            sel = outcome.get('selection', '').lower()
                            entry = {
                                'platform': 'Polymarket',
                                'price': outcome.get('price'),
                                'probability': outcome.get('probability')
                            }
                            if 'over' in sel:
                                self.events[sport][event_key]['totals'][total_key]['over'].append(entry)
                            elif 'under' in sel:
                                self.events[sport][event_key]['totals'][total_key]['under'].append(entry)

    def _process_sportsbooks(self, sb_games: List[Dict], sport: str):
        """Process sportsbook games into unified format."""
        for game in sb_games:
            home = normalize_name(game.get('home_team', ''), sport)
            away = normalize_name(game.get('away_team', ''), sport)

            if not home or not away:
                continue

            event_key = f"{away}_vs_{home}"

            if event_key not in self.events[sport]:
                self.events[sport][event_key] = {
                    'participant1': away,
                    'participant2': home,
                    'title': f"{game.get('away_team')} at {game.get('home_team')}",
                    'sport': sport,
                    'moneyline': {},
                    'spreads': {},
                    'totals': {}
                }

            # Process each bookmaker's odds
            for odds_entry in game.get('odds', []):
                bookmaker = odds_entry.get('bookmaker', 'unknown')
                market_type = odds_entry.get('market_type', '')
                outcomes = odds_entry.get('outcomes', [])

                if market_type == 'h2h':
                    # Moneyline
                    for outcome in outcomes:
                        team = normalize_name(outcome.get('selection', ''), sport)
                        price = outcome.get('price')
                        if price and team:
                            prob = self._american_to_probability(price)
                            if team not in self.events[sport][event_key]['moneyline']:
                                self.events[sport][event_key]['moneyline'][team] = []
                            self.events[sport][event_key]['moneyline'][team].append({
                                'platform': bookmaker.title(),
                                'price': price,
                                'probability': prob
                            })

                elif market_type == 'spreads':
                    # Point spreads
                    for outcome in outcomes:
                        team = normalize_name(outcome.get('selection', ''), sport)
                        point = outcome.get('point')
                        price = outcome.get('price')
                        if point is not None and price and team:
                            line = abs(point)
                            spread_key = f"{team}_{line}"
                            prob = self._american_to_probability(price)

                            if spread_key not in self.events[sport][event_key]['spreads']:
                                self.events[sport][event_key]['spreads'][spread_key] = {
                                    'team': team,
                                    'line': line,
                                    'cover': [],
                                    'miss': []
                                }

                            entry = {
                                'platform': bookmaker.title(),
                                'price': price,
                                'probability': prob
                            }

                            if point < 0:
                                self.events[sport][event_key]['spreads'][spread_key]['cover'].append(entry)
                            else:
                                self.events[sport][event_key]['spreads'][spread_key]['miss'].append(entry)

                elif market_type == 'totals':
                    # Over/Under totals
                    for outcome in outcomes:
                        sel = outcome.get('selection', '').lower()
                        point = outcome.get('point')
                        price = outcome.get('price')
                        if point is not None and price:
                            total_key = str(point)
                            prob = self._american_to_probability(price)

                            if total_key not in self.events[sport][event_key]['totals']:
                                self.events[sport][event_key]['totals'][total_key] = {
                                    'line': point,
                                    'over': [],
                                    'under': []
                                }

                            entry = {
                                'platform': bookmaker.title(),
                                'price': price,
                                'probability': prob
                            }

                            if 'over' in sel:
                                self.events[sport][event_key]['totals'][total_key]['over'].append(entry)
                            elif 'under' in sel:
                                self.events[sport][event_key]['totals'][total_key]['under'].append(entry)

    @staticmethod
    def _american_to_probability(odds: float) -> float:
        """Convert American odds to implied probability."""
        if odds > 0:
            return 100 / (odds + 100)
        else:
            return abs(odds) / (abs(odds) + 100)

    def find_best_lines(self) -> Dict:
        """Find best available lines for each market across all sports."""
        best = {}

        for sport, events in self.events.items():
            best[sport] = {}

            for event_key, event in events.items():
                best[sport][event_key] = {
                    'participant1': event['participant1'],
                    'participant2': event['participant2'],
                    'title': event['title'],
                    'sport': sport,
                    'moneyline': {},
                    'spreads': {},
                    'totals': {}
                }

                # Best moneyline
                for team, odds_list in event.get('moneyline', {}).items():
                    if odds_list:
                        best_odds = max(odds_list, key=lambda x: x['price'])
                        best[sport][event_key]['moneyline'][team] = best_odds

                # Best spreads
                for spread_key, spread_data in event.get('spreads', {}).items():
                    cover_odds = spread_data.get('cover', [])
                    miss_odds = spread_data.get('miss', [])

                    best[sport][event_key]['spreads'][spread_key] = {
                        'team': spread_data['team'],
                        'line': spread_data['line'],
                        'cover': max(cover_odds, key=lambda x: x['price']) if cover_odds else None,
                        'miss': max(miss_odds, key=lambda x: x['price']) if miss_odds else None
                    }

                # Best totals
                for total_key, total_data in event.get('totals', {}).items():
                    over_odds = total_data.get('over', [])
                    under_odds = total_data.get('under', [])

                    best[sport][event_key]['totals'][total_key] = {
                        'line': total_data['line'],
                        'over': max(over_odds, key=lambda x: x['price']) if over_odds else None,
                        'under': max(under_odds, key=lambda x: x['price']) if under_odds else None
                    }

        return best

    def print_best_lines(self, best: Dict):
        """Print best lines in a readable format."""
        for sport, events in best.items():
            if not events:
                continue

            print("\n" + "=" * 70)
            print(f"BEST LINES - {sport.upper()}")
            print("=" * 70)

            for event_key, event in sorted(events.items()):
                print(f"\n{event['participant1'].upper()} vs {event['participant2'].upper()}")
                print("-" * 50)

                # Moneyline
                ml = event.get('moneyline', {})
                if ml:
                    print("  MONEYLINE:")
                    for team, odds in ml.items():
                        price = odds['price']
                        prob = odds['probability']
                        platform = odds['platform']
                        print(f"    {team:20s} {price:+6.0f} ({prob:.0%}) [{platform}]")

                # Spreads
                spreads = event.get('spreads', {})
                if spreads:
                    main_spread_key = max(spreads.keys(),
                        key=lambda k: (1 if spreads[k]['cover'] else 0) + (1 if spreads[k]['miss'] else 0))
                    spread = spreads[main_spread_key]

                    print(f"  SPREAD ({spread['line']}):")
                    if spread['cover']:
                        c = spread['cover']
                        print(f"    {spread['team']:20s} -{spread['line']:<5} {c['price']:+6.0f} ({c['probability']:.0%}) [{c['platform']}]")
                    if spread['miss']:
                        m = spread['miss']
                        print(f"    {spread['team']:20s} +{spread['line']:<5} {m['price']:+6.0f} ({m['probability']:.0%}) [{m['platform']}]")

                # Totals
                totals = event.get('totals', {})
                if totals:
                    main_total_key = max(totals.keys(),
                        key=lambda k: (1 if totals[k]['over'] else 0) + (1 if totals[k]['under'] else 0))
                    total = totals[main_total_key]

                    print(f"  O/U ({total['line']}):")
                    if total['over']:
                        o = total['over']
                        print(f"    {'Over':20s} {total['line']:<6} {o['price']:+6.0f} ({o['probability']:.0%}) [{o['platform']}]")
                    if total['under']:
                        u = total['under']
                        print(f"    {'Under':20s} {total['line']:<6} {u['price']:+6.0f} ({u['probability']:.0%}) [{u['platform']}]")

    def check_arbitrage(self, best: Dict) -> List[Dict]:
        """Check for arbitrage opportunities in best lines."""
        opportunities = []

        for sport, events in best.items():
            for event_key, event in events.items():
                ml = event.get('moneyline', {})
                if len(ml) >= 2:
                    teams = list(ml.keys())
                    if len(teams) >= 2:
                        odds1 = ml[teams[0]]
                        odds2 = ml[teams[1]]

                        prob1 = odds1['probability']
                        prob2 = odds2['probability']
                        total_prob = prob1 + prob2

                        if total_prob < 1.0:
                            margin = (1.0 - total_prob) * 100
                            opportunities.append({
                                'sport': sport,
                                'event': f"{event['participant1']} vs {event['participant2']}",
                                'type': 'moneyline',
                                'margin': margin,
                                'side1': {'team': teams[0], **odds1},
                                'side2': {'team': teams[1], **odds2}
                            })

        return opportunities


def main():
    # Get list of available sports
    kalshi_sports = set(list_active_kalshi_sports())
    poly_sports = set(list_active_polymarket_sports())
    all_sports = sorted(kalshi_sports | poly_sports)

    parser = argparse.ArgumentParser(description='Find best lines across prediction markets and sportsbooks')
    parser.add_argument('--sports', '-s', nargs='+', default=['nba'],
                        choices=all_sports,
                        help=f'Sports to fetch (default: nba). Available: {", ".join(all_sports)}')
    parser.add_argument('--all', '-a', action='store_true',
                        help='Fetch all available sports')
    parser.add_argument('--no-sportsbooks', action='store_true',
                        help='Disable fetching from traditional sportsbooks (Kalshi/Polymarket only)')
    args = parser.parse_args()

    sports = all_sports if args.all else args.sports

    print(f"\nFetching: {', '.join(s.upper() for s in sports)}")

    finder = BestLinesFinder(sports=sports, include_sportsbooks=not args.no_sportsbooks)

    # Fetch all data
    finder.fetch_all()

    # Find best lines
    best = finder.find_best_lines()

    # Print results
    finder.print_best_lines(best)

    # Check for arbitrage
    print("\n" + "=" * 70)
    print("ARBITRAGE OPPORTUNITIES")
    print("=" * 70)

    arbs = finder.check_arbitrage(best)
    if arbs:
        for arb in sorted(arbs, key=lambda x: -x['margin']):
            print(f"\n[{arb['sport'].upper()}] {arb['event']} - {arb['type'].upper()}")
            print(f"  Margin: {arb['margin']:.2f}%")
            print(f"  {arb['side1']['team']:20s} {arb['side1']['price']:+6.0f} [{arb['side1']['platform']}]")
            print(f"  {arb['side2']['team']:20s} {arb['side2']['price']:+6.0f} [{arb['side2']['platform']}]")
    else:
        print("\nNo arbitrage opportunities found.")

    print()


if __name__ == "__main__":
    main()
