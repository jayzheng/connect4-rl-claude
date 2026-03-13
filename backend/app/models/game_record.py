"""Database models for game storage."""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database import Base


class GameRecord(Base):
    __tablename__ = "games"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    mode = Column(String, nullable=False)  # "human_vs_human" or "human_vs_ai"
    status = Column(String, default="in_progress")  # "in_progress", "completed", "draw"
    winner = Column(Integer, nullable=True)  # 1 or 2, None for draw/in-progress
    ai_model_version = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    moves = relationship("MoveRecord", back_populates="game", order_by="MoveRecord.move_number")


class MoveRecord(Base):
    __tablename__ = "moves"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    game_id = Column(String, ForeignKey("games.id"), nullable=False)
    move_number = Column(Integer, nullable=False)
    player = Column(Integer, nullable=False)  # 1 or 2
    column = Column(Integer, nullable=False)  # 0-6
    board_state = Column(Text, nullable=False)  # JSON serialized board
    created_at = Column(DateTime, default=datetime.utcnow)

    game = relationship("GameRecord", back_populates="moves")
