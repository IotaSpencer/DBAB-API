from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database.db import get_db
from controllers import guild_controller
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/guilds", tags=["guilds"])


class GuildResponse(BaseModel):
    id: str
    name: str
    icon: str = None
    owner_id: str

    class Config:
        from_attributes = True


class GuildStatsResponse(BaseModel):
    guildId: str
    totalAppeals: int
    pendingAppeals: int
    approvedAppeals: int
    deniedAppeals: int


@router.get("/", response_model=list[GuildResponse])
async def get_user_guilds(request: Request, db: Session = Depends(get_db)):
    """Get all guilds owned by the current user"""
    try:
        user_id = request.state.user_id
        
        guilds = await guild_controller.get_user_guilds(db, user_id)
        
        return [
            GuildResponse(
                id=guild.id,
                name=guild.name,
                icon=guild.icon,
                owner_id=guild.owner_id,
            )
            for guild in guilds
        ]
    except Exception as e:
        logger.error(f"Error getting user guilds: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"code": 1, "message": "INTERNAL_ERROR"},
        )


@router.get("/{guild_id}", response_model=GuildResponse)
async def get_guild(guild_id: str, request: Request, db: Session = Depends(get_db)):
    """Get a specific guild"""
    try:
        user_id = request.state.user_id
        
        guild = await guild_controller.get_guild(db, guild_id)
        
        if not guild:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"code": 1, "message": "GUILD_NOT_FOUND"},
            )
        
        # Verify user owns the guild
        if guild.owner_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={"code": 2, "message": "NOT_GUILD_OWNER"},
            )
        
        return GuildResponse(
            id=guild.id,
            name=guild.name,
            icon=guild.icon,
            owner_id=guild.owner_id,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting guild: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"code": 3, "message": "INTERNAL_ERROR"},
        )


@router.get("/{guild_id}/stats", response_model=GuildStatsResponse)
async def get_guild_stats(guild_id: str, request: Request, db: Session = Depends(get_db)):
    """Get appeal statistics for a guild"""
    try:
        user_id = request.state.user_id
        
        guild = await guild_controller.get_guild(db, guild_id)
        
        if not guild:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"code": 1, "message": "GUILD_NOT_FOUND"},
            )
        
        # Verify user owns the guild
        if guild.owner_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={"code": 2, "message": "NOT_GUILD_OWNER"},
            )
        
        stats = await guild_controller.get_guild_stats(db, guild_id)
        
        return stats
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting guild stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"code": 3, "message": "INTERNAL_ERROR"},
        )
