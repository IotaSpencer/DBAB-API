# DBAB API - Discord Dashboard Integration

This guide documents the new endpoints and modules added to support the DBAB Dashboard.

## What's New

### New Models
- **User** (`models/user_model.py`) - Stores Discord user information
- **Guild** (`models/guild_model.py`) - Stores server information linked to users

### New Controllers
- **auth_controller** (`controllers/auth_controller.py`) - JWT token generation, user management
- **guild_controller** (`controllers/guild_controller.py`) - Guild and statistics management

### New Routes
- **auth_routes** (`routes/auth_routes.py`) - Discord OAuth and authentication
- **guild_routes** (`routes/guild_routes.py`) - Guild/server management
- **dashboard_appeals_routes** (`routes/dashboard_appeals_routes.py`) - Dashboard-specific appeal endpoints

### New Middleware
- **discord_auth** (`middleware/discord_auth.py`) - JWT token verification for dashboard routes

### Database Changes
Updated `models/appeal_model.py` with additional fields:
- `status` - Appeal status (pending, approved, denied)
- `response` - Server owner's response message
- `userDiscordTag` - Discord tag of the user who appealed

## Quick Start

### 1. Update Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Discord OAuth
Edit `~/.dbab-config/dbab.json`:

```json
{
  "discord": {
    "client_id": "YOUR_CLIENT_ID_HERE",
    "client_secret": "YOUR_CLIENT_SECRET_HERE",
    "redirect_uri": "http://localhost:5173/auth/discord/callback"
  },
  "jwt": {
    "secret": "your-secret-key-change-in-production"
  }
}
```

**Get Discord credentials:**
1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Create or select an application
3. Go to OAuth2 → General
4. Copy Client ID and Client Secret
5. Add Redirect URI: `http://localhost:5173/auth/discord/callback`

### 3. Run Database Migrations
```bash
python migrations.py
```

This creates the new `users` and `guilds` tables and adds missing columns to `appeals`.

### 4. Start the API
```bash
python main.py
```

## API Endpoints

### Authentication (`/auth`)

| Method | Endpoint | Auth | Purpose |
|--------|----------|------|---------|
| GET | `/auth/discord-auth-url` | No | Get Discord authorization URL |
| POST | `/auth/discord-callback` | No | Handle OAuth callback, return JWT |
| GET | `/auth/me` | Yes | Get current user info |

### Guilds (`/guilds`)

| Method | Endpoint | Auth | Purpose |
|--------|----------|------|---------|
| GET | `/guilds` | Yes | Get user's owned guilds |
| GET | `/guilds/{guild_id}` | Yes | Get specific guild |
| GET | `/guilds/{guild_id}/stats` | Yes | Get guild appeal statistics |

### Appeals (`/appeals`)

| Method | Endpoint | Auth | Purpose |
|--------|----------|------|---------|
| GET | `/appeals` | Yes | Get all appeals for user's guilds |
| GET | `/appeals/{guild_id}` | Yes | Get guild's appeals |
| GET | `/appeals/detail/{appeal_id}` | Yes | Get appeal details |
| PUT | `/appeals/{appeal_id}` | Yes | Update appeal status |

## Authentication

The new dashboard endpoints use **JWT Bearer tokens**:

```
Authorization: Bearer <your_jwt_token>
```

**Legacy routes** (bans, cache, acl) continue to use the existing ACL/API key authentication.

## Request/Response Examples

### Login with Discord
```bash
# 1. Get auth URL
curl http://localhost:3000/auth/discord-auth-url

# Response:
{"url": "https://discord.com/api/oauth2/authorize?..."}

# 2. User authorizes and is redirected with code
# Dashboard exchanges code for token
curl -X POST http://localhost:3000/auth/discord-callback \
  -H "Content-Type: application/json" \
  -d '{"code": "oauth_code_here"}'

# Response:
{
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": "uuid",
    "discord_id": "123456789",
    "discord_tag": "username#0000",
    "avatar": "avatar_hash"
  }
}
```

### Get User's Guilds
```bash
curl -H "Authorization: Bearer <token>" \
  http://localhost:3000/guilds

# Response:
[
  {
    "id": "guild_id",
    "name": "My Server",
    "icon": "icon_hash",
    "owner_id": "user_id"
  }
]
```

### Get Guild Appeals
```bash
curl -H "Authorization: Bearer <token>" \
  http://localhost:3000/appeals/guild_id

# Response:
[
  {
    "id": 1,
    "userId": "user_id",
    "guildId": "guild_id",
    "reason": "Appeal message",
    "status": "pending",
    "createdAt": "2024-01-01T10:00:00",
    "updatedAt": "2024-01-01T10:00:00",
    "userDiscordTag": "username#0000"
  }
]
```

### Update Appeal Status
```bash
curl -X PUT -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"status": "approved", "reason": "Appeal approved"}' \
  http://localhost:3000/appeals/1

# Response: Updated appeal object
```

## Environment Variables

The API loads configuration from `~/.dbab-config/dbab.json`. Required fields:

```json
{
  "bot": { "token": "..." },
  "mysql": {
    "host": "localhost",
    "user": "root",
    "password": "password",
    "database": "dbab_bot",
    "port": 3306
  },
  "discord": {
    "client_id": "...",
    "client_secret": "...",
    "redirect_uri": "..."
  },
  "jwt": {
    "secret": "..."
  }
}
```

## Troubleshooting

### Migrations Failed
- Ensure MySQL is running
- Check database credentials in config
- Verify database user has ALTER TABLE permissions

### Discord OAuth Not Working
- Verify Client ID and Secret
- Check redirect URI matches (case-sensitive)
- Clear browser cookies/cache
- Ensure bot is in Discord app's connected apps

### Token Validation Fails
- Check JWT secret is correct and consistent
- Verify token hasn't expired (currently no expiration set)
- Ensure Authorization header format is correct: `Bearer <token>`

## Development Notes

- The dashboard and API work together seamlessly
- Old ACL-based routes remain functional
- CORS is configured to allow the dashboard on localhost:5173
- All JWT tokens are stored in browser localStorage
- Tokens are cleared on logout or 401 response

## Security Checklist

- [ ] Change JWT secret in production
- [ ] Use HTTPS in production
- [ ] Don't commit config files with secrets
- [ ] Validate all user input on backend
- [ ] Rate limit API endpoints
- [ ] Regularly rotate Discord OAuth secret
- [ ] Use strong database passwords
