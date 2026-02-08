import requests
from typing import List, Dict, Any
from datetime import datetime
from base_scraper import BaseScraper
from config import config

class OddsAPIScraper(BaseScraper):
    """Scraper for The Odds API"""
    
    def __init__(self, api_key: str = None):
        super().__init__("the_odds_api")
        self.api_key = api_key or config.ODDS_API_KEY
        self.base_url = config.ODDS_API_BASE_URL
        
        if not self.api_key:
            raise ValueError("ODDS_API_KEY is required")
    
    def fetch_odds(self, sport: str, markets: List[str]) -> Dict[str, Any]:
        """
        Fetch odds from The Odds API
        
        Args:
            sport: Sport key (e.g., 'basketball_nba')
            markets: List of markets (e.g., ['h2h', 'spreads', 'totals'])
        """
        url = f"{self.base_url}/sports/{sport}/odds"
        
        params = {
            'apiKey': self.api_key,
            'regions': 'us',  # US bookmakers
            'markets': ','.join(markets),
            'oddsFormat': config.ODDS_FORMAT,
            'dateFormat': 'iso'
        }
        
        # Add bookmakers filter if specified
        if config.BOOKMAKERS:
            params['bookmakers'] = ','.join(config.BOOKMAKERS)
        
        try:
            print(f"Fetching odds from {url}...")
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            self.set_last_fetch_time(datetime.utcnow())
            
            # Check remaining requests
            remaining = response.headers.get('x-requests-remaining')
            used = response.headers.get('x-requests-used')
            print(f"API Requests - Used: {used}, Remaining: {remaining}")
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching odds: {e}")
            raise
    
    def normalize_data(self, raw_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Normalize The Odds API data into our standard format
        
        Returns list of dictionaries with structure:
        {
            'game_id': str,
            'sport': str,
            'commence_time': datetime,
            'home_team': str,
            'away_team': str,
            'odds': [
                {
                    'bookmaker': str,
                    'market_type': str,
                    'outcomes': [
                        {'selection': str, 'price': float, 'point': float or None}
                    ]
                }
            ]
        }
        """
        normalized_games = []
        
        for game in raw_data:
            normalized_game = {
                'game_id': game['id'],
                'sport': game['sport_key'],
                'commence_time': datetime.fromisoformat(game['commence_time'].replace('Z', '+00:00')),
                'home_team': game['home_team'],
                'away_team': game['away_team'],
                'odds': []
            }
            
            # Process each bookmaker
            for bookmaker_data in game.get('bookmakers', []):
                bookmaker_name = bookmaker_data['key']
                
                # Process each market
                for market in bookmaker_data.get('markets', []):
                    market_type = market['key']
                    
                    normalized_market = {
                        'bookmaker': bookmaker_name,
                        'market_type': market_type,
                        'outcomes': []
                    }
                    
                    # Process outcomes
                    for outcome in market.get('outcomes', []):
                        normalized_outcome = {
                            'selection': outcome['name'],
                            'price': outcome['price'],
                            'point': outcome.get('point')  # For spreads/totals
                        }
                        normalized_market['outcomes'].append(normalized_outcome)
                    
                    normalized_game['odds'].append(normalized_market)
            
            normalized_games.append(normalized_game)
        
        return normalized_games
    
    def get_sports(self) -> List[Dict[str, Any]]:
        """Get list of available sports"""
        url = f"{self.base_url}/sports"
        params = {'apiKey': self.api_key}
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching sports list: {e}")
            raise