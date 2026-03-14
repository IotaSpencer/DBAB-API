# DBAB Dashboard - Complete Integration Summary

This document provides an overview of all the API endpoints and changes made to support the Discord Bot Dashboard.

## 📦 What Was Added to DBAB API

### New Database Models
```
models/
  ├── user_model.py          # Discord user information
  └── guild_model.py         # Server/guild information
```

### New Controllers
```
controllers/
  ├── auth_controller.py     # JWT tokens, user management
  └── guild_controller.py    # Guild and appeal statistics
```

### New Routes/Endpoints
```
routes/
  ├── auth_routes.py                 # /auth/* endpoints
  ├── guild_routes.py                # /guilds/* endpoints
  └── dashboard_appeals_routes.py    # /appeals/* endpoints (dashboard-specific)
```

### Enhanced Models
```
models/
  └── appeal_model.py        # Added: status, response, userDiscordTag
```

### New Middleware
```
middleware/
  └── discord_auth.py        # JWT token verification
```

### Updated Files
```
app.py                 # Added new routes and middleware
requirements.txt       # Added PyJWT, aiohttp, python-dotenv
```

### Utilities & Documentation
```
migrations.py                  # Database schema updates
setup-dashboard.sh            # Setup automation script
dbab.json.example            # Config template
DASHBOARD_SETUP.md           # Setup instructions
DASHBOARD_API_GUIDE.md       # API reference
```

## 🔐 Authentication Methods

### New: Discord OAuth + JWT
- Dashboard uses Discord OAuth2 for login
- API generates JWT tokens after verification
- JWT tokens used for all dashboard API calls

### Existing: ACL/API Keys
- Legacy routes continue using API key authentication
- Backward compatible - existing integrations unaffected

## 🌐 Complete Endpoint List

### Authentication Endpoints
```
GET    /auth/discord-auth-url         Get Discord OAuth URL
POST   /auth/discord-callback         Handle OAuth callback
GET    /auth/me                       Get current user
```

### Guild Endpoints
```
GET    /guilds                        Get user's owned guilds
GET    /guilds/{guild_id}            Get specific guild
GET    /guilds/{guild_id}/stats      Get appeal statistics
```

### Appeal Endpoints (Dashboard Only)
```
GET    /appeals                       Get all user's appeals
GET    /appeals/{guild_id}           Get guild's appeals
GET    /appeals/detail/{appeal_id}   Get appeal details
PUT    /appeals/{appeal_id}          Update appeal status
```

## 🔄 Complete User Flow

### 1. User Starts Dashboard
- Navigates to http://localhost:5173
- Dashboard redirects to login page

### 2. User Clicks "Login with Discord"
```
Dashboard → API: GET /auth/discord-auth-url
API → Dashboard: Returns Discord OAuth URL
Dashboard → Browser: Redirects to Discord authorization
```

### 3. User Authorizes on Discord
```
Discord → Browser: Redirects with OAuth code
Browser → Dashboard: Code in URL
```

### 4. Dashboard Exchanges Code for Token
```
Dashboard → API: POST /auth/discord-callback
              Body: { "code": "..." }
API → Discord: Validates code
API → Database: Creates/updates user and guilds
API → Dashboard: Returns JWT token + user info
```

### 5. Dashboard Stores Token and Redirects
```
Dashboard: Saves token to localStorage
Browser: Redirects to /dashboard
```

### 6. Dashboard Loads User's Servers
```
Dashboard → API: GET /guilds
             Headers: Authorization: Bearer <token>
API: Verifies token, retrieves user's owned guilds
API → Dashboard: Returns list of guilds
```

### 7. User Selects Server to Manage
```
Dashboard → API: GET /appeals/{guild_id}
             Headers: Authorization: Bearer <token>
API: Verifies token, verifies user owns guild
API: Queries appeals for that guild
API → Dashboard: Returns appeals list
```

### 8. User Reviews and Manages Appeals
```
Dashboard → API: PUT /appeals/{appeal_id}
             Headers: Authorization: Bearer <token>
             Body: { "status": "approved", "reason": "..." }
API: Updates appeal in database
API → Dashboard: Returns updated appeal
```

## 📊 Database Schema

### users Table
```sql
id (PK)          - UUID
discord_id       - Discord user ID
discord_tag      - Discord username#discriminator
avatar           - Discord avatar URL
email            - User email
created_at       - Registration timestamp
updated_at       - Last update timestamp
```

### guilds Table
```sql
id (PK)          - Discord guild/server ID
name             - Server name
icon             - Server icon hash
owner_id (FK)    - User ID who owns the server
created_at       - Creation timestamp
updated_at       - Last update timestamp
```

### appeals (Updated) Table
```sql
[existing columns...]
status           - pending | approved | denied
response         - Server owner's response message
userDiscordTag   - Discord tag of appeal creator
```

## 🔑 Configuration

Required in `~/.dbab-config/dbab.json`:

```json
{
  "discord": {
    "client_id": "YOUR_APP_ID",
    "client_secret": "YOUR_APP_SECRET",
    "redirect_uri": "http://localhost:5173/auth/discord/callback"
  },
  "jwt": {
    "secret": "your_secret_key_here"
  }
}
```

## 🚀 Running Everything

### Terminal 1: Start DBAB API
```bash
cd /home/ken/repos/dbab-api
python main.py
# API runs on http://localhost:3000
```

### Terminal 2: Start Dashboard
```bash
cd /home/ken/repos/DBAB-APP
npm install  # First time only
npm run dev
# Dashboard runs on http://localhost:5173
```

## 📝 Example Requests

### Get Discord Auth URL
```bash
curl http://localhost:3000/auth/discord-auth-url
# → {"url": "https://discord.com/api/oauth2/authorize?..."}
```

### Login with Discord (Dashboard does this automatically)
```bash
curl -X POST http://localhost:3000/auth/discord-callback \
  -H "Content-Type: application/json" \
  -d '{"code": "oauth_code"}'
# → {"token": "eyJ0eX...", "user": {...}}
```

### Get Current User
```bash
curl -H "Authorization: Bearer TOKEN" \
  http://localhost:3000/auth/me
# → {"id": "...", "discord_id": "...", "discord_tag": "..."}
```

### Get User's Guilds
```bash
curl -H "Authorization: Bearer TOKEN" \
  http://localhost:3000/guilds
# → [{"id": "...", "name": "...", "icon": "..."}, ...]
```

### Get Guild's Appeals
```bash
curl -H "Authorization: Bearer TOKEN" \
  http://localhost:3000/appeals/GUILD_ID
# → [{"id": 1, "userId": "...", "status": "pending", ...}, ...]
```

### Approve an Appeal
```bash
curl -X PUT -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"status": "approved", "reason": "Approved!"}' \
  http://localhost:3000/appeals/1
# → {"id": 1, ..., "status": "approved"}
```

## ✅ Checklist to Get Started

- [ ] Update `~/.dbab-config/dbab.json` with Discord credentials
- [ ] Run `python migrations.py` in dbab-api folder
- [ ] Install dbab-api dependencies: `pip install -r requirements.txt`
- [ ] Start dbab-api: `python main.py`
- [ ] Install dashboard dependencies: `npm install`
- [ ] Start dashboard: `npm run dev`
- [ ] Open http://localhost:5173 in browser
- [ ] Click "Login with Discord"
- [ ] Select a server to manage appeals

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| 401 Unauthorized | Clear localStorage, re-login with Discord |
| CORS errors | Ensure API is running, check config |
| Discord OAuth fails | Verify client_id/secret and redirect URI |
| Tables don't exist | Run `python migrations.py` |
| Token invalid | Check JWT secret is correct, restart API |

## 📚 Additional Resources

- [Discord Developer Portal](https://discord.com/developers/applications)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [JWT Documentation](https://jwt.io/)
- [React Documentation](https://react.dev/)

## 🔒 Security Notes

⚠️  **Before Production:**
1. Change JWT secret to a strong random string
2. Use HTTPS instead of HTTP
3. Set Discord OAuth to production app
4. Use environment variables for secrets
5. Implement rate limiting
6. Add input validation on all endpoints
7. Regularly audit access logs

## 🤝 Support

For issues:
1. Check logs in terminal running API
2. Check browser console for Dashboard errors
3. Verify config file has all required fields
4. Ensure Discord app settings match config
5. Clear browser cache and localStorage
