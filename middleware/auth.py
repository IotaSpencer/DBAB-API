from fastapi import Request, HTTPException, status
from sqlalchemy.orm import Session
from models.acl_model import ACL
from database.db import get_db
from typing import Callable
import logging

logger = logging.getLogger(__name__)

async def auth_header_check(request: Request, call_next: Callable):
    """
    Middleware to verify API token in Authorization header
    """
    token = request.headers.get('Authorization')
    
    if not token:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={'code': 1, 'message': 'INVALID_TOKEN'}
        )
    
    # Get database session
    db = next(get_db())
    try:
        # Find token in ACL table
        acl_record = db.query(ACL).filter(ACL.api_key == token).first()
        
        if not acl_record:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={'code': 2, 'message': 'INVALID_TOKEN'}
            )
        
        # Token is valid, continue to next middleware/route
        response = await call_next(request)
        return response
        
    except Exception as e:
        logger.error(f"Auth middleware error: {e}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={'code': 2, 'message': 'INVALID_TOKEN'}
        )
    finally:
        db.close()
