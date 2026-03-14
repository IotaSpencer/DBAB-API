from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database.db import get_db
from controllers import ban_count_controller
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/bc", tags=["ban-count"])

@router.get("/")
async def get_all_counts(db: Session = Depends(get_db)):
    """Get all ban counts"""
    try:
        counts = await ban_count_controller.get_all_counts(db)
        return counts
    except Exception as e:
        logger.error(f"Error in get_all_counts: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={'code': 1, 'message': 'SQL_ERROR'}
        )

@router.get("/{server_id}/{user_id}/")
async def get_count_for_user(
    server_id: str,
    user_id: str,
    db: Session = Depends(get_db)
):
    """Get ban count for a user in a server"""
    try:
        count = await ban_count_controller.get_count_for_user(db, server_id, user_id)
        if not count:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={'code': 2, 'message': 'NOT_FOUND'}
            )
        return count
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in get_count_for_user: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={'code': 1, 'message': 'SQL_ERROR'}
        )
