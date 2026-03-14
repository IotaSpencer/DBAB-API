from sqlalchemy import Column, Integer, String, Text, DateTime, Date
from sqlalchemy.sql import func
from database.db import Base
from datetime import datetime

class Appeal(Base):
    __tablename__ = "appeals"
    
    id = Column(Integer, primary_key=True, unique=True, nullable=False)
    userID = Column(String, unique=True, nullable=False)
    reason = Column(Text, nullable=False)
    disclaimer = Column(Integer, nullable=False)
    createdAt = Column(DateTime, nullable=False, default=datetime.utcnow)
    serverID = Column(String, nullable=False)
    updatedAt = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    status = Column(String, nullable=False, default="pending")
    response = Column(Text, nullable=True)
    userDiscordTag = Column(String, nullable=True)
