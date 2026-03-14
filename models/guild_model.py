from sqlalchemy import Column, String, DateTime
from sqlalchemy.sql import func
from database.db import Base
from datetime import datetime


class Guild(Base):
    __tablename__ = "guilds"
    
    id = Column(String, primary_key=True, unique=True, nullable=False)
    name = Column(String, nullable=False)
    icon = Column(String, nullable=True)
    owner_id = Column(String, nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
