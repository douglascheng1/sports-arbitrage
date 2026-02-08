# This file makes scrapers a Python package
from .base_scraper import BaseScraper
from .odds_api_scraper import OddsAPIScraper

__all__ = ['BaseScraper', 'OddsAPIScraper']