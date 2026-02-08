from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class Game(Base):
    __tablename__ = 'games'
    
    id = Column(String, primary_key=True)  # API's game ID
    sport = Column(String, nullable=False, index=True)
    commence_time = Column(DateTime, nullable=False, index=True)
    home_team = Column(String, nullable=False)
    away_team = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    odds = relationship('Odds', back_populates='game', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f"<Game {self.away_team} @ {self.home_team} - {self.commence_time}>"

class Odds(Base):
    __tablename__ = 'odds'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    game_id = Column(String, ForeignKey('games.id'), nullable=False, index=True)
    bookmaker = Column(String, nullable=False, index=True)
    market_type = Column(String, nullable=False)  # h2h, spreads, totals
    
    # For moneyline (h2h)
    selection = Column(String)  # team name
    price = Column(Float)  # American odds
    
    # For spreads
    point = Column(Float, nullable=True)  # spread value
    
    # Metadata
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationship
    game = relationship('Game', back_populates='odds')
    
    # Composite index for fast queries
    __table_args__ = (
        Index('idx_game_bookmaker_market', 'game_id', 'bookmaker', 'market_type'),
        Index('idx_timestamp', 'timestamp'),
    )
    
    def __repr__(self):
        return f"<Odds {self.bookmaker} - {self.selection}: {self.price}>"

class ArbitrageOpportunity(Base):
    __tablename__ = 'arbitrage_opportunities'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    game_id = Column(String, ForeignKey('games.id'), nullable=False)
    market_type = Column(String, nullable=False)
    
    # Arbitrage details
    edge_percentage = Column(Float, nullable=False)
    
    # Bet 1
    bookmaker_1 = Column(String, nullable=False)
    selection_1 = Column(String, nullable=False)
    odds_1 = Column(Float, nullable=False)
    stake_1 = Column(Float, nullable=False)
    
    # Bet 2
    bookmaker_2 = Column(String, nullable=False)
    selection_2 = Column(String, nullable=False)
    odds_2 = Column(Float, nullable=False)
    stake_2 = Column(Float, nullable=False)
    
    # Expected return
    total_stake = Column(Float, nullable=False)
    guaranteed_profit = Column(Float, nullable=False)
    
    # Metadata
    detected_at = Column(DateTime, default=datetime.utcnow, index=True)
    is_active = Column(Integer, default=1)  # 1 for active, 0 for closed
    
    def __repr__(self):
        return f"<Arbitrage {self.edge_percentage}% edge on game {self.game_id}>"