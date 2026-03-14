from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime
from database.db import get_db
from controllers import appeal_controller
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/appeals", tags=["appeals"])

class AppealCreate(BaseModel):
    userID: str
    serverID: str
    reason: str
    disclaimer: int

class AppealResponse(BaseModel):
    id: int
    userID: str
    serverID: str
    reason: str
    disclaimer: int
    createdAt: datetime

@router.get("/")
async def get_all_appeals(
    limit: int = Query(25, ge=1, le=100),
    page: int = Query(0, ge=0, le=1000),
    db: Session = Depends(get_db)
):
    """Get all appeals with pagination"""
    try:
        result = await appeal_controller.get_all_appeals(db, limit, page)
        return result
    except Exception as e:
        logger.error(f"Error in get_all_appeals: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={'code': 1, 'message': 'SQL_ERROR'}
        )

@router.get("/{appeal_id}")
async def get_appeal(appeal_id: int, db: Session = Depends(get_db)):
    """Get a single appeal by ID"""
    try:
        appeal = await appeal_controller.get_appeal(db, appeal_id)
        if not appeal:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={'code': 2, 'message': 'NOT_FOUND'}
            )
        return appeal
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in get_appeal: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={'code': 1, 'message': 'SQL_ERROR'}
        )

@router.delete("/{appeal_id}")
async def delete_appeal(appeal_id: int, db: Session = Depends(get_db)):
    """Delete an appeal"""
    try:
        deleted_count = await appeal_controller.delete_appeal(db, appeal_id)
        return {
            'message': 'APPEAL_DELETED',
            'deleted': deleted_count
        }
    except Exception as e:
        logger.error(f"Error in delete_appeal: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={'code': 1, 'message': 'SQL_ERROR'}
        )

@router.post("/")
async def create_appeal(appeal: AppealCreate, db: Session = Depends(get_db)):
    """Create a new appeal"""
    try:
        new_appeal = await appeal_controller.create_appeal(
            db,
            appeal.userID,
            appeal.serverID,
            appeal.reason,
            appeal.disclaimer
        )
        return new_appeal
    except Exception as e:
        logger.error(f"Error in create_appeal: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={'code': 1, 'message': 'SQL_ERROR'}
        )
