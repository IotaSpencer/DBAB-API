from sqlalchemy.orm import Session
from models.ban_count_model import BanCount
import logging

logger = logging.getLogger(__name__)

async def get_all_counts(db: Session):
    """Get all ban counts"""
    try:
        counts = db.query(BanCount).all()
        return counts
    except Exception as e:
        logger.error(f"Error getting ban counts: {e}")
        raise

async def get_count_for_user(db: Session, server_id: str, user_id: str):
    """Get ban count for a specific user in a server"""
    try:
        count = db.query(BanCount).filter(
            BanCount.serverID == server_id,
            BanCount.userID == user_id
        ).first()
        return count
    except Exception as e:
        logger.error(f"Error getting user ban count: {e}")
        raise
