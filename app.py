from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from middleware.logging import logging_middleware
from middleware.auth import auth_header_check
from middleware.discord_auth import verify_discord_auth
from routes import appeals_routes, bans_routes, cache_routes, acl_routes, ban_count_routes, auth_routes, guild_routes, dashboard_appeals_routes
from database.db import Base, engine

# Initialize FastAPI app
app = FastAPI(
    title="DBAB API",
    description="Discord Ban A Bot API",
    version="0.0.1"
)

# Create database tables
Base.metadata.create_all(bind=engine)

# Add middleware
app.middleware("http")(logging_middleware)
app.middleware("http")(verify_discord_auth)

# Add CORS middleware (allows credentials for OAuth)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
# Auth and Dashboard routes (use Discord OAuth)
app.include_router(auth_routes.router)
app.include_router(guild_routes.router)
app.include_router(dashboard_appeals_routes.router)

# Legacy routes (use ACL-based auth)
app.middleware("http")(auth_header_check)
app.include_router(appeals_routes.router)
app.include_router(bans_routes.router)
app.include_router(cache_routes.router)
app.include_router(acl_routes.router)
app.include_router(ban_count_routes.router)

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "DBAB API is running"}

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}
