# Sports Arbitrage Development Log

## Project Overview

This project scrapes prediction market odds (Kalshi, Polymarket) and sportsbook odds (The Odds API) to find arbitrage opportunities in NBA betting markets.

## Directory Structure

```
sports-arbitrage/
├── best_lines.py                 # Main tool - compares odds across platforms
├── sports_config.py              # Multi-sport configuration (series tickers, team aliases)
├── discover_markets.py           # Market discovery script
├── scrapers/
│   ├── __init__.py               # Package file
│   ├── base_scraper.py           # Abstract base class for all scrapers
│   ├── kalshi_scraper.py         # Kalshi prediction market scraper
│   ├── polymarket_scraper.py     # Polymarket prediction market scraper
│   └── odds_api_scraper.py       # The Odds API sportsbook scraper
├── calculators/
│   └── arbitrage_calculator.py   # Arbitrage calculation utilities
├── config.py                     # Configuration management
├── models.py                     # SQLAlchemy database models
├── database.py                   # Database connection
├── sports_arbitrage.db           # SQLite database
├── requirements.txt              # Python dependencies
├── .env                          # API keys (not in git)
├── DEVELOPMENT_LOG.md            # This file
└── venv/                         # Virtual environment
```

---

## Recent Work (January 29, 2026)

### Kalshi Scraper Updates

Updated `scrapers/kalshi_scraper.py` to handle spreads and totals like the Polymarket scraper.

#### Changes Made:

1. **`group_by_game()` method (lines 274-340)**
   - Previously: Only handled moneyline (h2h) markets
   - Now: Handles all market types (moneyline, spreads, totals)
   - Returns a dict with structured data:
   ```python
   {
       'game_id': {
           'game_id': str,
           'title': str,
           'sport': str,
           'commence_time': datetime,
           'source': 'kalshi',
           'moneyline': {team: {price, probability, raw_price}, ...},
           'spreads': [{team, line, volume, outcomes}, ...],
           'totals': [{line, volume, outcomes}, ...]
       }
   }
   ```

2. **Added `get_formatted_games()` method (lines 342-377)**
   - Provides backward compatibility with code expecting the old list format
   - Returns only moneyline data in the original structure with `odds` key

3. **Updated test output (`__main__` block, lines 387-434)**
   - Now displays moneyline, main spread, and O/U for each game
   - Matches Polymarket's display format

#### Example Output:
```
Brooklyn at Denver Winner?
  Moneyline:
    Denver                 -264 (72%)
    Brooklyn               +251 (28%)
  Spread: Denver +7.5
    Denver -7.5            +111 (48%)
    Denver +7.5            -111 (52%)
  O/U 208.5:
    Over 208.5             -106 (52%)
    Under 208.5            +106 (48%)
```

---

### Best Lines Finder (January 29, 2026)

Created `best_lines.py` - compares odds across Kalshi and Polymarket to find:
1. **Best available line** for each market (moneyline, spread, totals)
2. **Arbitrage opportunities** when combined probabilities < 100%

#### Features:
- Team name normalization for cross-platform matching
- Unified data structure combining both platforms
- Shows which platform has the best odds for each side
- Calculates arbitrage margin when opportunities exist

#### Example Output:
```
NETS @ NUGGETS
--------------------------------------------------
  MONEYLINE:
    nuggets           -190 (66%) [Polymarket]
    nets              +251 (28%) [Kalshi]
  SPREAD (7.5):
    nuggets         -7.5     +111 (48%) [Kalshi]
  O/U (226.5):
    Over            226.5    +488 (17%) [Kalshi]

ARBITRAGE OPPORTUNITIES
======================================================================
nets @ nuggets - MONEYLINE
  Margin: 6.00%
  nuggets           -190 [Polymarket]
  nets              +251 [Kalshi]
```

---

## How to Run

```bash
# Best lines finder - single sport (default: NBA)
python best_lines.py

# Best lines finder - specific sport(s)
python best_lines.py -s nba
python best_lines.py -s nhl ufc
python best_lines.py --all   # All sports

# Individual scrapers (for testing)
cd scrapers
python kalshi_scraper.py --sport nba
python polymarket_scraper.py --sport ufc
```

### Available Sports
- `nba` - NBA Basketball
- `nfl` - NFL Football
- `mlb` - MLB Baseball
- `nhl` - NHL Hockey
- `ufc` - UFC / MMA
- `tennis` - Tennis (ATP)
- `boxing` - Boxing
- `f1` - Formula 1
- `golf` - Golf (Polymarket only)
- `soccer` - Soccer (Polymarket only)

---

## API Endpoints

### Kalshi
- Base URL: `https://api.elections.kalshi.com/trade-api/v2`
- Markets endpoint: `/markets`
- Series tickers:
  - `KXNBAGAME` - Moneyline
  - `KXNBASPREAD` - Point spreads
  - `KXNBATOTAL` - Over/Under totals

### Polymarket
- Gamma API: `https://gamma-api.polymarket.com` (market discovery)
- CLOB API: `https://clob.polymarket.com` (real-time pricing)
- NBA Series ID: `10345`

---

## Data Format Comparison

| Aspect | Kalshi | Polymarket |
|--------|--------|------------|
| Price format | Cents (0-100) | Probability (0-1) |
| Bid/Ask data | Yes | No |
| Market structure | Individual contracts per team | Markets bundled in events |
| Date filtering | Encoded in ticker (26JAN29) | Event end dates |

---

---

### Multi-Sport Configuration (January 29, 2026)

Created `sports_config.py` with discovered market series for all sports.

**Kalshi Series Tickers (Active):**
| Sport | Moneyline | Spread | Totals |
|-------|-----------|--------|--------|
| NBA | `KXNBAGAME` | `KXNBASPREAD` | `KXNBATOTAL` |
| NFL | - | `KXNFLSPREAD` | `KXNFLTOTAL` |
| MLB | `KXMLBGAME` | - | - |
| NHL | `KXNHLGAME` | `KXNHLSPREAD` | `KXNHLTOTAL` |
| UFC | `KXUFCFIGHT` | - | - |
| Tennis | `KXATPMATCH` | - | - |
| Boxing | `KXBOXING` | - | - |
| F1 | `KXF1` | - | - |

**Polymarket Access:**
| Sport | series_id | tag_slug |
|-------|-----------|----------|
| NBA | `10345` | `nba` |
| NHL | `10346` | `nhl` |
| NFL | - | `nfl` |
| MLB | - | `mlb` |
| UFC | - | `ufc` |
| Soccer | - | `soccer` |
| Boxing | - | `boxing` |
| Tennis | - | `tennis` |
| Golf | - | `golf` |

---

## Potential Next Steps

1. **Add sportsbooks to best_lines.py**
   - Integrate `odds_api_scraper.py` to compare prediction markets vs sportsbooks
   - More arbitrage opportunities between different market types

2. **Real-time monitoring**
   - Add continuous polling with alerts for arbitrage opportunities
   - Discord/Telegram notifications when margin > threshold

3. **Spread arbitrage**
   - Match equivalent spreads across platforms (Team A -7.5 = Team B +7.5)
   - Currently only comparing same-team spreads

4. **Volume/liquidity filtering**
   - Only show opportunities with sufficient liquidity to execute
   - Filter out low-volume markets

5. **Stake calculator**
   - Calculate optimal stake sizes for arbitrage bets
   - Account for platform fees

---

## Key Files

| File | Purpose |
|------|---------|
| `best_lines.py` | **Main tool** - finds best lines across all platforms (multi-sport) |
| `sports_config.py` | Sports configuration (series tickers, team aliases) |
| `discover_markets.py` | Market discovery script |
| `PROGRESS.md` | Development progress tracking |
| `scrapers/kalshi_scraper.py` | Kalshi prediction market scraper (multi-sport) |
| `scrapers/polymarket_scraper.py` | Polymarket prediction market scraper (multi-sport) |
| `scrapers/odds_api_scraper.py` | Traditional sportsbooks (DraftKings, FanDuel, etc.) |
| `scrapers/base_scraper.py` | Base class for all scrapers |
| `calculators/arbitrage_calculator.py` | Arbitrage calculation utilities |

> **Cleanup (Jan 29, 2026):** Removed old/unused files: `main.py`, `find_arbitrage.py`, `cross_platform_arbitrage.py`, `test_*.py`, `setup_claude_code.py`, debug JSON files, `__pycache__/`

---

## Notes

- Both scrapers convert probabilities to American odds using the same formula
- Kalshi uses mid-price `(bid + ask) / 2` for better accuracy
- Spread lines may differ between platforms (market inefficiency = opportunity)
- Totals lines also differ between platforms
