# NULL — Rust Clan

Website + Discord bot for the NULL Rust clan application system.

**Website:** https://null-clan-website-zpojshxa.devinapps.com  
**Discord:** https://discord.gg/ATaFVyEgYs

## Structure

```
├── main.py          # Discord bot + API (deploy this to Railway)
├── requirements.txt # Python dependencies
├── Dockerfile       # Container config
├── Procfile         # Railway/Heroku process file
├── railway.toml     # Railway config
└── website/         # Static frontend (hosted on devinapps.com)
    ├── index.html
    ├── style.css
    └── script.js
```

## Quick Deploy (Bot)

[![Deploy on Railway](https://railway.com/button.svg)](https://railway.com/new/github)

### Steps:

1. **Fork this repo** to your GitHub account
2. Go to [railway.app](https://railway.app) → sign in with GitHub
3. Click **"New Project"** → **"Deploy from GitHub Repo"** → select your fork
4. Go to **Variables** tab → add `DISCORD_BOT_TOKEN` with your bot token
5. Railway auto-deploys. Go to **Settings** → **Networking** → **Generate Domain**
6. Copy your Railway URL (e.g. `https://null-clan-production.up.railway.app`)
7. Edit `website/script.js` line 2 — replace the URL with your Railway URL
8. The website will auto-update (already hosted) or redeploy it

## Discord Bot Commands

| Command | Description |
|---------|-------------|
| `/app view <id>` | View full details of an application |
| `/app accept <id>` | Accept an application |
| `/app deny <id>` | Deny an application |
| `/app listall` | List all applications with status |

## Bot Setup (if not done)

1. [Discord Developer Portal](https://discord.com/developers/applications) → New Application
2. **Bot** tab → Reset Token → copy it
3. Enable **Message Content Intent**
4. **OAuth2** → URL Generator:
   - Scopes: `bot`, `applications.commands`
   - Permissions: `Send Messages`, `Embed Links`
5. Use generated URL to invite bot to your server

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `DISCORD_BOT_TOKEN` | Yes | Your Discord bot token |
| `PORT` | No | Auto-set by Railway |
