from fastapi import APIRouter, Depends, HTTPException, status, Request, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime
from database.db import get_db
from controllers import appeal_controller, guild_controller
from models.appeal_model import Appeal
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/appeals", tags=["appeals-dashboard"])


class AppealDetailResponse(BaseModel):
    id: int
    userId: str
    guildId: str
    reason: str
    status: str
    createdAt: datetime
    updatedAt: datetime
    userDiscordTag: str = None

    class Config:
        from_attributes = True


class AppealUpdateRequest(BaseModel):
    status: str  # "approved" or "denied"
    reason: str = None  # Response message


@router.get("/", response_model=list[AppealDetailResponse])
async def get_all_appeals(
    request: Request,
    db: Session = Depends(get_db),
    limit: int = Query(100, ge=1, le=500),
    page: int = Query(0, ge=0),
):
    """Get all appeals for user's guilds"""
    try:
        user_id = request.state.user_id
        
        # Get all guilds owned by user
        guilds = await guild_controller.get_user_guilds(db, user_id)
        guild_ids = [g.id for g in guilds]
        
        if not guild_ids:
            return []
        
        # Get appeals for those guilds
        offset = page * limit
        appeals = (
            db.query(Appeal)
            .filter(Appeal.serverID.in_(guild_ids))
            .limit(limit)
            .offset(offset)
            .all()
        )
        
        return [
            AppealDetailResponse(
                id=appeal.id,
                userId=appeal.userID,
                guildId=appeal.serverID,
                reason=appeal.reason,
                status=getattr(appeal, "status", "pending"),
                createdAt=appeal.createdAt,
                updatedAt=appeal.updatedAt,
                userDiscordTag=getattr(appeal, "userDiscordTag", None),
            )
            for appeal in appeals
        ]
    except Exception as e:
        logger.error(f"Error getting all appeals: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"code": 1, "message": "INTERNAL_ERROR"},
        )


@router.get("/{guild_id}", response_model=list[AppealDetailResponse])
async def get_guild_appeals(
    guild_id: str,
    request: Request,
    db: Session = Depends(get_db),
):
    """Get all appeals for a specific guild"""
    try:
        user_id = request.state.user_id
        
        # Verify user owns the guild
        guild = await guild_controller.get_guild(db, guild_id)
        
        if not guild:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"code": 1, "message": "GUILD_NOT_FOUND"},
            )
        
        if guild.owner_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={"code": 2, "message": "NOT_GUILD_OWNER"},
            )
        
        # Get appeals for this guild
        appeals = db.query(Appeal).filter(Appeal.serverID == guild_id).all()
        
        return [
            AppealDetailResponse(
                id=appeal.id,
                userId=appeal.userID,
                guildId=appeal.serverID,
                reason=appeal.reason,
                status=getattr(appeal, "status", "pending"),
                createdAt=appeal.createdAt,
                updatedAt=appeal.updatedAt,
                userDiscordTag=getattr(appeal, "userDiscordTag", None),
            )
            for appeal in appeals
        ]
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting guild appeals: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"code": 3, "message": "INTERNAL_ERROR"},
        )


@router.get("/detail/{appeal_id}", response_model=AppealDetailResponse)
async def get_appeal_detail(
    appeal_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    """Get details of a specific appeal"""
    try:
        user_id = request.state.user_id
        
        appeal = db.query(Appeal).filter(Appeal.id == appeal_id).first()
        
        if not appeal:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"code": 1, "message": "APPEAL_NOT_FOUND"},
            )
        
        # Verify user owns the guild this appeal is for
        guild = await guild_controller.get_guild(db, appeal.serverID)
        
        if not guild or guild.owner_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={"code": 2, "message": "NOT_AUTHORIZED"},
            )
        
        return AppealDetailResponse(
            id=appeal.id,
            userId=appeal.userID,
            guildId=appeal.serverID,
            reason=appeal.reason,
            status=getattr(appeal, "status", "pending"),
            createdAt=appeal.createdAt,
            updatedAt=appeal.updatedAt,
            userDiscordTag=getattr(appeal, "userDiscordTag", None),
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting appeal detail: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"code": 3, "message": "INTERNAL_ERROR"},
        )


@router.put("/{appeal_id}", response_model=AppealDetailResponse)
async def update_appeal_status(
    appeal_id: int,
    update_request: AppealUpdateRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    """Update an appeal's status"""
    try:
        user_id = request.state.user_id
        
        appeal = db.query(Appeal).filter(Appeal.id == appeal_id).first()
        
        if not appeal:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"code": 1, "message": "APPEAL_NOT_FOUND"},
            )
        
        # Verify user owns the guild this appeal is for
        guild = await guild_controller.get_guild(db, appeal.serverID)
        
        if not guild or guild.owner_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={"code": 2, "message": "NOT_AUTHORIZED"},
            )
        
        # Update appeal status
        appeal.status = update_request.status
        if update_request.reason:
            appeal.response = update_request.reason
        appeal.updatedAt = datetime.utcnow()
        
        db.commit()
        
        return AppealDetailResponse(
            id=appeal.id,
            userId=appeal.userID,
            guildId=appeal.serverID,
            reason=appeal.reason,
            status=appeal.status,
            createdAt=appeal.createdAt,
            updatedAt=appeal.updatedAt,
            userDiscordTag=getattr(appeal, "userDiscordTag", None),
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating appeal: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"code": 3, "message": "INTERNAL_ERROR"},
        )
