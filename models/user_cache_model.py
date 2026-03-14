from sqlalchemy import Column, String, DateTime, Boolean, Text, JSON
from database.db import Base
from datetime import datetime

class UserCache(Base):
    __tablename__ = "user_cache"
    
    id = Column(String, primary_key=True, unique=True, nullable=False)
    createdAt = Column(DateTime, nullable=False, default=datetime.utcnow)
    bannerURL = Column(Text, nullable=True)
    avatarDecorationURL = Column(Text, nullable=True)
    avatarURL = Column(Text, nullable=True)
    username = Column(Text, nullable=True)
    bot = Column(Boolean, nullable=True)
    system = Column(Boolean, nullable=True)
    nicknames = Column(JSON, nullable=True)
    updatedAt = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
