"""
ORM-моделі бази даних платформи турнірів ботів.
"""

from datetime import datetime
from typing import Dict, List, Optional
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class Tournament(Base):
    """Описує турнір у системі."""
    __tablename__ = 'tournaments'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    game_type = Column(String(100), nullable=False)
    status = Column(String(50), default='created')
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    finished_at = Column(DateTime, nullable=True)
    config = Column(JSON, nullable=True)
    results = Column(JSON, nullable=True)
    
    # Звʼязки
    bots = relationship("Bot", back_populates="tournament")
    games = relationship("Game", back_populates="tournament")


class Bot(Base):
    """Заявка бота на турнір."""
    __tablename__ = 'bots'
    
    id = Column(Integer, primary_key=True)
    tournament_id = Column(Integer, ForeignKey('tournaments.id'), nullable=False)
    name = Column(String(255), nullable=False)
    language = Column(String(50), nullable=False)
    code = Column(Text, nullable=False)
    author = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_valid = Column(Boolean, default=False)
    validation_errors = Column(Text, nullable=True)
    
    # Звʼязки
    tournament = relationship("Tournament", back_populates="bots")
    game_participations = relationship("GameParticipation", back_populates="bot")


class Game(Base):
    """Окрема партія в межах турніру."""
    __tablename__ = 'games'
    
    id = Column(Integer, primary_key=True)
    tournament_id = Column(Integer, ForeignKey('tournaments.id'), nullable=False)
    game_number = Column(Integer, nullable=False)
    status = Column(String(50), default='pending')
    started_at = Column(DateTime, nullable=True)
    finished_at = Column(DateTime, nullable=True)
    winner = Column(String(255), nullable=True)
    scores = Column(JSON, nullable=True)
    replay_data = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)
    
    # Звʼязки
    tournament = relationship("Tournament", back_populates="games")
    participations = relationship("GameParticipation", back_populates="game")


class GameParticipation(Base):
    """Участь конкретного бота в певній грі."""
    __tablename__ = 'game_participations'
    
    id = Column(Integer, primary_key=True)
    game_id = Column(Integer, ForeignKey('games.id'), nullable=False)
    bot_id = Column(Integer, ForeignKey('bots.id'), nullable=False)
    player_id = Column(String(100), nullable=False)
    score = Column(Float, default=0.0)
    actions_taken = Column(Integer, default=0)
    errors_count = Column(Integer, default=0)
    
    # Звʼязки
    game = relationship("Game", back_populates="participations")
    bot = relationship("Bot", back_populates="game_participations")


class Replay(Base):
    """Збережений реплей гри для візуалізації."""
    __tablename__ = 'replays'
    
    id = Column(Integer, primary_key=True)
    game_id = Column(Integer, ForeignKey('games.id'), nullable=False)
    turn_number = Column(Integer, nullable=False)
    game_state = Column(JSON, nullable=False)
    actions = Column(JSON, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    game = relationship("Game")
