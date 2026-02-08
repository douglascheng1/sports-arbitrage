'use client'

import { useEffect, useState } from 'react'
import { createClient } from '@/lib/supabase/client'
import { Event, Odds, Platform, Sport } from '@/lib/database.types'
import { formatOdds, formatGameTime, getPlatformColor } from '@/lib/utils'

type EventWithOdds = Event & {
  odds: Odds[]
}

export default function DashboardPage() {
  const [sports, setSports] = useState<Sport[]>([])
  const [platforms, setPlatforms] = useState<Platform[]>([])
  const [events, setEvents] = useState<EventWithOdds[]>([])
  const [activeSport, setActiveSport] = useState('nba')
  const [loading, setLoading] = useState(true)
  const supabase = createClient()

  // Fetch initial data
  useEffect(() => {
    async function fetchData() {
      setLoading(true)

      // Fetch sports
      const { data: sportsData } = await supabase
        .from('sports')
        .select('*')
        .eq('active', true)
        .order('display_order')

      if (sportsData) setSports(sportsData)

      // Fetch platforms
      const { data: platformsData } = await supabase
        .from('platforms')
        .select('*')
        .eq('active', true)

      if (platformsData) setPlatforms(platformsData)

      setLoading(false)
    }

    fetchData()
  }, [])

  // Fetch events when sport changes
  useEffect(() => {
    async function fetchEvents() {
      setLoading(true)

      const { data: eventsData } = await supabase
        .from('events')
        .select(`
          *,
          odds (*)
        `)
        .eq('sport_id', activeSport)
        .eq('status', 'upcoming')
        .order('start_time')

      if (eventsData) setEvents(eventsData as EventWithOdds[])
      setLoading(false)
    }

    fetchEvents()

    // Subscribe to real-time updates
    const channel = supabase
      .channel('odds-changes')
      .on(
        'postgres_changes',
        {
          event: '*',
          schema: 'public',
          table: 'odds',
        },
        (payload) => {
          console.log('Odds updated:', payload)
          // Refetch events on any odds change
          fetchEvents()
        }
      )
      .subscribe()

    return () => {
      supabase.removeChannel(channel)
    }
  }, [activeSport])

  const getPlatform = (id: string | null) => platforms.find(p => p.id === id)

  // Group odds by market type for an event
  const getOddsByType = (odds: Odds[], type: 'moneyline' | 'spread' | 'total') => {
    return odds.filter(o => o.market_type === type)
  }

  return (
    <div>
      {/* Sport Tabs */}
      <div className="flex gap-2 mb-8 overflow-x-auto pb-2">
        {sports.map((sport) => (
          <button
            key={sport.id}
            onClick={() => setActiveSport(sport.id)}
            className={`px-4 py-2 rounded-md text-sm font-medium whitespace-nowrap transition-colors ${
              activeSport === sport.id
                ? 'bg-primary text-primary-foreground'
                : 'bg-secondary text-secondary-foreground hover:bg-secondary/80'
            }`}
          >
            {sport.name}
          </button>
        ))}
      </div>

      {/* Events Grid */}
      {loading ? (
        <div className="text-center py-12 text-muted-foreground">
          Loading odds...
        </div>
      ) : events.length === 0 ? (
        <div className="text-center py-12">
          <p className="text-muted-foreground mb-2">No upcoming events found</p>
          <p className="text-sm text-muted-foreground">
            Events will appear here when the scraper runs
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          {events.map((event) => {
            const moneylineOdds = getOddsByType(event.odds, 'moneyline')
            const spreadOdds = getOddsByType(event.odds, 'spread')
            const totalOdds = getOddsByType(event.odds, 'total')

            const homeML = moneylineOdds.find(o => o.selection === 'home')
            const awayML = moneylineOdds.find(o => o.selection === 'away')
            const homeSpread = spreadOdds.find(o => o.selection === 'home')
            const awaySpread = spreadOdds.find(o => o.selection === 'away')
            const over = totalOdds.find(o => o.selection === 'over')
            const under = totalOdds.find(o => o.selection === 'under')

            return (
              <div key={event.id} className="border rounded-lg overflow-hidden">
                {/* Event Header */}
                <div className="px-4 py-3 bg-secondary/50 border-b">
                  <div className="flex justify-between items-center">
                    <span className="font-medium">
                      {event.away_team} @ {event.home_team}
                    </span>
                    <span className="text-sm text-muted-foreground">
                      {formatGameTime(event.start_time)}
                    </span>
                  </div>
                </div>

                {/* Odds Table */}
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead>
                      <tr className="text-xs text-muted-foreground border-b">
                        <th className="px-4 py-2 text-left w-1/4">Team</th>
                        <th className="px-4 py-2 text-center">Moneyline</th>
                        <th className="px-4 py-2 text-center">Spread</th>
                        <th className="px-4 py-2 text-center">Total</th>
                      </tr>
                    </thead>
                    <tbody>
                      {/* Away Team Row */}
                      <tr className="border-b">
                        <td className="px-4 py-3 font-medium">{event.away_team}</td>
                        <td className="px-4 py-3 text-center">
                          <OddsCell odds={awayML} platform={getPlatform(awayML?.best_platform_id ?? null)} />
                        </td>
                        <td className="px-4 py-3 text-center">
                          <OddsCell
                            odds={awaySpread}
                            platform={getPlatform(awaySpread?.best_platform_id ?? null)}
                            showLine
                          />
                        </td>
                        <td className="px-4 py-3 text-center">
                          <OddsCell
                            odds={over}
                            platform={getPlatform(over?.best_platform_id ?? null)}
                            prefix="O"
                            showLine
                          />
                        </td>
                      </tr>
                      {/* Home Team Row */}
                      <tr>
                        <td className="px-4 py-3 font-medium">{event.home_team}</td>
                        <td className="px-4 py-3 text-center">
                          <OddsCell odds={homeML} platform={getPlatform(homeML?.best_platform_id ?? null)} />
                        </td>
                        <td className="px-4 py-3 text-center">
                          <OddsCell
                            odds={homeSpread}
                            platform={getPlatform(homeSpread?.best_platform_id ?? null)}
                            showLine
                          />
                        </td>
                        <td className="px-4 py-3 text-center">
                          <OddsCell
                            odds={under}
                            platform={getPlatform(under?.best_platform_id ?? null)}
                            prefix="U"
                            showLine
                          />
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}

// Odds Cell Component
function OddsCell({
  odds,
  platform,
  showLine = false,
  prefix = ''
}: {
  odds?: Odds
  platform?: Platform
  showLine?: boolean
  prefix?: string
}) {
  if (!odds) {
    return <span className="text-muted-foreground">-</span>
  }

  const displayLine = showLine && odds.line ? `${prefix}${odds.line > 0 ? '+' : ''}${odds.line}` : ''
  const displayOdds = formatOdds(odds.best_price)

  return (
    <a
      href={odds.platform_url || '#'}
      target="_blank"
      rel="noopener noreferrer"
      className="inline-flex items-center gap-2 px-3 py-1 rounded-md bg-secondary hover:bg-secondary/80 transition-colors"
      title={`Open on ${platform?.name || 'platform'}`}
    >
      <span className="font-mono text-sm">
        {displayLine && <span className="text-muted-foreground mr-1">{displayLine}</span>}
        <span className={odds.best_price > 0 ? 'text-green-500' : ''}>
          {displayOdds}
        </span>
      </span>
      {platform && (
        <span
          className="w-2 h-2 rounded-full"
          style={{ backgroundColor: getPlatformColor(platform.id) }}
          title={platform.name}
        />
      )}
    </a>
  )
}
