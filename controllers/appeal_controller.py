from sqlalchemy.orm import Session
from models.appeal_model import Appeal
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

async def get_all_appeals(db: Session, limit: int = 25, page: int = 0):
    """Get all appeals with pagination"""
    try:
        offset = page * limit
        appeals = db.query(Appeal).limit(limit).offset(offset).all()
        total = db.query(Appeal).count()
        return {
            "count": total,
            "rows": appeals
        }
    except Exception as e:
        logger.error(f"Error getting appeals: {e}")
        raise

async def get_appeal(db: Session, appeal_id: int):
    """Get a single appeal by ID"""
    try:
        appeal = db.query(Appeal).filter(Appeal.id == appeal_id).first()
        if not appeal:
            return None
        return appeal
    except Exception as e:
        logger.error(f"Error getting appeal: {e}")
        raise

async def delete_appeal(db: Session, appeal_id: int):
    """Delete an appeal"""
    try:
        appeal = db.query(Appeal).filter(Appeal.id == appeal_id).first()
        if appeal:
            db.delete(appeal)
            db.commit()
            return 1
        return 0
    except Exception as e:
        logger.error(f"Error deleting appeal: {e}")
        db.rollback()
        raise

async def create_appeal(db: Session, user_id: str, server_id: str, reason: str, disclaimer: int):
    """Create a new appeal"""
    try:
        appeal = Appeal(
            userID=user_id,
            serverID=server_id,
            reason=reason,
            disclaimer=disclaimer,
            createdAt=datetime.utcnow()
        )
        db.add(appeal)
        db.commit()
        db.refresh(appeal)
        return appeal
    except Exception as e:
        logger.error(f"Error creating appeal: {e}")
        db.rollback()
        raise
