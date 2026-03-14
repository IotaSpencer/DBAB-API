from sqlalchemy.orm import Session
from models.bans_model import Bans
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

async def get_all_bans_by_server(db: Session, server_id: str):
    """Get all bans for a server"""
    try:
        bans = db.query(Bans).filter(Bans.serverID == server_id).all()
        return bans
    except Exception as e:
        logger.error(f"Error getting bans: {e}")
        raise

async def get_bans_for_user_by_server(db: Session, server_id: str, user_id: str):
    """Get all bans for a user in a specific server"""
    try:
        bans = db.query(Bans).filter(
            Bans.serverID == server_id,
            Bans.userID == user_id
        ).all()
        return bans
    except Exception as e:
        logger.error(f"Error getting user bans: {e}")
        raise

async def get_ban_by_id_with_server_id(db: Session, server_id: str, user_id: str):
    """Get ban by user and server ID"""
    try:
        bans = db.query(Bans).filter(
            Bans.serverID == server_id,
            Bans.userID == user_id
        ).all()
        return bans
    except Exception as e:
        logger.error(f"Error getting ban: {e}")
        raise

async def add_ban_to_server(db: Session, server_id: str, user_id: str, reason: str, expires_date: datetime = None):
    """Add a ban to a server"""
    try:
        ban = Bans(
            userID=user_id,
            serverID=server_id,
            reason=reason,
            expiresAt=expires_date,
            createdAt=datetime.utcnow()
        )
        db.add(ban)
        db.commit()
        db.refresh(ban)
        return ban
    except Exception as e:
        logger.error(f"Error adding ban: {e}")
        db.rollback()
        raise
