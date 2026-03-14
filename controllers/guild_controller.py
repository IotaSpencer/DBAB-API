from sqlalchemy.orm import Session
from models.guild_model import Guild
from models.appeal_model import Appeal
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

async def create_or_update_guild(db: Session, guild_id: str, name: str, icon: str = None, owner_id: str = None):
    """Create or update a guild"""
    try:
        guild = db.query(Guild).filter(Guild.id == guild_id).first()
        
        if guild:
            guild.name = name
            if icon:
                guild.icon = icon
            if owner_id:
                guild.owner_id = owner_id
            guild.updated_at = datetime.utcnow()
        else:
            guild = Guild(
                id=guild_id,
                name=name,
                icon=icon,
                owner_id=owner_id or ""
            )
            db.add(guild)
        
        db.commit()
        return guild
    except Exception as e:
        logger.error(f"Error creating/updating guild: {e}")
        db.rollback()
        raise

async def get_guild(db: Session, guild_id: str):
    """Get guild by ID"""
    try:
        guild = db.query(Guild).filter(Guild.id == guild_id).first()
        return guild
    except Exception as e:
        logger.error(f"Error getting guild: {e}")
        raise

async def get_user_guilds(db: Session, user_id: str):
    """Get all guilds where user is owner"""
    try:
        guilds = db.query(Guild).filter(Guild.owner_id == user_id).all()
        return guilds
    except Exception as e:
        logger.error(f"Error getting user guilds: {e}")
        raise

async def get_guild_stats(db: Session, guild_id: str):
    """Get appeal statistics for a guild"""
    try:
        total = db.query(Appeal).filter(Appeal.serverID == guild_id).count()
        pending = db.query(Appeal).filter(
            Appeal.serverID == guild_id,
            Appeal.status == 'pending'
        ).count()
        approved = db.query(Appeal).filter(
            Appeal.serverID == guild_id,
            Appeal.status == 'approved'
        ).count()
        denied = db.query(Appeal).filter(
            Appeal.serverID == guild_id,
            Appeal.status == 'denied'
        ).count()
        
        return {
            "guildId": guild_id,
            "totalAppeals": total,
            "pendingAppeals": pending,
            "approvedAppeals": approved,
            "deniedAppeals": denied
        }
    except Exception as e:
        logger.error(f"Error getting guild stats: {e}")
        raise
