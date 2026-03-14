from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database.db import get_db
from controllers import auth_controller, guild_controller
from config.config import CONFIG
import aiohttp
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["auth"])


class DiscordCallbackRequest(BaseModel):
    code: str


class UserResponse(BaseModel):
    id: str
    discord_id: str
    discord_tag: str
    avatar: str = None
    email: str = None

    class Config:
        from_attributes = True


class AuthTokenResponse(BaseModel):
    token: str
    user: UserResponse


def get_discord_config():
    """Get Discord OAuth config"""
    discord_config = CONFIG.get("discord", {})
    return {
        "client_id": discord_config.get("client_id"),
        "client_secret": discord_config.get("client_secret"),
        "redirect_uri": discord_config.get("redirect_uri", "http://localhost:5173/auth/discord/callback"),
    }


@router.get("/discord-auth-url")
async def get_discord_auth_url():
    """Get Discord OAuth authorization URL"""
    try:
        discord_config = get_discord_config()
        
        if not discord_config["client_id"]:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={"code": 1, "message": "DISCORD_CONFIG_MISSING"},
            )
        
        auth_url = (
            "https://discord.com/api/oauth2/authorize?"
            f"client_id={discord_config['client_id']}&"
            "response_type=code&"
            f"redirect_uri={discord_config['redirect_uri']}&"
            "scope=identify+email+guilds"
        )
        
        return {"url": auth_url}
    except Exception as e:
        logger.error(f"Error getting Discord auth URL: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"code": 2, "message": "INTERNAL_ERROR"},
        )


@router.post("/discord-callback", response_model=AuthTokenResponse)
async def handle_discord_callback(request: DiscordCallbackRequest, db: Session = Depends(get_db)):
    """Handle Discord OAuth callback"""
    try:
        discord_config = get_discord_config()
        
        if not discord_config["client_id"] or not discord_config["client_secret"]:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={"code": 1, "message": "DISCORD_CONFIG_MISSING"},
            )
        
        # Exchange code for token with Discord
        async with aiohttp.ClientSession() as session:
            token_data = {
                "client_id": discord_config["client_id"],
                "client_secret": discord_config["client_secret"],
                "grant_type": "authorization_code",
                "code": request.code,
                "redirect_uri": discord_config["redirect_uri"],
            }
            
            async with session.post(
                "https://discord.com/api/v10/oauth2/token", data=token_data
            ) as resp:
                if resp.status != 200:
                    logger.error(f"Discord token exchange failed: {await resp.text()}")
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail={"code": 2, "message": "INVALID_CODE"},
                    )
                
                token_response = await resp.json()
                access_token = token_response["access_token"]
            
            # Get user info from Discord
            headers = {"Authorization": f"Bearer {access_token}"}
            async with session.get(
                "https://discord.com/api/v10/users/@me", headers=headers
            ) as resp:
                if resp.status != 200:
                    logger.error(f"Discord user info fetch failed: {await resp.text()}")
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail={"code": 3, "message": "FAILED_GET_USER_INFO"},
                    )
                
                user_data = await resp.json()
            
            # Get user's guilds from Discord
            async with session.get(
                "https://discord.com/api/v10/users/@me/guilds", headers=headers
            ) as resp:
                if resp.status != 200:
                    logger.error(f"Discord guilds fetch failed: {await resp.text()}")
                    guilds = []
                else:
                    guilds = await resp.json()
        
        # Create or update user in database
        discord_id = str(user_data["id"])
        discord_tag = f"{user_data['username']}#{user_data['discriminator']}" if user_data.get('discriminator') else user_data['username']
        avatar = user_data.get("avatar")
        email = user_data.get("email")
        
        user = await auth_controller.create_or_update_user(
            db,
            discord_id=discord_id,
            discord_tag=discord_tag,
            avatar=avatar,
            email=email,
        )
        
        # Store user's guilds
        for guild in guilds:
            # Check if user is owner of the guild
            if guild.get("owner"):
                await guild_controller.create_or_update_guild(
                    db,
                    guild_id=str(guild["id"]),
                    name=guild["name"],
                    icon=guild.get("icon"),
                    owner_id=user.id,
                )
        
        # Generate JWT token
        token = auth_controller.generate_jwt_token(user.id)
        
        return AuthTokenResponse(
            token=token,
            user=UserResponse(
                id=user.id,
                discord_id=user.discord_id,
                discord_tag=user.discord_tag,
                avatar=user.avatar,
                email=user.email,
            ),
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in Discord callback: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"code": 4, "message": "INTERNAL_ERROR"},
        )


@router.get("/me", response_model=UserResponse)
async def get_current_user(request: Request, db: Session = Depends(get_db)):
    """Get current authenticated user"""
    try:
        user_id = request.state.user_id
        
        user = await auth_controller.get_user_by_id(db, user_id)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"code": 1, "message": "USER_NOT_FOUND"},
            )
        
        return UserResponse(
            id=user.id,
            discord_id=user.discord_id,
            discord_tag=user.discord_tag,
            avatar=user.avatar,
            email=user.email,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting current user: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"code": 2, "message": "INTERNAL_ERROR"},
        )
