-- Sports Arbitrage Database Schema
-- Run this in Supabase SQL Editor

-- Enable UUID extension
create extension if not exists "uuid-ossp";

-- ============================================================================
-- USERS & PROFILES
-- ============================================================================

-- User profiles (extends Supabase auth.users)
create table public.profiles (
    id uuid references auth.users on delete cascade primary key,
    email text,
    username text unique,
    avatar_url text,
    location_country text,
    location_region text,
    show_unavailable_markets boolean default true,
    created_at timestamp with time zone default timezone('utc'::text, now()) not null,
    updated_at timestamp with time zone default timezone('utc'::text, now()) not null
);

-- User notification preferences
create table public.notification_settings (
    id uuid default uuid_generate_v4() primary key,
    user_id uuid references public.profiles(id) on delete cascade not null,
    channel text not null check (channel in ('discord', 'email', 'sms', 'push')),
    endpoint text, -- webhook URL, email, phone number
    enabled boolean default true,
    min_margin_threshold numeric(5,2) default 0.5,
    sports text[] default array['nba'], -- which sports to notify for
    created_at timestamp with time zone default timezone('utc'::text, now()) not null,
    unique(user_id, channel)
);

-- ============================================================================
-- SPORTS & PLATFORMS
-- ============================================================================

-- Supported sports
create table public.sports (
    id text primary key, -- 'nba', 'nfl', etc.
    name text not null,
    active boolean default true,
    display_order integer default 0
);

-- Betting platforms (sportsbooks + prediction markets)
create table public.platforms (
    id text primary key, -- 'draftkings', 'kalshi', etc.
    name text not null,
    type text not null check (type in ('sportsbook', 'prediction_market')),
    logo_url text,
    base_url text,
    available_regions text[], -- US states/countries where legal
    active boolean default true
);

-- ============================================================================
-- EVENTS & ODDS
-- ============================================================================

-- Events (games/matches)
create table public.events (
    id uuid default uuid_generate_v4() primary key,
    sport_id text references public.sports(id) not null,
    home_team text not null,
    away_team text not null,
    home_team_normalized text not null, -- for matching across platforms
    away_team_normalized text not null,
    start_time timestamp with time zone not null,
    status text default 'upcoming' check (status in ('upcoming', 'live', 'finished', 'cancelled')),
    external_ids jsonb default '{}', -- {"kalshi": "...", "polymarket": "..."}
    created_at timestamp with time zone default timezone('utc'::text, now()) not null,
    updated_at timestamp with time zone default timezone('utc'::text, now()) not null
);

-- Current best odds (updated by scraper)
create table public.odds (
    id uuid default uuid_generate_v4() primary key,
    event_id uuid references public.events(id) on delete cascade not null,
    market_type text not null check (market_type in ('moneyline', 'spread', 'total')),
    selection text not null, -- 'home', 'away', 'over', 'under'
    line numeric(5,1), -- spread or total line (null for moneyline)
    best_price integer not null, -- American odds
    best_probability numeric(5,4), -- Implied probability
    best_platform_id text references public.platforms(id),
    platform_url text, -- Deep link to the market
    all_odds jsonb default '[]', -- Array of {platform, price, url}
    updated_at timestamp with time zone default timezone('utc'::text, now()) not null,
    unique(event_id, market_type, selection, line)
);

-- Arbitrage opportunities (detected by scraper)
create table public.arbitrage_opportunities (
    id uuid default uuid_generate_v4() primary key,
    event_id uuid references public.events(id) on delete cascade not null,
    market_type text not null,
    margin numeric(6,2) not null, -- Profit margin percentage
    side1_selection text not null,
    side1_price integer not null,
    side1_platform_id text references public.platforms(id),
    side2_selection text not null,
    side2_price integer not null,
    side2_platform_id text references public.platforms(id),
    is_active boolean default true,
    detected_at timestamp with time zone default timezone('utc'::text, now()) not null,
    resolved_at timestamp with time zone
);

-- ============================================================================
-- SCAN LOGS
-- ============================================================================

create table public.scan_logs (
    id uuid default uuid_generate_v4() primary key,
    started_at timestamp with time zone default timezone('utc'::text, now()) not null,
    completed_at timestamp with time zone,
    sports_scanned text[],
    events_updated integer default 0,
    opportunities_found integer default 0,
    alerts_sent integer default 0,
    api_credits_used integer default 0,
    error_message text
);

-- ============================================================================
-- INDEXES
-- ============================================================================

create index idx_events_sport_status on public.events(sport_id, status);
create index idx_events_start_time on public.events(start_time);
create index idx_odds_event_id on public.odds(event_id);
create index idx_odds_updated_at on public.odds(updated_at);
create index idx_arb_active on public.arbitrage_opportunities(is_active) where is_active = true;
create index idx_arb_margin on public.arbitrage_opportunities(margin desc);

-- ============================================================================
-- ROW LEVEL SECURITY
-- ============================================================================

alter table public.profiles enable row level security;
alter table public.notification_settings enable row level security;
alter table public.sports enable row level security;
alter table public.platforms enable row level security;
alter table public.events enable row level security;
alter table public.odds enable row level security;
alter table public.arbitrage_opportunities enable row level security;

-- Profiles: users can only see/edit their own profile
create policy "Users can view own profile" on public.profiles
    for select using (auth.uid() = id);
create policy "Users can update own profile" on public.profiles
    for update using (auth.uid() = id);

-- Notification settings: users can only manage their own
create policy "Users can view own notifications" on public.notification_settings
    for select using (auth.uid() = user_id);
create policy "Users can insert own notifications" on public.notification_settings
    for insert with check (auth.uid() = user_id);
create policy "Users can update own notifications" on public.notification_settings
    for update using (auth.uid() = user_id);
create policy "Users can delete own notifications" on public.notification_settings
    for delete using (auth.uid() = user_id);

-- Public read access for sports, platforms, events, odds (everyone can see)
create policy "Public read access" on public.sports for select using (true);
create policy "Public read access" on public.platforms for select using (true);
create policy "Public read access" on public.events for select using (true);
create policy "Public read access" on public.odds for select using (true);
create policy "Public read access" on public.arbitrage_opportunities for select using (true);

-- ============================================================================
-- FUNCTIONS & TRIGGERS
-- ============================================================================

-- Auto-update updated_at timestamp
create or replace function public.handle_updated_at()
returns trigger as $$
begin
    new.updated_at = timezone('utc'::text, now());
    return new;
end;
$$ language plpgsql;

create trigger on_profile_updated
    before update on public.profiles
    for each row execute function public.handle_updated_at();

create trigger on_event_updated
    before update on public.events
    for each row execute function public.handle_updated_at();

-- Auto-create profile on user signup
create or replace function public.handle_new_user()
returns trigger as $$
begin
    insert into public.profiles (id, email)
    values (new.id, new.email);
    return new;
end;
$$ language plpgsql security definer;

create trigger on_auth_user_created
    after insert on auth.users
    for each row execute function public.handle_new_user();

-- ============================================================================
-- SEED DATA
-- ============================================================================

-- Insert sports
insert into public.sports (id, name, display_order) values
    ('nba', 'NBA Basketball', 1),
    ('nfl', 'NFL Football', 2),
    ('mlb', 'MLB Baseball', 3),
    ('nhl', 'NHL Hockey', 4),
    ('ufc', 'UFC / MMA', 5),
    ('soccer', 'Soccer', 6);

-- Insert platforms
insert into public.platforms (id, name, type, available_regions) values
    ('draftkings', 'DraftKings', 'sportsbook', array['US-NJ', 'US-PA', 'US-CO', 'US-IL', 'US-IN', 'US-MI', 'US-VA', 'US-WV', 'US-TN', 'US-AZ', 'US-NY']),
    ('fanduel', 'FanDuel', 'sportsbook', array['US-NJ', 'US-PA', 'US-CO', 'US-IL', 'US-IN', 'US-MI', 'US-VA', 'US-WV', 'US-TN', 'US-AZ', 'US-NY']),
    ('betmgm', 'BetMGM', 'sportsbook', array['US-NJ', 'US-PA', 'US-CO', 'US-IL', 'US-IN', 'US-MI', 'US-VA', 'US-WV', 'US-TN', 'US-AZ', 'US-NY']),
    ('caesars', 'Caesars', 'sportsbook', array['US-NJ', 'US-PA', 'US-CO', 'US-IL', 'US-IN', 'US-MI', 'US-VA', 'US-WV', 'US-TN', 'US-AZ', 'US-NY']),
    ('pointsbet', 'PointsBet', 'sportsbook', array['US-NJ', 'US-PA', 'US-CO', 'US-IL', 'US-IN', 'US-MI']),
    ('kalshi', 'Kalshi', 'prediction_market', array['US']),
    ('polymarket', 'Polymarket', 'prediction_market', array['INTL']); -- Not available in US

-- Enable realtime for odds table (so frontend gets live updates)
alter publication supabase_realtime add table public.odds;
alter publication supabase_realtime add table public.events;
alter publication supabase_realtime add table public.arbitrage_opportunities;
