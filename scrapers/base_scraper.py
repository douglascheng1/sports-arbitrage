from abc import ABC, abstractmethod
from typing import List, Dict, Any
from datetime import datetime

class BaseScraper(ABC):
    """Abstract base class for all odds scrapers"""
    
    def __init__(self, source_name: str):
        self.source_name = source_name
        self.last_fetch_time = None
        
    @abstractmethod
    def fetch_odds(self, sport: str, markets: List[str]) -> Dict[str, Any]:
        """
        Fetch odds from the source
        
        Args:
            sport: Sport identifier (e.g., 'basketball_nba')
            markets: List of market types (e.g., ['h2h', 'spreads', 'totals'])
            
        Returns:
            Dictionary containing odds data
        """
        pass
    
    @abstractmethod
    def normalize_data(self, raw_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Normalize raw API data into standard format
        
        Args:
            raw_data: Raw data from API
            
        Returns:
            List of normalized odds dictionaries
        """
        pass
    
    def get_last_fetch_time(self) -> datetime:
        """Return the last time odds were fetched"""
        return self.last_fetch_time
    
    def set_last_fetch_time(self, timestamp: datetime):
        """Set the last fetch time"""
        self.last_fetch_time = timestamp
        
    @staticmethod
    def american_to_decimal(american_odds: float) -> float:
        """Convert American odds to decimal odds"""
        if american_odds > 0:
            return (american_odds / 100) + 1
        else:
            return (100 / abs(american_odds)) + 1
    
    @staticmethod
    def decimal_to_american(decimal_odds: float) -> float:
        """Convert decimal odds to American odds"""
        if decimal_odds >= 2:
            return (decimal_odds - 1) * 100
        else:
            return -100 / (decimal_odds - 1)
    
    @staticmethod
    def odds_to_probability(american_odds: float) -> float:
        """Convert American odds to implied probability"""
        if american_odds > 0:
            return 100 / (american_odds + 100)
        else:
            return abs(american_odds) / (abs(american_odds) + 100)