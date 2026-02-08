# Sports Arbitrage Platform - TODO List

Last Updated: 2026-02-02

## Legend
- [ ] Not started
- [x] Completed
- [~] In progress
- [!] Blocked

---

## Phase 1: Foundation (COMPLETE)

- [x] Kalshi scraper
- [x] Polymarket scraper
- [x] Odds API scraper
- [x] Team name normalization
- [x] Best lines finder
- [x] Arbitrage detection
- [x] Local SQLite database
- [x] Discord alert service
- [x] APScheduler (8-hour intervals)
- [x] Setup verification script (`setup.py`)
- [x] Fix LA teams name matching issue

---

## Phase 2: Infrastructure Setup

### Supabase (Required for Production)
- [ ] Create Supabase project at https://supabase.com
- [ ] Run database migration (`supabase/migrations/001_initial_schema.sql`)
- [ ] Enable Google OAuth provider (optional)
- [ ] Enable GitHub OAuth provider (optional)
- [ ] Add environment variables to `.env`:
  - [ ] `SUPABASE_URL`
  - [ ] `SUPABASE_SERVICE_KEY`
- [ ] Test backend → Supabase writes
- [ ] Verify real-time subscriptions work

### Node.js & Frontend
- [ ] Upgrade Node.js to v20+ (https://nodejs.org)
- [ ] Run `cd frontend && npm install`
- [ ] Run `npm run dev` and verify it starts
- [ ] Test login/signup flow
- [ ] Test dashboard loads

### Discord Alerts (Optional)
- [ ] Create Discord server (or use existing)
- [ ] Create webhook (Server Settings → Integrations → Webhooks)
- [ ] Add `DISCORD_WEBHOOK_URL` to `.env`
- [ ] Test with `python run_service.py --test-alert`

---

## Phase 3: Frontend Polish

### UI Components
- [ ] Add platform logos (DraftKings, FanDuel, etc.)
- [ ] Style odds cells with platform colors
- [ ] Add loading skeletons
- [ ] Add error states
- [ ] Mobile responsive design
- [ ] Dark/light mode toggle

### Dashboard Features
- [ ] Clickable odds → open platform betting page
- [ ] Show game start times
- [ ] Filter by date (today, tomorrow, this week)
- [ ] Sort options (by time, by sport, by margin)
- [ ] Highlight arbitrage opportunities
- [ ] Show "last updated" timestamp

### Additional Pages
- [ ] `/dashboard/notifications` - Alert settings page
  - [ ] Discord webhook configuration
  - [ ] Email preferences
  - [ ] Minimum margin threshold slider
  - [ ] Per-sport toggles
- [ ] `/dashboard/settings` - User settings page
  - [ ] Profile information
  - [ ] Location/region settings
  - [ ] Show/hide unavailable markets toggle
- [ ] `/dashboard/arbitrage` - Dedicated arbitrage view
  - [ ] List all current opportunities
  - [ ] Calculator for bet sizing
  - [ ] Historical arbitrage log

---

## Phase 4: Notifications System

### Discord
- [x] Basic webhook alerts
- [ ] Rich embeds with all details
- [ ] Configurable per user

### Email
- [ ] Set up SendGrid account
- [ ] Add `SENDGRID_API_KEY` to config
- [ ] Create email templates
- [ ] Implement email service
- [ ] User email verification
- [ ] Unsubscribe links

### SMS (Future)
- [ ] Set up Twilio account
- [ ] Add Twilio credentials to config
- [ ] Implement SMS service
- [ ] Phone number verification

### Push Notifications (Future)
- [ ] Research web push options
- [ ] Implement service worker
- [ ] Add push subscription UI

---

## Phase 5: Deployment

### Backend (Railway)
- [ ] Create Railway account
- [ ] Create new project
- [ ] Connect GitHub repository
- [ ] Set environment variables
- [ ] Configure start command: `python run_service.py`
- [ ] Deploy and verify logs
- [ ] Set up health check endpoint

### Frontend (Vercel)
- [ ] Create Vercel account
- [ ] Import GitHub repository
- [ ] Set environment variables
- [ ] Deploy
- [ ] Configure custom domain (optional)

### Monitoring
- [ ] Set up error tracking (Sentry)
- [ ] Set up uptime monitoring
- [ ] Create status page (optional)

---

## Phase 6: Advanced Features (Future)

### Data & Analytics
- [ ] Historical odds storage
- [ ] Line movement charts
- [ ] Closing line value tracking
- [ ] Platform comparison analytics
- [ ] Personal bet tracking

### Additional Markets
- [ ] Player props arbitrage
- [ ] Live/in-play odds
- [ ] Futures markets
- [ ] Additional sports (soccer leagues, etc.)

### User Features
- [ ] Geolocation for market filtering
- [ ] Favorite teams/events
- [ ] Custom alerts (specific teams, matchups)
- [ ] Bet calculator/Kelly criterion
- [ ] Bankroll management tools

### Monetization (Future)
- [ ] Stripe integration
- [ ] Subscription tiers
- [ ] Free vs Pro features
- [ ] Affiliate links to sportsbooks

---

## Bug Fixes & Tech Debt

### Known Issues
- [ ] Some Polymarket odds show +10000/-10000 (data quality issue)
- [ ] Game start times not being fetched (using placeholder)
- [ ] Need better event matching between sources

### Code Improvements
- [ ] Add comprehensive error handling
- [ ] Add logging throughout
- [ ] Add unit tests for scrapers
- [ ] Add integration tests
- [ ] Type hints for all functions
- [ ] API rate limit handling improvements

### Documentation
- [x] Technical documentation (`docs/DOCUMENTATION.md`)
- [x] Session notes (`lastclaudeprompt.txt`)
- [x] README with quick start
- [ ] API documentation (when API is added)
- [ ] Contributing guide
- [ ] Deployment runbook

---

## Quick Reference

### Commands
```bash
# Check environment setup
python setup.py

# Run single scan (uses 3 API credits)
python run_service.py --once

# Start scheduler (runs every 8 hours)
python run_service.py

# Test Discord webhook
python run_service.py --test-alert

# Initialize database
python run_service.py --init-db

# Frontend development (need Node 20+)
cd frontend && npm install && npm run dev
```

### Environment Variables Needed
```bash
# Required
ODDS_API_KEY=xxx

# For Production
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_SERVICE_KEY=xxx

# For Alerts
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/xxx

# Optional
SCHEDULER_INTERVAL_HOURS=8
MIN_ARB_MARGIN=0.5
SPORTS_LIST=nba
```

### Key Files
| File | Purpose |
|------|---------|
| `run_service.py` | Backend entry point |
| `setup.py` | Environment verification |
| `best_lines.py` | Core odds logic |
| `services/scheduler.py` | Job scheduling |
| `services/alerts.py` | Discord notifications |
| `supabase/migrations/001_*.sql` | Database schema |
| `frontend/src/app/(dashboard)/dashboard/page.tsx` | Main UI |
| `docs/DOCUMENTATION.md` | Full documentation |

---

## Progress Tracking

### This Week's Focus
1. [ ] Set up Supabase project
2. [ ] Upgrade Node.js
3. [ ] Get frontend running locally
4. [ ] Test full flow: scrape → store → display

### Blockers
- Node.js v16 installed, need v20+ for Next.js 14

### Notes
- API credits: 482 remaining (resets monthly)
- Scheduler set to 8 hours to conserve credits during development
- Can increase to every 3-5 min once in production ($30/mo plan)
