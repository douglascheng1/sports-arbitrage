import { type ClassValue, clsx } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

// Format American odds with + or - prefix
export function formatOdds(odds: number): string {
  if (odds > 0) return `+${odds}`
  return odds.toString()
}

// Convert American odds to implied probability
export function oddsToProb(odds: number): number {
  if (odds > 0) {
    return 100 / (odds + 100)
  } else {
    return Math.abs(odds) / (Math.abs(odds) + 100)
  }
}

// Format probability as percentage
export function formatProb(prob: number): string {
  return `${(prob * 100).toFixed(1)}%`
}

// Format date for display
export function formatGameTime(dateStr: string): string {
  const date = new Date(dateStr)
  return date.toLocaleDateString('en-US', {
    weekday: 'short',
    month: 'short',
    day: 'numeric',
    hour: 'numeric',
    minute: '2-digit',
  })
}

// Get platform color for styling
export function getPlatformColor(platformId: string): string {
  const colors: Record<string, string> = {
    draftkings: '#53d337',
    fanduel: '#1493ff',
    betmgm: '#c4a961',
    caesars: '#0a2240',
    pointsbet: '#e44134',
    kalshi: '#00d4aa',
    polymarket: '#0052ff',
  }
  return colors[platformId] || '#6b7280'
}
