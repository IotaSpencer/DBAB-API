from sqlalchemy import Column, String, DateTime, Integer
from sqlalchemy.sql import func
from database.db import Base
from datetime import datetime


class User(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, unique=True, nullable=False)
    discord_id = Column(String, unique=True, nullable=False)
    discord_tag = Column(String, nullable=False)
    avatar = Column(String, nullable=True)
    email = Column(String, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
