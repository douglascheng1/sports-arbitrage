# Sports Arbitrage Platform

Find the best odds across sportsbooks and prediction markets. Get real-time alerts when arbitrage opportunities appear.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (Next.js)                       │
│                    Hosted on Vercel                         │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                      Supabase                               │
│  - PostgreSQL Database                                      │
│  - Authentication                                           │
│  - Real-time subscriptions (WebSocket)                      │
└──────────────────────────┬──────────────────────────────────┘
                           ▲
                           │
┌──────────────────────────┴──────────────────────────────────┐
│                  Backend Scraper (Python)                   │
│                  Hosted on Railway                          │
└─────────────────────────────────────────────────────────────┘
```

## Project Structure

```
sports-arbitrage/
├── frontend/                 # Next.js web app
│   ├── src/
│   │   ├── app/             # App router pages
│   │   ├── components/      # React components
│   │   └── lib/             # Utilities & Supabase client
│   └── package.json
│
├── scrapers/                 # Data scrapers
│   ├── kalshi_scraper.py
│   ├── polymarket_scraper.py
│   └── odds_api_scraper.py
│
├── services/                 # Backend services
│   ├── database.py          # SQLAlchemy models (local dev)
│   ├── supabase_client.py   # Supabase client (production)
│   ├── scheduler.py         # APScheduler job runner
│   └── alerts.py            # Discord/notification service
│
├── supabase/
│   └── migrations/          # Database migrations
│
├── best_lines.py            # Core odds comparison logic
├── sports_config.py         # Sports & team configuration
├── config.py                # Environment configuration
├── run_service.py           # Backend entry point
└── requirements.txt
```

## Setup

### 1. Supabase Setup

1. Create a project at [supabase.com](https://supabase.com)
2. Go to SQL Editor and run `supabase/migrations/001_initial_schema.sql`
3. Go to Settings > API and copy:
   - Project URL
   - `anon` public key (for frontend)
   - `service_role` key (for backend)

### 2. Backend Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env

# Edit .env with your keys:
# - ODDS_API_KEY
# - SUPABASE_URL
# - SUPABASE_SERVICE_KEY
# - DISCORD_WEBHOOK_URL (optional)

# Initialize local database (for testing)
python run_service.py --init-db

# Run a single scan
python run_service.py --once

# Start the scheduler
python run_service.py
```

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Copy environment template
cp .env.local.example .env.local

# Edit .env.local with your Supabase keys:
# - NEXT_PUBLIC_SUPABASE_URL
# - NEXT_PUBLIC_SUPABASE_ANON_KEY

# Run development server
npm run dev
```

**Note:** Requires Node.js 20+

### 4. Deployment

**Frontend (Vercel):**
1. Connect your GitHub repo to Vercel
2. Set environment variables in Vercel dashboard
3. Deploy

**Backend (Railway):**
1. Create a new project on Railway
2. Connect your GitHub repo
3. Set environment variables
4. Deploy

## Features

- **Best Lines Dashboard**: See the best odds for every game across all platforms
- **Real-time Updates**: WebSocket-powered live odds updates
- **Arbitrage Detection**: Automatic detection of profitable opportunities
- **Multi-platform**: DraftKings, FanDuel, BetMGM, Kalshi, Polymarket, and more
- **Alerts**: Discord, email, and SMS notifications

## API Credits

The Odds API usage:
- Free tier: 500 credits/month
- $30/month: 20,000 credits
- Each scan uses ~3 credits

Recommended: Poll every 3-5 minutes during active hours.

## License

Private - All rights reserved
