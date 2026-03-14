# ✅ DBAB Dashboard API Integration - COMPLETE

All API endpoints have been successfully added to the DBAB API project to support the React dashboard!

## 📦 What Was Added

### 8 New Files Created
- ✅ 2 Database Models (User, Guild)
- ✅ 2 Controllers (Auth, Guild)
- ✅ 3 Route Sets (Auth, Guild, Dashboard Appeals)
- ✅ 1 Middleware (Discord Auth)
- ✅ Setup automation script
- ✅ Migration script
- ✅ Configuration template
- ✅ Comprehensive documentation

### 3 Existing Files Updated
- ✅ `app.py` - Added new routes & middleware
- ✅ `models/appeal_model.py` - Added status, response, userDiscordTag fields
- ✅ `requirements.txt` - Added PyJWT, aiohttp, python-dotenv

## 🚀 Quick Start

### 1. Install Dependencies
```bash
cd /home/ken/repos/dbab-api
pip install -r requirements.txt
```

### 2. Configure Discord OAuth
Edit `~/.dbab-config/dbab.json`:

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
    "client_id": "YOUR_DISCORD_APP_ID",
    "client_secret": "YOUR_DISCORD_APP_SECRET",
    "redirect_uri": "http://localhost:5173/auth/discord/callback"
  },
  "jwt": {
    "secret": "change_this_to_random_string_in_production"
  }
}
```

**Get Discord credentials from:** https://discord.com/developers/applications

### 3. Run Database Migrations
```bash
python migrations.py
```

Creates new tables: `users`, `guilds` and updates `appeals` table.

### 4. Start the API
```bash
python main.py
```

API runs on http://localhost:3000

### 5. Start the Dashboard
```bash
cd /home/ken/repos/DBAB-APP
npm install
npm run dev
```

Dashboard runs on http://localhost:5173

## 📚 All New Endpoints

### Authentication (`/auth`)
| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/auth/discord-auth-url` | GET | Get Discord OAuth URL |
| `/auth/discord-callback` | POST | Handle OAuth callback |
| `/auth/me` | GET | Get current user (requires JWT) |

### Guilds (`/guilds`) - Requires JWT
| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/guilds` | GET | Get user's owned guilds |
| `/guilds/{guild_id}` | GET | Get specific guild |
| `/guilds/{guild_id}/stats` | GET | Get guild appeal statistics |

### Appeals (`/appeals`) - Requires JWT
| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/appeals` | GET | Get all appeals for user's guilds |
| `/appeals/{guild_id}` | GET | Get specific guild's appeals |
| `/appeals/detail/{appeal_id}` | GET | Get appeal details |
| `/appeals/{appeal_id}` | PUT | Update appeal status/add response |

## 🔐 Authentication

### Public Endpoints (No auth required)
- `GET /auth/discord-auth-url`
- `POST /auth/discord-callback`
- `GET /health`
- `GET /`

### Protected Endpoints (JWT required)
All endpoints in `/auth` (except callback), `/guilds`, and `/appeals` require:
```
Authorization: Bearer <your_jwt_token>
```

### Legacy Routes (ACL/API Key required)
Existing routes continue using API key authentication in header.

## 📖 Documentation Files

Read these in order:

1. **FILES_ADDED.md** - Overview of all changes
2. **DASHBOARD_SETUP.md** - Detailed setup instructions  
3. **DASHBOARD_API_GUIDE.md** - Complete API reference
4. **INTEGRATION_COMPLETE.md** - Architecture & data flow

## ✨ Features Enabled

✅ Discord OAuth2 login  
✅ JWT-based authentication  
✅ Per-user guild management  
✅ Appeal approval/denial system  
✅ Appeal response messages  
✅ Guild-based statistics  
✅ Backward compatibility with existing ACL routes  
✅ CORS configured for dashboard  

## 🔄 Data Flow

```
User → Dashboard (5173)
         ↓
    "Login with Discord"
         ↓
    API (3000) /auth/discord-auth-url
         ↓
    Discord OAuth ← Redirect URI ← User Authorizes
         ↓
    API /auth/discord-callback ← Code from Discord
         ↓
    JWT Token Generated ← User Created/Updated
         ↓
    Dashboard Stores Token
         ↓
    Dashboard → API /guilds (with JWT)
         ↓
    User's Servers Displayed
         ↓
    User Selects Server
         ↓
    Dashboard → API /appeals/{guild_id} (with JWT)
         ↓
    Server's Appeals Listed
         ↓
    User Reviews Appeal
         ↓
    Dashboard → API PUT /appeals/{id} (with JWT)
         ↓
    Appeal Status Updated ✅
```

## 📊 Database Changes

### New Tables
- `users` - Discord user accounts
- `guilds` - Discord servers

### Updated Tables
- `appeals` - Added status, response, userDiscordTag

See `migrations.py` for complete schema.

## 🐛 Troubleshooting

### API Won't Start
```bash
# Check syntax errors
python -m py_compile app.py

# Check config file exists
cat ~/.dbab-config/dbab.json

# Check database connection
python migrations.py
```

### JWT Token Errors
- Clear browser localStorage: `localStorage.clear()`
- Re-login through Discord
- Check JWT secret in config matches

### Discord OAuth Fails
- Verify Client ID and Secret
- Check redirect URI matches exactly: `http://localhost:5173/auth/discord/callback`
- Visit https://discord.com/developers/applications to verify

### CORS Errors
- Reload browser page (Ctrl+F5)
- Check both API and Dashboard are running
- Verify API is on port 3000

## 📈 Project Structure

```
/home/ken/repos/
├── DBAB-APP/              ← React Dashboard
│   └── Consumes API endpoints
├── dbab-api/              ← FastAPI Backend
│   ├── models/            ← Database models
│   ├── controllers/       ← Business logic
│   ├── routes/            ← API endpoints
│   ├── middleware/        ← Auth & logging
│   └── database/          ← DB configuration
├── dbab-bot/              ← Discord Bot
└── dbab-api-node/         ← Alternative API
```

## ✅ Deployment Steps

1. **Server Setup**
   - [ ] Install Python 3.8+
   - [ ] Install MySQL 5.7+
   - [ ] Install Node.js 16+

2. **Database Setup**
   - [ ] Create `dbab_bot` database
   - [ ] Run `python migrations.py`

3. **API Setup**
   - [ ] Clone/pull dbab-api
   - [ ] Configure Discord OAuth credentials
   - [ ] `pip install -r requirements.txt`
   - [ ] `python main.py` (or use PM2/systemd)

4. **Dashboard Setup**
   - [ ] Clone/pull DBAB-APP
   - [ ] `npm install`
   - [ ] `npm run build`
   - [ ] Deploy to web server (or `npm run dev` for testing)

5. **Bot Setup**
   - [ ] Configure bot token
   - [ ] Update bot guilds to use API
   - [ ] Start bot process

## 🔒 Security Recommendations

- [ ] Change `jwt.secret` to random 32+ character string
- [ ] Use HTTPS in production
- [ ] Store secrets in environment variables
- [ ] Use strong MySQL password
- [ ] Implement rate limiting on API
- [ ] Add input validation (already partially done)
- [ ] Regular security audits
- [ ] Keep dependencies updated

## 📞 Support Resources

- **Discord API Docs**: https://discord.com/developers/docs
- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **JWT Info**: https://jwt.io/
- **React Docs**: https://react.dev/
- **SQLAlchemy**: https://sqlalchemy.org/

## 🎉 You're All Set!

The DBAB Dashboard and API are now fully integrated and ready to use!

```bash
# Terminal 1: Run API
cd /home/ken/repos/dbab-api
python main.py

# Terminal 2: Run Dashboard
cd /home/ken/repos/DBAB-APP
npm run dev

# Open http://localhost:5173 in browser
# Click "Login with Discord"
# Select your server
# Manage appeals! 🚀
```

For detailed information about any endpoint, see **DASHBOARD_API_GUIDE.md**

---

**Last Updated**: March 13, 2026  
**Status**: ✅ Complete & Ready for Use
