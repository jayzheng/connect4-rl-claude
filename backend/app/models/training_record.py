"""Database models for training history."""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, DateTime, Boolean, Text
from app.database import Base


class TrainingRecord(Base):
    __tablename__ = "training_records"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    iteration = Column(Integer, nullable=False)
    self_play_games = Column(Integer, nullable=False)
    memory_size = Column(Integer, nullable=False)
    training_loss_value = Column(Float, nullable=True)
    training_loss_policy = Column(Float, nullable=True)
    training_loss_total = Column(Float, nullable=True)
    best_model_version = Column(Integer, nullable=False)
    current_wins = Column(Integer, nullable=True)
    best_wins = Column(Integer, nullable=True)
    draws = Column(Integer, nullable=True)
    model_promoted = Column(Boolean, default=False)
    weight_snapshot_path = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
