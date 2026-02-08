import Link from 'next/link'

export default function Home() {
  return (
    <main className="min-h-screen bg-gradient-to-b from-background to-secondary">
      <div className="container mx-auto px-4 py-16">
        {/* Header */}
        <nav className="flex justify-between items-center mb-16">
          <h1 className="text-2xl font-bold">Sports Arbitrage</h1>
          <div className="space-x-4">
            <Link
              href="/login"
              className="px-4 py-2 text-sm font-medium hover:text-primary/80"
            >
              Log in
            </Link>
            <Link
              href="/signup"
              className="px-4 py-2 text-sm font-medium bg-primary text-primary-foreground rounded-md hover:bg-primary/90"
            >
              Sign up
            </Link>
          </div>
        </nav>

        {/* Hero */}
        <div className="text-center max-w-3xl mx-auto mb-16">
          <h2 className="text-5xl font-bold mb-6">
            Find the Best Odds
            <span className="text-primary/60"> Instantly</span>
          </h2>
          <p className="text-xl text-muted-foreground mb-8">
            Compare odds across DraftKings, FanDuel, BetMGM, Kalshi, Polymarket,
            and more. Get real-time alerts when arbitrage opportunities appear.
          </p>
          <Link
            href="/signup"
            className="inline-block px-8 py-4 text-lg font-medium bg-primary text-primary-foreground rounded-md hover:bg-primary/90"
          >
            Get Started Free
          </Link>
        </div>

        {/* Features */}
        <div className="grid md:grid-cols-3 gap-8 max-w-5xl mx-auto">
          <div className="p-6 rounded-lg bg-card border">
            <div className="w-12 h-12 rounded-full bg-primary/10 flex items-center justify-center mb-4">
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
              </svg>
            </div>
            <h3 className="text-lg font-semibold mb-2">Best Lines</h3>
            <p className="text-muted-foreground">
              Instantly see which platform has the best odds for every market.
            </p>
          </div>

          <div className="p-6 rounded-lg bg-card border">
            <div className="w-12 h-12 rounded-full bg-primary/10 flex items-center justify-center mb-4">
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
              </svg>
            </div>
            <h3 className="text-lg font-semibold mb-2">Real-time Alerts</h3>
            <p className="text-muted-foreground">
              Get notified via Discord, email, or SMS when opportunities appear.
            </p>
          </div>

          <div className="p-6 rounded-lg bg-card border">
            <div className="w-12 h-12 rounded-full bg-primary/10 flex items-center justify-center mb-4">
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
              </svg>
            </div>
            <h3 className="text-lg font-semibold mb-2">Prediction Markets</h3>
            <p className="text-muted-foreground">
              Includes Kalshi and Polymarket - often better odds than sportsbooks.
            </p>
          </div>
        </div>

        {/* Sports */}
        <div className="mt-16 text-center">
          <p className="text-sm text-muted-foreground mb-4">Supported Sports</p>
          <div className="flex justify-center gap-8 text-2xl">
            <span title="NBA">🏀</span>
            <span title="NFL">🏈</span>
            <span title="MLB">⚾</span>
            <span title="NHL">🏒</span>
            <span title="UFC">🥊</span>
            <span title="Soccer">⚽</span>
          </div>
        </div>
      </div>
    </main>
  )
}
