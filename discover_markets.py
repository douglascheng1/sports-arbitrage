"""
Market Discovery Script
Queries Kalshi and Polymarket APIs to find all available sports/event markets.
"""

import requests
from collections import defaultdict


def discover_kalshi_series():
    """Discover all Kalshi series tickers for sports."""
    print("=" * 70)
    print("KALSHI SERIES DISCOVERY")
    print("=" * 70)

    base_url = "https://api.elections.kalshi.com/trade-api/v2"

    # Known patterns for sports series
    # Format: KX{SPORT}{TYPE} e.g., KXNBAGAME, KXNFLSPREAD
    sport_prefixes = [
        'KXNBA',    # NBA Basketball
        'KXNFL',    # NFL Football
        'KXMLB',    # MLB Baseball
        'KXNHL',    # NHL Hockey
        'KXUFC',    # UFC/MMA
        'KXMMA',    # MMA
        'KXTEN',    # Tennis
        'KXGOLF',   # Golf
        'KXPGA',    # PGA Golf
        'KXSOC',    # Soccer
        'KXBOX',    # Boxing
        'KXF1',     # Formula 1
        'KXNAS',    # NASCAR
        'KXNCAA',   # College sports
        'KXCFB',    # College Football
        'KXCBB',    # College Basketball
        'KXWTA',    # WTA Tennis
        'KXATP',    # ATP Tennis
    ]

    market_types = ['GAME', 'SPREAD', 'TOTAL', 'FIGHT', 'MATCH', 'WINNER', 'OVER', 'ML', 'OU']

    found_series = {}

    print("\nSearching for sports series...")

    # Try each combination
    for prefix in sport_prefixes:
        for mtype in market_types:
            series_ticker = f"{prefix}{mtype}"
            try:
                response = requests.get(
                    f"{base_url}/markets",
                    params={'series_ticker': series_ticker, 'limit': 5},
                    timeout=10
                )
                if response.status_code == 200:
                    markets = response.json().get('markets', [])
                    if markets:
                        found_series[series_ticker] = {
                            'count': len(markets),
                            'sample': markets[0].get('title', '')[:60]
                        }
                        print(f"  ✓ {series_ticker:25s} - Found markets")
            except:
                pass

        # Also try just the prefix (might have subtypes)
        try:
            response = requests.get(
                f"{base_url}/series",
                params={'ticker': prefix},
                timeout=10
            )
            if response.status_code == 200:
                series_data = response.json().get('series', [])
                for s in series_data:
                    ticker = s.get('ticker', '')
                    if ticker and ticker not in found_series:
                        found_series[ticker] = {
                            'count': 0,
                            'sample': s.get('title', '')
                        }
        except:
            pass

    # Also search by getting all series and filtering
    print("\nFetching complete series list...")
    try:
        response = requests.get(f"{base_url}/series", params={'limit': 10000}, timeout=60)
        if response.status_code == 200:
            all_series = response.json().get('series', [])
            print(f"  Found {len(all_series)} total series")

            # Filter for sports-related
            sports_keywords = ['NBA', 'NFL', 'MLB', 'NHL', 'UFC', 'MMA', 'TENNIS', 'GOLF',
                             'PGA', 'SOCCER', 'BOX', 'F1', 'NASCAR', 'NCAA', 'COLLEGE',
                             'GAME', 'SPREAD', 'TOTAL', 'FIGHT', 'MATCH']

            for s in all_series:
                ticker = s.get('ticker', '')
                title = s.get('title', '')
                ticker_upper = ticker.upper()

                if any(kw in ticker_upper for kw in sports_keywords):
                    if ticker not in found_series:
                        found_series[ticker] = {
                            'count': 0,
                            'sample': title[:60] if title else ''
                        }
    except Exception as e:
        print(f"  Error: {e}")

    # Get market counts for found series
    print("\nGetting market counts...")
    for ticker in list(found_series.keys()):
        try:
            response = requests.get(
                f"{base_url}/markets",
                params={'series_ticker': ticker, 'status': 'open', 'limit': 1},
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                # The API returns cursor info with count
                markets = data.get('markets', [])
                if markets:
                    found_series[ticker]['count'] = 'active'
                    found_series[ticker]['sample'] = markets[0].get('title', '')[:60]
                else:
                    found_series[ticker]['count'] = 'no active'
        except:
            pass

    # Categorize by sport
    sports_categories = {
        'NBA': [],
        'NFL': [],
        'MLB': [],
        'NHL': [],
        'UFC/MMA': [],
        'Tennis': [],
        'Golf': [],
        'Soccer': [],
        'Boxing': [],
        'Racing': [],
        'College': [],
        'Other': []
    }

    for ticker, info in found_series.items():
        ticker_upper = ticker.upper()
        categorized = False

        if 'NBA' in ticker_upper:
            sports_categories['NBA'].append((ticker, info))
            categorized = True
        elif 'NFL' in ticker_upper:
            sports_categories['NFL'].append((ticker, info))
            categorized = True
        elif 'MLB' in ticker_upper:
            sports_categories['MLB'].append((ticker, info))
            categorized = True
        elif 'NHL' in ticker_upper:
            sports_categories['NHL'].append((ticker, info))
            categorized = True
        elif 'UFC' in ticker_upper or 'MMA' in ticker_upper or 'FIGHT' in ticker_upper:
            sports_categories['UFC/MMA'].append((ticker, info))
            categorized = True
        elif 'TENNIS' in ticker_upper or 'ATP' in ticker_upper or 'WTA' in ticker_upper:
            sports_categories['Tennis'].append((ticker, info))
            categorized = True
        elif 'GOLF' in ticker_upper or 'PGA' in ticker_upper:
            sports_categories['Golf'].append((ticker, info))
            categorized = True
        elif 'SOCCER' in ticker_upper or 'FIFA' in ticker_upper or 'MLS' in ticker_upper:
            sports_categories['Soccer'].append((ticker, info))
            categorized = True
        elif 'BOX' in ticker_upper:
            sports_categories['Boxing'].append((ticker, info))
            categorized = True
        elif 'F1' in ticker_upper or 'NASCAR' in ticker_upper or 'RACING' in ticker_upper:
            sports_categories['Racing'].append((ticker, info))
            categorized = True
        elif 'NCAA' in ticker_upper or 'COLLEGE' in ticker_upper or 'CFB' in ticker_upper or 'CBB' in ticker_upper:
            sports_categories['College'].append((ticker, info))
            categorized = True

        if not categorized:
            sports_categories['Other'].append((ticker, info))

    # Print results
    print("\n" + "=" * 70)
    print("KALSHI SPORTS SERIES BY CATEGORY")
    print("=" * 70)

    for category, series_list in sports_categories.items():
        if series_list:
            print(f"\n{category}:")
            for ticker, info in sorted(series_list):
                status = info['count']
                sample = info['sample'][:50] if info['sample'] else ''
                print(f"  {ticker:30s} [{status}] {sample}")

    return found_series


def discover_polymarket_sports():
    """Discover Polymarket sports events and their series IDs."""
    print("\n" + "=" * 70)
    print("POLYMARKET SPORTS DISCOVERY")
    print("=" * 70)

    gamma_api = "https://gamma-api.polymarket.com"

    # Search for sports events directly
    sports_queries = ['NBA', 'NFL', 'MLB', 'NHL', 'UFC', 'Tennis', 'Golf', 'Soccer', 'Boxing']

    found_events = {}

    for query in sports_queries:
        print(f"\nSearching for '{query}' events...")
        try:
            response = requests.get(
                f"{gamma_api}/events",
                params={'query': query, 'active': 'true', 'limit': 50},
                timeout=30
            )
            if response.status_code == 200:
                events = response.json()
                print(f"  Found {len(events)} events")

                for event in events[:10]:
                    title = event.get('title', '')
                    event_id = event.get('id', '')
                    series_id = event.get('seriesId') or event.get('series_id', '')
                    markets = event.get('markets', [])
                    end_date = event.get('endDate', '')[:10] if event.get('endDate') else ''

                    # Check if it's a game market (not futures)
                    is_game = any(kw in title.lower() for kw in ['vs', 'at ', '@', 'spread', 'o/u'])

                    found_events[event_id] = {
                        'title': title,
                        'series_id': series_id,
                        'market_count': len(markets),
                        'end_date': end_date,
                        'is_game': is_game,
                        'category': query
                    }

                    print(f"    {'[GAME]' if is_game else '[FUTURES]'} {title[:50]}...")
                    if series_id:
                        print(f"         series_id={series_id}")

        except Exception as e:
            print(f"  Error: {e}")

    # Get series IDs for known categories
    print("\n" + "-" * 70)
    print("POLYMARKET SERIES IDS (for game markets)")
    print("-" * 70)

    series_by_sport = defaultdict(set)
    for event_id, info in found_events.items():
        if info['series_id'] and info['is_game']:
            series_by_sport[info['category']].add(info['series_id'])

    for sport, series_ids in sorted(series_by_sport.items()):
        print(f"\n  {sport}:")
        for sid in sorted(series_ids):
            print(f"    series_id: {sid}")

    # Also check by tag/slug
    print("\n" + "-" * 70)
    print("CHECKING BY TAG SLUG")
    print("-" * 70)

    tag_slugs = ['nba', 'nfl', 'mlb', 'nhl', 'ufc', 'tennis', 'golf', 'soccer', 'boxing', 'mma']

    for slug in tag_slugs:
        try:
            response = requests.get(
                f"{gamma_api}/markets",
                params={'tag_slug': slug, 'active': 'true', 'limit': 10},
                timeout=30
            )
            if response.status_code == 200:
                markets = response.json()
                if markets:
                    print(f"\n  {slug}: {len(markets)} markets found")
                    for m in markets[:3]:
                        q = m.get('question', '')[:50]
                        print(f"    - {q}...")
        except Exception as e:
            print(f"\n  {slug}: Error - {e}")

    return found_events


def main():
    print("\n" + "=" * 70)
    print("  MARKET DISCOVERY - KALSHI & POLYMARKET")
    print("=" * 70 + "\n")

    kalshi_series = discover_kalshi_series()
    poly_events = discover_polymarket_sports()

    # Final summary
    print("\n" + "=" * 70)
    print("DISCOVERY COMPLETE")
    print("=" * 70)

    print("""
Next steps:
1. Create sports_config.py with discovered series tickers
2. Update scrapers to use config
3. Test with each sport
""")


if __name__ == "__main__":
    main()
