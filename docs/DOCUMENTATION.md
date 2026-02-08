# Sports Arbitrage Platform - Technical Documentation

## Table of Contents

1. [Project Overview](#project-overview)
2. [Architecture](#architecture)
3. [Tech Stack](#tech-stack)
4. [Project Structure](#project-structure)
5. [Database Schema](#database-schema)
6. [Backend Services](#backend-services)
7. [Frontend Application](#frontend-application)
8. [Real-time Updates](#real-time-updates)
9. [Authentication Flow](#authentication-flow)
10. [Data Flow](#data-flow)
11. [API Rate Limits & Costs](#api-rate-limits--costs)
12. [Deployment Guide](#deployment-guide)
13. [Development Roadmap](#development-roadmap)
14. [Completed vs Pending](#completed-vs-pending)

---

## Project Overview

### What It Does

A web platform that aggregates sports betting odds from multiple sources (traditional sportsbooks and prediction markets) to help users:

1. **Find Best Lines** - See which platform offers the best odds for any bet
2. **Detect Arbitrage** - Identify opportunities where betting both sides guarantees profit
3. **Get Alerts** - Receive notifications when profitable opportunities appear

### Target Users

- Sports bettors looking for the best odds
- Arbitrage bettors seeking risk-free profits
- Prediction market traders

### Key Differentiators

- Includes **prediction markets** (Kalshi, Polymarket) - most competitors only track sportsbooks
- **Real-time updates** via WebSockets
- **Cross-platform arbitrage** between sportsbooks and prediction markets

---

## Architecture

### High-Level Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              USER BROWSER                                   │
│                                                                             │
│   ┌─────────────────────────────────────────────────────────────────────┐  │
│   │                     Next.js Frontend                                │  │
│   │                                                                     │  │
│   │  • Landing Page (/)                                                 │  │
│   │  • Auth Pages (/login, /signup)                                     │  │
│   │  • Dashboard (/dashboard) - requires auth                           │  │
│   │  • Real-time odds display with WebSocket subscription               │  │
│   │                                                                     │  │
│   └─────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      │ HTTPS / WebSocket
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              SUPABASE                                       │
│                                                                             │
│   ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│   │              │  │              │  │              │  │              │  │
│   │     Auth     │  │  PostgreSQL  │  │   Realtime   │  │   Storage    │  │
│   │              │  │   Database   │  │  (WebSocket) │  │   (logos)    │  │
│   │  • Email     │  │              │  │              │  │              │  │
│   │  • OAuth     │  │  • users     │  │  • odds      │  │              │  │
│   │  • Sessions  │  │  • events    │  │  • events    │  │              │  │
│   │              │  │  • odds      │  │  • arbs      │  │              │  │
│   │              │  │  • arbs      │  │              │  │              │  │
│   │              │  │              │  │              │  │              │  │
│   └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘  │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                      ▲
                                      │ Writes data (service key)
                                      │
┌─────────────────────────────────────────────────────────────────────────────┐
│                         BACKEND SCRAPER SERVICE                             │
│                            (Python on Railway)                              │
│                                                                             │
│   ┌─────────────────────────────────────────────────────────────────────┐  │
│   │                         APScheduler                                 │  │
│   │                    (runs every N hours)                             │  │
│   └─────────────────────────────────────────────────────────────────────┘  │
│                                      │                                      │
│                                      ▼                                      │
│   ┌─────────────────────────────────────────────────────────────────────┐  │
│   │                         Scrapers                                    │  │
│   │                                                                     │  │
│   │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐                 │  │
│   │  │   Kalshi    │  │ Polymarket  │  │  Odds API   │                 │  │
│   │  │  Scraper    │  │  Scraper    │  │  Scraper    │                 │  │
│   │  └─────────────┘  └─────────────┘  └─────────────┘                 │  │
│   │                                                                     │  │
│   └─────────────────────────────────────────────────────────────────────┘  │
│                                      │                                      │
│                                      ▼                                      │
│   ┌─────────────────────────────────────────────────────────────────────┐  │
│   │                    Best Lines Finder                                │  │
│   │                                                                     │  │
│   │  • Normalizes team names across platforms                           │  │
│   │  • Matches games across data sources                                │  │
│   │  • Finds best odds for each market                                  │  │
│   │  • Detects arbitrage opportunities                                  │  │
│   │                                                                     │  │
│   └─────────────────────────────────────────────────────────────────────┘  │
│                                      │                                      │
│                                      ▼                                      │
│   ┌─────────────────────────────────────────────────────────────────────┐  │
│   │                      Alert Service                                  │  │
│   │                                                                     │  │
│   │  • Discord webhooks                                                 │  │
│   │  • Email (future)                                                   │  │
│   │  • SMS (future)                                                     │  │
│   │                                                                     │  │
│   └─────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      │ API Calls
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          EXTERNAL DATA SOURCES                              │
│                                                                             │
│   ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                     │
│   │              │  │              │  │              │                     │
│   │    Kalshi    │  │  Polymarket  │  │  The Odds    │                     │
│   │     API      │  │     API      │  │     API      │                     │
│   │              │  │              │  │              │                     │
│   │  (free)      │  │  (free)      │  │  ($30/mo)    │                     │
│   │              │  │              │  │              │                     │
│   └──────────────┘  └──────────────┘  └──────────────┘                     │
│                                                                             │
│   Prediction Markets                  Traditional Sportsbooks:              │
│                                       DraftKings, FanDuel, BetMGM, etc.    │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Design Principles

1. **Separation of Concerns**
   - Frontend handles UI/UX only
   - Backend handles data scraping only
   - Supabase handles data storage, auth, and real-time

2. **Real-time First**
   - Supabase Realtime pushes updates to all connected clients
   - No polling from frontend - WebSocket subscriptions

3. **Security**
   - Row Level Security (RLS) on all tables
   - Service key only used in backend
   - Anon key used in frontend (safe to expose)

4. **Scalability**
   - Stateless backend (can run multiple instances)
   - Supabase handles connection pooling
   - Frontend on Vercel CDN

---

## Tech Stack

### Frontend

| Technology | Purpose | Why Chosen |
|------------|---------|------------|
| **Next.js 14** | React framework | App Router, SSR, easy deployment |
| **TypeScript** | Type safety | Catch errors early, better DX |
| **Tailwind CSS** | Styling | Rapid UI development |
| **Supabase JS** | Database client | Real-time subscriptions built-in |

### Backend

| Technology | Purpose | Why Chosen |
|------------|---------|------------|
| **Python 3.11+** | Scraper runtime | Existing scrapers, good for data processing |
| **FastAPI** | API framework | Async support, automatic docs (future use) |
| **APScheduler** | Job scheduling | Simple, reliable cron-like scheduling |
| **SQLAlchemy** | Local ORM | Development/testing with SQLite |
| **Supabase Python** | Production DB | Direct writes to Supabase |

### Infrastructure

| Service | Purpose | Cost |
|---------|---------|------|
| **Supabase** | Database, Auth, Realtime | Free tier / $25/mo |
| **Vercel** | Frontend hosting | Free tier / $20/mo |
| **Railway** | Backend hosting | $5 credit / ~$10-20/mo |
| **The Odds API** | Sportsbook data | $30/mo for 20k credits |

### Total Estimated Cost: ~$50-75/month

---

## Project Structure

```
sports-arbitrage/
│
├── frontend/                          # Next.js application
│   ├── src/
│   │   ├── app/                       # App Router pages
│   │   │   ├── page.tsx               # Landing page (/)
│   │   │   ├── layout.tsx             # Root layout
│   │   │   ├── globals.css            # Global styles
│   │   │   │
│   │   │   ├── (auth)/                # Auth group (no layout nesting)
│   │   │   │   ├── login/
│   │   │   │   │   └── page.tsx       # Login form
│   │   │   │   └── signup/
│   │   │   │       └── page.tsx       # Signup form
│   │   │   │
│   │   │   ├── (dashboard)/           # Dashboard group (shared layout)
│   │   │   │   ├── layout.tsx         # Auth-protected layout with nav
│   │   │   │   └── dashboard/
│   │   │   │       └── page.tsx       # Main odds dashboard
│   │   │   │
│   │   │   └── auth/                  # Auth API routes
│   │   │       ├── callback/
│   │   │       │   └── route.ts       # OAuth callback handler
│   │   │       └── signout/
│   │   │           └── route.ts       # Logout handler
│   │   │
│   │   ├── components/                # React components (future)
│   │   │   ├── ui/                    # Base UI components
│   │   │   ├── EventCard.tsx
│   │   │   ├── OddsCell.tsx
│   │   │   └── SportTabs.tsx
│   │   │
│   │   ├── lib/                       # Utilities
│   │   │   ├── supabase/
│   │   │   │   ├── client.ts          # Browser Supabase client
│   │   │   │   ├── server.ts          # Server Supabase client
│   │   │   │   └── middleware.ts      # Auth middleware helper
│   │   │   ├── database.types.ts      # TypeScript DB types
│   │   │   └── utils.ts               # Helper functions
│   │   │
│   │   └── middleware.ts              # Next.js middleware (auth)
│   │
│   ├── public/                        # Static assets
│   ├── package.json
│   ├── tsconfig.json
│   ├── tailwind.config.ts
│   ├── next.config.js
│   └── .env.local.example
│
├── scrapers/                          # Data collection
│   ├── kalshi_scraper.py              # Kalshi prediction market
│   ├── polymarket_scraper.py          # Polymarket prediction market
│   └── odds_api_scraper.py            # Traditional sportsbooks
│
├── services/                          # Backend services
│   ├── __init__.py
│   ├── database.py                    # SQLAlchemy models (local dev)
│   ├── supabase_client.py             # Supabase client (production)
│   ├── scheduler.py                   # APScheduler job runner
│   └── alerts.py                      # Discord notification service
│
├── supabase/
│   └── migrations/
│       └── 001_initial_schema.sql     # Database schema
│
├── docs/
│   └── DOCUMENTATION.md               # This file
│
├── best_lines.py                      # Core odds comparison logic
├── sports_config.py                   # Sports & team configuration
├── config.py                          # Environment configuration
├── run_service.py                     # Backend entry point
├── requirements.txt                   # Python dependencies
├── .env.example                       # Environment template
└── README.md                          # Quick start guide
```

---

## Database Schema

### Entity Relationship Diagram

```
┌─────────────────┐       ┌─────────────────┐
│     auth.users  │       │    profiles     │
│   (Supabase)    │◄──────│                 │
│                 │  1:1  │  id (FK)        │
│  id             │       │  email          │
│  email          │       │  username       │
│  ...            │       │  location_*     │
└─────────────────┘       │  show_unavail   │
                          └─────────────────┘
                                   │
                                   │ 1:N
                                   ▼
                          ┌─────────────────┐
                          │ notification_   │
                          │   settings      │
                          │                 │
                          │  user_id (FK)   │
                          │  channel        │
                          │  endpoint       │
                          │  min_margin     │
                          └─────────────────┘


┌─────────────────┐       ┌─────────────────┐       ┌─────────────────┐
│     sports      │       │     events      │       │      odds       │
│                 │◄──────│                 │◄──────│                 │
│  id (PK)        │  1:N  │  id (PK)        │  1:N  │  id (PK)        │
│  name           │       │  sport_id (FK)  │       │  event_id (FK)  │
│  active         │       │  home_team      │       │  market_type    │
│  display_order  │       │  away_team      │       │  selection      │
└─────────────────┘       │  start_time     │       │  line           │
                          │  status         │       │  best_price     │
                          │  external_ids   │       │  best_platform  │
                          └─────────────────┘       │  all_odds       │
                                   │                └─────────────────┘
                                   │
                                   │ 1:N
                                   ▼
                          ┌─────────────────┐
                          │   arbitrage_    │
                          │  opportunities  │
                          │                 │
                          │  event_id (FK)  │
                          │  market_type    │
                          │  margin         │
                          │  side1_*        │
                          │  side2_*        │
                          │  is_active      │
                          └─────────────────┘


┌─────────────────┐       ┌─────────────────┐
│    platforms    │       │   scan_logs     │
│                 │       │                 │
│  id (PK)        │       │  id (PK)        │
│  name           │       │  started_at     │
│  type           │       │  completed_at   │
│  logo_url       │       │  events_updated │
│  base_url       │       │  opps_found     │
│  regions        │       │  alerts_sent    │
└─────────────────┘       └─────────────────┘
```

### Key Tables

#### `events`
Stores game/match information.

| Column | Type | Description |
|--------|------|-------------|
| id | UUID | Primary key |
| sport_id | TEXT | FK to sports |
| home_team | TEXT | Display name |
| away_team | TEXT | Display name |
| home_team_normalized | TEXT | For matching (e.g., "lakers") |
| away_team_normalized | TEXT | For matching |
| start_time | TIMESTAMPTZ | Game start time |
| status | TEXT | upcoming, live, finished, cancelled |
| external_ids | JSONB | IDs from each platform |

#### `odds`
Current best odds for each market. **Real-time enabled.**

| Column | Type | Description |
|--------|------|-------------|
| id | UUID | Primary key |
| event_id | UUID | FK to events |
| market_type | TEXT | moneyline, spread, total |
| selection | TEXT | home, away, over, under |
| line | NUMERIC | Spread/total line (null for ML) |
| best_price | INTEGER | American odds |
| best_probability | NUMERIC | Implied probability |
| best_platform_id | TEXT | FK to platforms |
| platform_url | TEXT | Deep link to bet |
| all_odds | JSONB | All platforms' odds |

#### `arbitrage_opportunities`
Detected arbitrage opportunities. **Real-time enabled.**

| Column | Type | Description |
|--------|------|-------------|
| id | UUID | Primary key |
| event_id | UUID | FK to events |
| market_type | TEXT | moneyline, spread, total |
| margin | NUMERIC | Profit margin % |
| side1_* | Various | First side details |
| side2_* | Various | Second side details |
| is_active | BOOLEAN | Still available? |
| detected_at | TIMESTAMPTZ | When found |

### Row Level Security (RLS)

All tables have RLS enabled:

- **Public tables** (sports, platforms, events, odds, arbs): Read-only for all
- **User tables** (profiles, notification_settings): Users can only access their own data
- **Write access**: Only backend service key can write

---

## Backend Services

### Scheduler (`services/scheduler.py`)

Runs the scraper on a schedule using APScheduler.

```python
# Configuration
SCHEDULER_INTERVAL_HOURS = 8  # From .env

# Flow
1. Start scheduler
2. Run scan immediately on startup
3. Schedule future scans every N hours
4. On each scan:
   a. Fetch data from all sources
   b. Run best_lines.py logic
   c. Store results in database
   d. Send alerts for new opportunities
```

**Usage:**
```bash
python run_service.py              # Start scheduler
python run_service.py --once       # Run single scan
python run_service.py --test-alert # Test Discord webhook
```

### Alert Service (`services/alerts.py`)

Sends notifications via Discord webhooks.

```python
# Discord embed format
{
    "title": "Arbitrage Alert: 2.5% Edge",
    "description": "Lakers vs Celtics",
    "fields": [
        {"name": "Lakers", "value": "+150 on Kalshi"},
        {"name": "Celtics", "value": "-140 on DraftKings"}
    ],
    "color": 0x00FF00  # Green
}
```

**Future channels:**
- Email (SendGrid)
- SMS (Twilio)
- Push notifications

### Best Lines Finder (`best_lines.py`)

Core logic for comparing odds across platforms.

```python
# Flow
1. Fetch data from each source
2. Normalize team names (e.g., "Los Angeles Lakers" → "lakers")
3. Match games across platforms by normalized names
4. For each market (ML, spread, total):
   a. Find best odds from all platforms
   b. Calculate if arbitrage exists
5. Return structured data
```

**Team Name Normalization:**
```python
# sports_config.py
'lakers': ['los angeles lakers', 'los angeles l', 'la lakers', 'lakers', 'lal']
'clippers': ['los angeles clippers', 'los angeles c', 'la clippers', 'clippers', 'lac']
```

---

## Frontend Application

### Page Structure

| Route | Component | Auth Required | Description |
|-------|-----------|---------------|-------------|
| `/` | `page.tsx` | No | Landing page |
| `/login` | `(auth)/login/page.tsx` | No | Login form |
| `/signup` | `(auth)/signup/page.tsx` | No | Signup form |
| `/dashboard` | `(dashboard)/dashboard/page.tsx` | Yes | Main odds view |
| `/dashboard/notifications` | Future | Yes | Alert settings |
| `/dashboard/settings` | Future | Yes | User settings |

### Dashboard Design

```
┌─────────────────────────────────────────────────────────────┐
│  Sports Arbitrage          Dashboard  Notifications  Settings│
│                                                    user@email│
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  [NBA] [NFL] [MLB] [NHL] [UFC] [Soccer]    ← Sport tabs    │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Lakers @ Celtics                    Feb 15, 7:30 PM        │
│  ┌─────────────┬────────────┬────────────┬────────────┐    │
│  │   Team      │ Moneyline  │   Spread   │   Total    │    │
│  ├─────────────┼────────────┼────────────┼────────────┤    │
│  │   Lakers    │ -200 [DK]  │ -5.5 [FD]  │ O 233 [K]  │    │
│  │   Celtics   │ +180 [PM]  │ +5.5 [BM]  │ U 233 [PM] │    │
│  └─────────────┴────────────┴────────────┴────────────┘    │
│                                                             │
│  Warriors @ Suns                     Feb 15, 10:00 PM       │
│  ┌─────────────┬────────────┬────────────┬────────────┐    │
│  │   Team      │ Moneyline  │   Spread   │   Total    │    │
│  ├─────────────┼────────────┼────────────┼────────────┤    │
│  │   Warriors  │ +150 [K]   │ +4.5 [DK]  │ O 228 [FD] │    │
│  │   Suns      │ -160 [DK]  │ -4.5 [K]   │ U 228 [K]  │    │
│  └─────────────┴────────────┴────────────┴────────────┘    │
│                                                             │
└─────────────────────────────────────────────────────────────┘

Legend:
[DK] = DraftKings (green dot)
[FD] = FanDuel (blue dot)
[BM] = BetMGM (gold dot)
[K]  = Kalshi (teal dot)
[PM] = Polymarket (blue dot)

Each odds cell is clickable → opens platform's betting page
```

### Real-time Subscription

```typescript
// Dashboard subscribes to odds changes
useEffect(() => {
  const channel = supabase
    .channel('odds-changes')
    .on(
      'postgres_changes',
      { event: '*', schema: 'public', table: 'odds' },
      (payload) => {
        // Refetch events when odds change
        fetchEvents()
      }
    )
    .subscribe()

  return () => {
    supabase.removeChannel(channel)
  }
}, [activeSport])
```

---

## Real-time Updates

### How It Works

1. **Backend writes to Supabase** using service key
2. **Supabase detects change** in `odds` table
3. **Supabase broadcasts** via WebSocket to all subscribers
4. **Frontend receives** the change and updates UI

```
Backend                    Supabase                    Frontend(s)
   │                          │                            │
   │  INSERT/UPDATE odds      │                            │
   │─────────────────────────>│                            │
   │                          │                            │
   │                          │  WebSocket broadcast       │
   │                          │───────────────────────────>│
   │                          │                            │
   │                          │                            │  Update UI
   │                          │                            │
```

### Enabled Tables

```sql
-- In migration
alter publication supabase_realtime add table public.odds;
alter publication supabase_realtime add table public.events;
alter publication supabase_realtime add table public.arbitrage_opportunities;
```

---

## Authentication Flow

### Email/Password

```
1. User enters email/password on /signup
2. Supabase creates user in auth.users
3. Trigger creates profile in public.profiles
4. Supabase sends confirmation email
5. User clicks link → /auth/callback
6. Callback exchanges code for session
7. User redirected to /dashboard
```

### OAuth (Google/GitHub)

```
1. User clicks "Continue with Google"
2. Redirect to Google OAuth
3. Google redirects back to /auth/callback
4. Callback exchanges code for session
5. Trigger creates profile if new user
6. User redirected to /dashboard
```

### Session Management

- Sessions stored in HTTP-only cookies
- Middleware refreshes expired sessions
- Protected routes check `supabase.auth.getUser()`

---

## Data Flow

### Scraping Flow

```
┌──────────────────────────────────────────────────────────────────┐
│                         SCHEDULER                                │
│                      (every 8 hours)                             │
└───────────────────────────────┬──────────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────────┐
│                      FETCH RAW DATA                              │
│                                                                  │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐              │
│  │   Kalshi    │  │ Polymarket  │  │  Odds API   │              │
│  │             │  │             │  │             │              │
│  │  Moneyline  │  │  Moneyline  │  │  Moneyline  │              │
│  │  Spreads    │  │  Spreads    │  │  Spreads    │              │
│  │  Totals     │  │  Totals     │  │  Totals     │              │
│  └─────────────┘  └─────────────┘  └─────────────┘              │
│                                                                  │
└───────────────────────────────┬──────────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────────┐
│                    NORMALIZE & MATCH                             │
│                                                                  │
│  Raw: "Los Angeles Lakers"  →  Normalized: "lakers"              │
│  Raw: "LA Lakers"           →  Normalized: "lakers"              │
│  Raw: "LAL"                 →  Normalized: "lakers"              │
│                                                                  │
│  Match games across platforms by normalized team names           │
│                                                                  │
└───────────────────────────────┬──────────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────────┐
│                     FIND BEST LINES                              │
│                                                                  │
│  For each game, for each market:                                 │
│    - Compare odds from all platforms                             │
│    - Select best (highest) odds                                  │
│    - Check for arbitrage (sum of implied probs < 100%)           │
│                                                                  │
└───────────────────────────────┬──────────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────────┐
│                    WRITE TO DATABASE                             │
│                                                                  │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐              │
│  │   events    │  │    odds     │  │ arbitrage   │              │
│  │   table     │  │   table     │  │   table     │              │
│  └─────────────┘  └─────────────┘  └─────────────┘              │
│                          │                                       │
│                          ▼                                       │
│                   Supabase Realtime                              │
│                   broadcasts changes                             │
│                                                                  │
└───────────────────────────────┬──────────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────────┐
│                      SEND ALERTS                                 │
│                                                                  │
│  If new arbitrage opportunity with margin > threshold:           │
│    - Send Discord webhook                                        │
│    - (Future: email, SMS)                                        │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

---

## API Rate Limits & Costs

### The Odds API

| Plan | Credits/Month | Cost | Polling Frequency |
|------|---------------|------|-------------------|
| Free | 500 | $0 | ~5/day |
| Starter | 20,000 | $30 | Every 3 min |
| Pro | 100,000 | $100 | Every 30 sec |

**Current usage:** 3 credits per scan

### Kalshi API

- **Cost:** Free
- **Rate limit:** 100 requests/minute
- **No credit system**

### Polymarket API

- **Cost:** Free
- **Rate limit:** Generous (no documented limit)
- **No authentication required**

### Recommended Strategy

```
Peak hours (6pm - midnight):    Poll every 3 minutes
Off-peak hours (midnight - 6pm): Poll every 10 minutes
Overnight (2am - 10am):         Poll every 30 minutes

Estimated monthly usage: ~8,000-12,000 credits ($30 plan sufficient)
```

---

## Deployment Guide

### Supabase Setup

1. Create project at [supabase.com](https://supabase.com)
2. Go to SQL Editor
3. Run `supabase/migrations/001_initial_schema.sql`
4. Go to Authentication > Providers
   - Enable Email
   - (Optional) Enable Google, GitHub OAuth
5. Go to Settings > API
   - Copy `Project URL`
   - Copy `anon` key (public)
   - Copy `service_role` key (secret)

### Frontend Deployment (Vercel)

1. Push code to GitHub
2. Import project on [vercel.com](https://vercel.com)
3. Set environment variables:
   ```
   NEXT_PUBLIC_SUPABASE_URL=https://xxx.supabase.co
   NEXT_PUBLIC_SUPABASE_ANON_KEY=xxx
   ```
4. Deploy

### Backend Deployment (Railway)

1. Create project on [railway.app](https://railway.app)
2. Connect GitHub repo
3. Set environment variables:
   ```
   ODDS_API_KEY=xxx
   SUPABASE_URL=https://xxx.supabase.co
   SUPABASE_SERVICE_KEY=xxx
   DISCORD_WEBHOOK_URL=xxx
   SCHEDULER_INTERVAL_HOURS=8
   SPORTS_LIST=nba
   MIN_ARB_MARGIN=0.5
   ```
4. Set start command: `python run_service.py`
5. Deploy

---

## Development Roadmap

### Phase 1: Foundation ✅
- [x] Scrapers for Kalshi, Polymarket, Odds API
- [x] Team name normalization
- [x] Best lines finder
- [x] Arbitrage detection
- [x] SQLite local database
- [x] Discord alerts
- [x] APScheduler

### Phase 2: Web App ✅ (Structure)
- [x] Supabase schema design
- [x] Next.js project setup
- [x] Supabase auth integration
- [x] Dashboard UI structure
- [x] Real-time subscriptions
- [ ] Backend → Supabase writes (needs testing)
- [ ] Deploy to Vercel/Railway

### Phase 3: Polish (Pending)
- [ ] Platform logos
- [ ] Deep links to betting pages
- [ ] Mobile responsive design
- [ ] Error handling & loading states
- [ ] Notifications settings page
- [ ] User settings page

### Phase 4: Alerts (Pending)
- [ ] Email notifications (SendGrid)
- [ ] SMS notifications (Twilio)
- [ ] User-configurable thresholds
- [ ] Per-sport alert settings

### Phase 5: Advanced Features (Future)
- [ ] Historical odds charts
- [ ] Closing line value tracking
- [ ] Prop bet arbitrage
- [ ] Live/in-play odds
- [ ] Geolocation for market filtering
- [ ] Subscription tiers (Stripe)

---

## Completed vs Pending

### Completed ✅

| Component | Status | Notes |
|-----------|--------|-------|
| Kalshi scraper | ✅ | Working |
| Polymarket scraper | ✅ | Working |
| Odds API scraper | ✅ | Working |
| Team name normalization | ✅ | Fixed LA teams issue |
| Best lines logic | ✅ | Working |
| Arbitrage detection | ✅ | Working |
| Local SQLite DB | ✅ | For development |
| Discord alerts | ✅ | Working |
| APScheduler | ✅ | Set to 8 hours |
| Supabase schema | ✅ | Migration ready |
| Next.js structure | ✅ | Pages created |
| Auth pages | ✅ | Login/signup |
| Dashboard structure | ✅ | Basic layout |
| TypeScript types | ✅ | Database types |

### Pending 🔲

| Component | Status | Blocker |
|-----------|--------|---------|
| Node.js upgrade | 🔲 | Need v20+ for Next.js |
| npm install | 🔲 | Waiting for Node upgrade |
| Supabase project | 🔲 | Need to create |
| Run migration | 🔲 | Need Supabase project |
| Backend Supabase writes | 🔲 | Need to test |
| Frontend testing | 🔲 | Need npm install |
| Vercel deployment | 🔲 | Need working frontend |
| Railway deployment | 🔲 | Need Supabase creds |
| Platform logos | 🔲 | Design work |
| Mobile responsive | 🔲 | CSS work |
| Email/SMS alerts | 🔲 | Phase 4 |

---

## Quick Reference

### Environment Variables

**Backend (.env):**
```bash
ODDS_API_KEY=xxx
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_SERVICE_KEY=xxx
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/xxx
SCHEDULER_INTERVAL_HOURS=8
SPORTS_LIST=nba
MIN_ARB_MARGIN=0.5
```

**Frontend (.env.local):**
```bash
NEXT_PUBLIC_SUPABASE_URL=https://xxx.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=xxx
```

### Common Commands

```bash
# Backend
python run_service.py              # Start scheduler
python run_service.py --once       # Single scan
python run_service.py --test-alert # Test Discord
python best_lines.py -s nba        # Manual test

# Frontend
cd frontend
npm install                        # Install deps
npm run dev                        # Dev server
npm run build                      # Production build
```

### Key Files

| File | Purpose |
|------|---------|
| `best_lines.py` | Core odds comparison |
| `sports_config.py` | Team aliases |
| `services/scheduler.py` | Job runner |
| `services/alerts.py` | Discord webhooks |
| `supabase/migrations/001_*.sql` | DB schema |
| `frontend/src/app/(dashboard)/dashboard/page.tsx` | Main UI |
