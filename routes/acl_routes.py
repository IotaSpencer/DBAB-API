from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database.db import get_db
from controllers import acl_controller
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/acl", tags=["acl"])

class ACLResponse(BaseModel):
    id: int
    key: str
    permissions: dict

class PermsUpdate(BaseModel):
    perms: dict

@router.get("/")
async def get_all_acls(db: Session = Depends(get_db)):
    """Get all ACL records"""
    try:
        acls = await acl_controller.get_all_acls(db)
        return acls
    except Exception as e:
        logger.error(f"Error in get_all_acls: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={'code': 1, 'message': 'SQL_ERROR'}
        )

@router.get("/{user_id}/{server_id}")
async def get_acl_by_server_and_user_id(
    user_id: str,
    server_id: str,
    db: Session = Depends(get_db)
):
    """Get ACL by server and user ID"""
    try:
        acls = await acl_controller.get_acl_by_server_and_user_id(db, server_id, user_id)
        return acls
    except Exception as e:
        logger.error(f"Error in get_acl_by_server_and_user_id: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={'code': 1, 'message': 'SQL_ERROR'}
        )

@router.put("/{acl_id}")
async def update_perms(acl_id: int, perms: PermsUpdate, db: Session = Depends(get_db)):
    """Update permissions for an ACL record"""
    try:
        updated = await acl_controller.update_perms(db, acl_id, perms.perms)
        if not updated:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={'code': 2, 'message': 'NOT_FOUND'}
            )
        return {
            'message': 'PERMS_UPDATED',
            'perms': perms.perms
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in update_perms: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={'code': 1, 'message': 'SQL_ERROR'}
        )
