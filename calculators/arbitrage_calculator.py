"""
Arbitrage Calculator - Finds guaranteed profit opportunities
"""

from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime

@dataclass
class ArbitrageOpportunity:
    """Represents an arbitrage opportunity"""
    game_id: str
    game_info: str
    market_type: str
    
    # Bet 1
    bookmaker_1: str
    selection_1: str
    odds_1: float
    stake_1: float
    
    # Bet 2
    bookmaker_2: str
    selection_2: str
    odds_2: float
    stake_2: float
    
    # Returns
    total_stake: float
    guaranteed_return: float
    profit: float
    roi: float  # Return on Investment %
    
    detected_at: datetime

class ArbitrageCalculator:
    """Calculate arbitrage opportunities from odds data"""
    
    @staticmethod
    def american_to_decimal(american_odds: float) -> float:
        """Convert American odds to decimal"""
        if american_odds > 0:
            return (american_odds / 100) + 1
        else:
            return (100 / abs(american_odds)) + 1
    
    @staticmethod
    def decimal_to_implied_probability(decimal_odds: float) -> float:
        """Convert decimal odds to implied probability"""
        return 1 / decimal_odds
    
    @staticmethod
    def calculate_arbitrage_stakes(odds_1: float, odds_2: float, total_stake: float = 100) -> Tuple[float, float, float]:
        """
        Calculate optimal stake distribution for arbitrage
        
        Args:
            odds_1: Decimal odds for outcome 1
            odds_2: Decimal odds for outcome 2
            total_stake: Total amount to wager (default $100)
            
        Returns:
            (stake_1, stake_2, guaranteed_return)
        """
        # Calculate implied probabilities
        prob_1 = 1 / odds_1
        prob_2 = 1 / odds_2
        
        # Total probability (should be < 1 for arbitrage)
        total_prob = prob_1 + prob_2
        
        if total_prob >= 1:
            return None, None, None  # No arbitrage
        
        # Calculate optimal stakes
        stake_1 = total_stake * (prob_1 / total_prob)
        stake_2 = total_stake * (prob_2 / total_prob)
        
        # Guaranteed return (same regardless of outcome)
        guaranteed_return = stake_1 * odds_1  # or stake_2 * odds_2
        
        return stake_1, stake_2, guaranteed_return
    
    @staticmethod
    def find_two_way_arbitrage(odds_data: List[Dict]) -> List[ArbitrageOpportunity]:
        """
        Find arbitrage opportunities in two-way markets (moneyline, totals)
        
        odds_data format:
        [
            {
                'bookmaker': 'fanduel',
                'selection': 'Team A',
                'odds': -110,
                'market_type': 'h2h'
            },
            ...
        ]
        """
        opportunities = []
        
        # Group by market type and outcome pairs
        markets = {}
        for odd in odds_data:
            key = odd['market_type']
            if key not in markets:
                markets[key] = []
            markets[key].append(odd)
        
        # Check each market
        for market_type, market_odds in markets.items():
            # For two-way markets (moneyline, totals)
            if market_type in ['h2h', 'totals']:
                opportunities.extend(
                    ArbitrageCalculator._find_best_two_way_arb(market_type, market_odds)
                )
        
        return opportunities
    
    @staticmethod
    def _find_best_two_way_arb(market_type: str, odds_list: List[Dict]) -> List[ArbitrageOpportunity]:
        """Find best arbitrage in a two-way market"""
        opportunities = []
        
        # Group by selection (team/over/under)
        by_selection = {}
        for odd in odds_list:
            selection = odd['selection']
            if selection not in by_selection:
                by_selection[selection] = []
            by_selection[selection].append(odd)
        
        # Need exactly 2 sides for two-way arbitrage
        selections = list(by_selection.keys())
        if len(selections) != 2:
            return opportunities
        
        selection_1, selection_2 = selections
        
        # Find best odds for each side
        best_1 = max(by_selection[selection_1], key=lambda x: x['odds'])
        best_2 = max(by_selection[selection_2], key=lambda x: x['odds'])
        
        # Convert to decimal
        decimal_1 = ArbitrageCalculator.american_to_decimal(best_1['odds'])
        decimal_2 = ArbitrageCalculator.american_to_decimal(best_2['odds'])
        
        # Calculate arbitrage
        total_stake = 100  # $100 default
        stake_1, stake_2, guaranteed_return = ArbitrageCalculator.calculate_arbitrage_stakes(
            decimal_1, decimal_2, total_stake
        )
        
        if stake_1 is None:  # No arbitrage
            return opportunities
        
        profit = guaranteed_return - total_stake
        roi = (profit / total_stake) * 100
        
        # Only return if there's actual profit (accounting for fees/vig)
        if roi > 0.5:  # At least 0.5% profit to be worth it
            opp = ArbitrageOpportunity(
                game_id=best_1.get('game_id', ''),
                game_info=best_1.get('game_info', ''),
                market_type=market_type,
                bookmaker_1=best_1['bookmaker'],
                selection_1=selection_1,
                odds_1=best_1['odds'],
                stake_1=round(stake_1, 2),
                bookmaker_2=best_2['bookmaker'],
                selection_2=selection_2,
                odds_2=best_2['odds'],
                stake_2=round(stake_2, 2),
                total_stake=total_stake,
                guaranteed_return=round(guaranteed_return, 2),
                profit=round(profit, 2),
                roi=round(roi, 2),
                detected_at=datetime.utcnow()
            )
            opportunities.append(opp)
        
        return opportunities
    
    @staticmethod
    def find_spreads_arbitrage(odds_data: List[Dict]) -> List[ArbitrageOpportunity]:
        """
        Find arbitrage in spread markets
        Need to match opposite spreads (e.g., -3.5 vs +3.5)
        """
        opportunities = []
        
        # Group by point spread
        by_point = {}
        for odd in odds_data:
            if odd.get('point') is not None:
                point = odd['point']
                # Group positive and negative versions together
                abs_point = abs(point)
                if abs_point not in by_point:
                    by_point[abs_point] = {'positive': [], 'negative': []}
                
                if point > 0:
                    by_point[abs_point]['positive'].append(odd)
                else:
                    by_point[abs_point]['negative'].append(odd)
        
        # Check each spread pair
        for point, sides in by_point.items():
            if not sides['positive'] or not sides['negative']:
                continue
            
            # Find best odds for each side
            best_positive = max(sides['positive'], key=lambda x: x['odds'])
            best_negative = max(sides['negative'], key=lambda x: x['odds'])
            
            # Convert to decimal
            decimal_pos = ArbitrageCalculator.american_to_decimal(best_positive['odds'])
            decimal_neg = ArbitrageCalculator.american_to_decimal(best_negative['odds'])
            
            # Calculate arbitrage
            total_stake = 100
            stake_pos, stake_neg, guaranteed_return = ArbitrageCalculator.calculate_arbitrage_stakes(
                decimal_pos, decimal_neg, total_stake
            )
            
            if stake_pos is None:
                continue
            
            profit = guaranteed_return - total_stake
            roi = (profit / total_stake) * 100
            
            if roi > 0.5:
                opp = ArbitrageOpportunity(
                    game_id=best_positive.get('game_id', ''),
                    game_info=best_positive.get('game_info', ''),
                    market_type='spreads',
                    bookmaker_1=best_positive['bookmaker'],
                    selection_1=f"{best_positive['selection']} ({best_positive['point']:+.1f})",
                    odds_1=best_positive['odds'],
                    stake_1=round(stake_pos, 2),
                    bookmaker_2=best_negative['bookmaker'],
                    selection_2=f"{best_negative['selection']} ({best_negative['point']:+.1f})",
                    odds_2=best_negative['odds'],
                    stake_2=round(stake_neg, 2),
                    total_stake=total_stake,
                    guaranteed_return=round(guaranteed_return, 2),
                    profit=round(profit, 2),
                    roi=round(roi, 2),
                    detected_at=datetime.utcnow()
                )
                opportunities.append(opp)
        
        return opportunities