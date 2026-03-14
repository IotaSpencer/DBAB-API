from sqlalchemy import Column, Integer, String, DateTime, Text
from database.db import Base
from datetime import datetime

class Bans(Base):
    __tablename__ = "Bans"
    
    id = Column(Integer, primary_key=True, unique=True, nullable=False)
    userID = Column(String, unique=True, nullable=False)
    serverID = Column(String, nullable=False)
    reason = Column(Text, nullable=True)
    createdAt = Column(DateTime, nullable=False, default=datetime.utcnow)
    expiresAt = Column(DateTime, nullable=True)
    updatedAt = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
