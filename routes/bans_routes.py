from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime
from database.db import get_db
from controllers import bans_controller
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/bans", tags=["bans"])

class BanCreate(BaseModel):
    reason: str
    expires: datetime = None # pyright: ignore[reportAssignmentType]

class BanResponse(BaseModel):
    id: int
    userID: str
    serverID: str
    reason: str
    expiresAt: datetime = None # pyright: ignore[reportAssignmentType]
    createdAt: datetime

@router.get("/{server_id}")
async def get_all_bans_by_server(server_id: str, db: Session = Depends(get_db)):
    """Get all bans for a server"""
    try:
        bans = await bans_controller.get_all_bans_by_server(db, server_id)
        return bans
    except Exception as e:
        logger.error(f"Error in get_all_bans_by_server: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={'code': 1, 'message': 'SQL_ERROR'}
        )

@router.get("/{server_id}/{user_id}")
async def get_bans_for_user_by_server(
    server_id: str,
    user_id: str,
    db: Session = Depends(get_db)
):
    """Get all bans for a user in a specific server"""
    try:
        bans = await bans_controller.get_bans_for_user_by_server(db, server_id, user_id)
        return bans
    except Exception as e:
        logger.error(f"Error in get_bans_for_user_by_server: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={'code': 1, 'message': 'SQL_ERROR'}
        )

@router.post("/{server_id}")
async def add_ban_to_server(
    server_id: str,
    user_id: str,
    ban: BanCreate,
    db: Session = Depends(get_db)
):
    """Add a ban to a server"""
    try:
        new_ban = await bans_controller.add_ban_to_server(
            db,
            server_id,
            user_id,
            ban.reason,
            ban.expires
        )
        return new_ban
    except Exception as e:
        logger.error(f"Error in add_ban_to_server: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={'code': 1, 'message': 'SQL_ERROR'}
        )
