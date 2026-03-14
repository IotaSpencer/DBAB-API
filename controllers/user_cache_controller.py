from sqlalchemy.orm import Session
from models.user_cache_model import UserCache
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

async def get_all_users(db: Session):
    """Get all cached users"""
    try:
        users = db.query(UserCache).all()
        return users
    except Exception as e:
        logger.error(f"Error getting users: {e}")
        raise

async def get_user(db: Session, user_id: str):
    """Get a specific user from cache"""
    try:
        user = db.query(UserCache).filter(UserCache.id == user_id).all()
        return user
    except Exception as e:
        logger.error(f"Error getting user: {e}")
        raise

async def add_user_to_cache(
    db: Session,
    user_id: str,
    username: str,
    is_bot: bool = False,
    is_system: bool = False,
    avatar_url: str = None,
    banner_url: str = None,
    avatar_decoration_url: str = None,
    created_at: datetime = None
):
    """Add a user to cache"""
    try:
        user = UserCache(
            id=user_id,
            username=username,
            bot=is_bot,
            system=is_system,
            avatarURL=avatar_url,
            bannerURL=banner_url,
            avatarDecorationURL=avatar_decoration_url,
            createdAt=created_at or datetime.utcnow()
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    except Exception as e:
        logger.error(f"Error adding user to cache: {e}")
        db.rollback()
        raise
