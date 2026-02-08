import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # API Keys
    ODDS_API_KEY = os.getenv('ODDS_API_KEY')

    # Database
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///sports_arbitrage.db')

    # The Odds API Settings
    ODDS_API_BASE_URL = 'https://api.the-odds-api.com/v4'

    # Sports to track
    SPORT = os.getenv('SPORT', 'basketball_nba')
    SPORTS_LIST = os.getenv('SPORTS_LIST', 'nba').split(',')

    # Markets to track
    MARKETS = ['h2h', 'spreads', 'totals']  # moneyline, spreads, over/under

    # Bookmakers to track (start with major US books)
    BOOKMAKERS = [
        'fanduel',
        'draftkings',
        'betmgm',
        'pointsbet',
        'wynnbet'
    ]

    # Update frequency
    UPDATE_INTERVAL_SECONDS = int(os.getenv('UPDATE_INTERVAL_SECONDS', 300))

    # Odds format
    ODDS_FORMAT = 'american'  # can be 'decimal' or 'american'

    # Prediction Markets
    ENABLE_KALSHI = os.getenv('ENABLE_KALSHI', 'false').lower() == 'true'
    ENABLE_POLYMARKET = os.getenv('ENABLE_POLYMARKET', 'true').lower() == 'true'

    KALSHI_API_KEY = os.getenv('KALSHI_API_KEY')
    KALSHI_API_SECRET = os.getenv('KALSHI_API_SECRET')

    # Alerts
    DISCORD_WEBHOOK_URL = os.getenv('DISCORD_WEBHOOK_URL')
    MIN_ARB_MARGIN = float(os.getenv('MIN_ARB_MARGIN', '0.5'))  # Minimum margin % to alert

    # Scheduler
    SCHEDULER_INTERVAL_HOURS = int(os.getenv('SCHEDULER_INTERVAL_HOURS', 8))

config = Config()