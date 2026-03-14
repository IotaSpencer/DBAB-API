from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, HttpUrl
from datetime import datetime
from database.db import get_db
from controllers import user_cache_controller
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/cache", tags=["cache"])

class UserCacheCreate(BaseModel):
    user_id: str
    creation_date: datetime
    banner_url: HttpUrl = None
    avatarDecorationURL: HttpUrl = None
    avatarURL: HttpUrl = None
    username: str = None
    bot: bool = False
    system: bool = False
    nicknames: dict = None

class UserCacheResponse(BaseModel):
    id: str
    username: str
    bot: bool
    system: bool
    createdAt: datetime

@router.get("/")
async def get_all_users(db: Session = Depends(get_db)):
    """Get all cached users"""
    try:
        users = await user_cache_controller.get_all_users(db)
        return users
    except Exception as e:
        logger.error(f"Error in get_all_users: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={'code': 1, 'message': 'SQL_ERROR'}
        )

@router.get("/{user_id}")
async def get_user(user_id: str, db: Session = Depends(get_db)):
    """Get a user from cache"""
    try:
        user = await user_cache_controller.get_user(db, user_id)
        return user
    except Exception as e:
        logger.error(f"Error in get_user: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={'code': 1, 'message': 'SQL_ERROR'}
        )

@router.post("/")
async def add_user_to_cache(user: UserCacheCreate, db: Session = Depends(get_db)):
    """Add a user to cache"""
    try:
        new_user = await user_cache_controller.add_user_to_cache(
            db,
            user.user_id,
            user.username,
            user.bot,
            user.system,
            str(user.avatarURL) if user.avatarURL else None,
            str(user.banner_url) if user.banner_url else None,
            str(user.avatarDecorationURL) if user.avatarDecorationURL else None,
            user.creation_date
        )
        return new_user
    except Exception as e:
        logger.error(f"Error in add_user_to_cache: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={'code': 1, 'message': 'SQL_ERROR'}
        )
