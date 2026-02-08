"""
Database models and setup for sports arbitrage tracking.
"""

import os
import sys
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import config

Base = declarative_base()


class User(Base):
    """User accounts for future auth."""
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False)
    username = Column(String(100), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)

    # Alert preferences
    discord_webhook = Column(String(500))
    min_arb_margin = Column(Float, default=0.5)
    alerts_enabled = Column(Boolean, default=True)

    def __repr__(self):
        return f"<User {self.username}>"


class OddsSnapshot(Base):
    """Snapshot of odds at a point in time."""
    __tablename__ = 'odds_snapshots'

    id = Column(Integer, primary_key=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    sport = Column(String(50), index=True)
    event_key = Column(String(200), index=True)
    participant1 = Column(String(100))
    participant2 = Column(String(100))
    market_type = Column(String(50))  # moneyline, spread, total

    # Best odds found
    team1_best_odds = Column(Float)
    team1_best_platform = Column(String(50))
    team2_best_odds = Column(Float)
    team2_best_platform = Column(String(50))

    # Raw data as JSON string for debugging
    raw_data = Column(Text)

    def __repr__(self):
        return f"<OddsSnapshot {self.event_key} @ {self.timestamp}>"


class ArbitrageOpportunity(Base):
    """Detected arbitrage opportunities."""
    __tablename__ = 'arbitrage_opportunities'

    id = Column(Integer, primary_key=True)
    detected_at = Column(DateTime, default=datetime.utcnow, index=True)
    resolved_at = Column(DateTime)  # When the opportunity closed

    sport = Column(String(50), index=True)
    event_key = Column(String(200))
    event_name = Column(String(300))
    market_type = Column(String(50))

    # Side 1
    side1_team = Column(String(100))
    side1_odds = Column(Float)
    side1_platform = Column(String(50))

    # Side 2
    side2_team = Column(String(100))
    side2_odds = Column(Float)
    side2_platform = Column(String(50))

    # Calculated values
    margin = Column(Float, index=True)  # Profit margin percentage
    implied_prob_total = Column(Float)  # Should be < 1.0 for arb

    # Status
    is_active = Column(Boolean, default=True)
    alert_sent = Column(Boolean, default=False)

    def __repr__(self):
        return f"<Arb {self.event_name} {self.margin:.2f}% @ {self.detected_at}>"


class AlertLog(Base):
    """Log of sent alerts."""
    __tablename__ = 'alert_logs'

    id = Column(Integer, primary_key=True)
    sent_at = Column(DateTime, default=datetime.utcnow)
    alert_type = Column(String(50))  # discord, email, telegram
    arb_id = Column(Integer, ForeignKey('arbitrage_opportunities.id'))
    user_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    success = Column(Boolean, default=True)
    error_message = Column(Text)

    arbitrage = relationship("ArbitrageOpportunity")
    user = relationship("User")

    def __repr__(self):
        return f"<Alert {self.alert_type} @ {self.sent_at}>"


class ScanLog(Base):
    """Log of scraper runs."""
    __tablename__ = 'scan_logs'

    id = Column(Integer, primary_key=True)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    sports_scanned = Column(String(200))
    opportunities_found = Column(Integer, default=0)
    alerts_sent = Column(Integer, default=0)
    error_message = Column(Text)
    api_credits_used = Column(Integer)

    def __repr__(self):
        return f"<Scan {self.started_at} - {self.opportunities_found} opps>"


# Database connection
engine = create_engine(config.DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine)


def init_db():
    """Create all tables."""
    Base.metadata.create_all(engine)
    print("Database initialized.")


def get_db():
    """Get a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
