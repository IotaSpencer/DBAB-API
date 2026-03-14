from sqlalchemy.orm import Session
from models.user_model import User
from datetime import datetime
import logging
import jwt
from config.config import CONFIG
import uuid

logger = logging.getLogger(__name__)

def get_jwt_secret():
    """Get JWT secret for encoding tokens"""
    return CONFIG.get('jwt', {}).get('secret', 'your-secret-key-change-this')

async def create_or_update_user(db: Session, discord_id: str, discord_tag: str, avatar: str = None, email: str = None):
    """Create or update a user from Discord OAuth"""
    try:
        user = db.query(User).filter(User.discord_id == discord_id).first()
        
        if user:
            # Update existing user
            user.discord_tag = discord_tag
            if avatar:
                user.avatar = avatar
            if email:
                user.email = email
            user.updated_at = datetime.utcnow()
        else:
            # Create new user
            user = User(
                id=str(uuid.uuid4()),
                discord_id=discord_id,
                discord_tag=discord_tag,
                avatar=avatar,
                email=email
            )
            db.add(user)
        
        db.commit()
        return user
    except Exception as e:
        logger.error(f"Error creating/updating user: {e}")
        db.rollback()
        raise

async def get_user_by_discord_id(db: Session, discord_id: str):
    """Get user by Discord ID"""
    try:
        user = db.query(User).filter(User.discord_id == discord_id).first()
        return user
    except Exception as e:
        logger.error(f"Error getting user: {e}")
        raise

async def get_user_by_id(db: Session, user_id: str):
    """Get user by internal ID"""
    try:
        user = db.query(User).filter(User.id == user_id).first()
        return user
    except Exception as e:
        logger.error(f"Error getting user: {e}")
        raise

def generate_jwt_token(user_id: str):
    """Generate JWT token for user"""
    try:
        payload = {
            'user_id': user_id,
            'iat': datetime.utcnow(),
        }
        token = jwt.encode(payload, get_jwt_secret(), algorithm='HS256')
        return token
    except Exception as e:
        logger.error(f"Error generating token: {e}")
        raise

def verify_jwt_token(token: str):
    """Verify JWT token"""
    try:
        payload = jwt.decode(token, get_jwt_secret(), algorithms=['HS256'])
        return payload.get('user_id')
    except Exception as e:
        logger.error(f"Error verifying token: {e}")
        return None
