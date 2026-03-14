from sqlalchemy.orm import Session
from models.acl_model import ACL
import logging

logger = logging.getLogger(__name__)

async def get_all_acls(db: Session):
    """Get all ACL records"""
    try:
        acls = db.query(ACL).all()
        return acls
    except Exception as e:
        logger.error(f"Error getting ACLs: {e}")
        raise

async def get_acl_by_server_and_user_id(db: Session, server_id: str, user_id: str):
    """Get ACL by server and user ID"""
    try:
        acls = db.query(ACL).filter(
            (ACL.id == server_id) | (ACL.key == f"{server_id}:{user_id}")
        ).all()
        return acls
    except Exception as e:
        logger.error(f"Error getting ACL: {e}")
        raise

async def get_acl_by_user_id(db: Session, user_id: str):
    """Get ACL records by user ID"""
    try:
        acls = db.query(ACL).filter(ACL.key.contains(user_id)).all()
        return acls
    except Exception as e:
        logger.error(f"Error getting user ACLs: {e}")
        raise

async def update_perms(db: Session, acl_id: int, perms: dict):
    """Update permissions for an ACL record"""
    try:
        acl = db.query(ACL).filter(ACL.id == acl_id).first()
        if acl:
            acl.permissions = perms
            db.commit()
            db.refresh(acl)
            return acl
        return None
    except Exception as e:
        logger.error(f"Error updating perms: {e}")
        db.rollback()
        raise
