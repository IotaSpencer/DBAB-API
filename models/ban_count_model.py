from sqlalchemy import Column, Integer, String, DateTime
from database.db import Base
from datetime import datetime

class BanCount(Base):
    __tablename__ = "bancounts"
    
    id = Column(Integer, primary_key=True, unique=True, nullable=False)
    userID = Column(String, nullable=False)
    serverID = Column(String, unique=True, nullable=False)
    count = Column(Integer, nullable=False, default=0)
    createdAt = Column(DateTime, nullable=False, default=datetime.utcnow)
    updatedAt = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
