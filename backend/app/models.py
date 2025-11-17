from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    rating = Column(Integer, default=1200)  # Starting ELO rating
    games_played = Column(Integer, default=0)
    wins = Column(Integer, default=0)
    losses = Column(Integer, default=0)
    draws = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    games_as_white = relationship("Game", back_populates="white_player", foreign_keys="Game.white_player_id")
    games_as_black = relationship("Game", back_populates="black_player", foreign_keys="Game.black_player_id")

class Game(Base):
    __tablename__ = "games"
    
    id = Column(Integer, primary_key=True, index=True)
    white_player_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    black_player_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # Null for vs computer
    winner_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # Null for draw
    game_type = Column(String, nullable=False)  # 'friend' or 'computer'
    result = Column(String, nullable=False)  # 'white_win', 'black_win', 'draw'
    moves = Column(Text, nullable=True)  # PGN format
    white_rating_before = Column(Integer, nullable=False)
    black_rating_before = Column(Integer, nullable=True)
    white_rating_after = Column(Integer, nullable=False)
    black_rating_after = Column(Integer, nullable=True)
    played_at = Column(DateTime, default=datetime.utcnow)
    
    white_player = relationship("User", back_populates="games_as_white", foreign_keys=[white_player_id])
    black_player = relationship("User", back_populates="games_as_black", foreign_keys=[black_player_id])