from fastapi import Request, HTTPException, status
from controllers.auth_controller import verify_jwt_token
from typing import Callable, Optional
import logging

logger = logging.getLogger(__name__)


def get_token_from_request(request: Request) -> Optional[str]:
    """Extract JWT token from Authorization header"""
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        return None
    
    try:
        scheme, token = auth_header.split()
        if scheme.lower() != "bearer":
            return None
        return token
    except ValueError:
        return None


async def verify_discord_auth(request: Request, call_next: Callable):
    """
    Middleware to verify Discord OAuth JWT token
    Skips auth for public routes
    """
    public_routes = [
        "/docs",
        "/openapi.json",
        "/health",
        "/",
        "/auth/discord-auth-url",
        "/auth/discord-callback",
    ]
    
    # Check if route is public
    for public_route in public_routes:
        if request.url.path.startswith(public_route):
            return await call_next(request)
    
    # For dashboard and guild routes, verify token
    if request.url.path.startswith("/guilds") or request.url.path.startswith("/appeals"):
        token = get_token_from_request(request)
        
        if not token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"code": 1, "message": "MISSING_TOKEN"},
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        user_id = verify_jwt_token(token)
        
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"code": 2, "message": "INVALID_TOKEN"},
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Add user_id to request state
        request.state.user_id = user_id
    
    response = await call_next(request)
    return response
