// Database types for Supabase
// These match the schema in supabase/migrations/001_initial_schema.sql

export type Json =
  | string
  | number
  | boolean
  | null
  | { [key: string]: Json | undefined }
  | Json[]

export interface Database {
  public: {
    Tables: {
      profiles: {
        Row: {
          id: string
          email: string | null
          username: string | null
          avatar_url: string | null
          location_country: string | null
          location_region: string | null
          show_unavailable_markets: boolean
          created_at: string
          updated_at: string
        }
        Insert: {
          id: string
          email?: string | null
          username?: string | null
          avatar_url?: string | null
          location_country?: string | null
          location_region?: string | null
          show_unavailable_markets?: boolean
          created_at?: string
          updated_at?: string
        }
        Update: {
          id?: string
          email?: string | null
          username?: string | null
          avatar_url?: string | null
          location_country?: string | null
          location_region?: string | null
          show_unavailable_markets?: boolean
          created_at?: string
          updated_at?: string
        }
      }
      sports: {
        Row: {
          id: string
          name: string
          active: boolean
          display_order: number
        }
        Insert: {
          id: string
          name: string
          active?: boolean
          display_order?: number
        }
        Update: {
          id?: string
          name?: string
          active?: boolean
          display_order?: number
        }
      }
      platforms: {
        Row: {
          id: string
          name: string
          type: 'sportsbook' | 'prediction_market'
          logo_url: string | null
          base_url: string | null
          available_regions: string[] | null
          active: boolean
        }
        Insert: {
          id: string
          name: string
          type: 'sportsbook' | 'prediction_market'
          logo_url?: string | null
          base_url?: string | null
          available_regions?: string[] | null
          active?: boolean
        }
        Update: {
          id?: string
          name?: string
          type?: 'sportsbook' | 'prediction_market'
          logo_url?: string | null
          base_url?: string | null
          available_regions?: string[] | null
          active?: boolean
        }
      }
      events: {
        Row: {
          id: string
          sport_id: string
          home_team: string
          away_team: string
          home_team_normalized: string
          away_team_normalized: string
          start_time: string
          status: 'upcoming' | 'live' | 'finished' | 'cancelled'
          external_ids: Json
          created_at: string
          updated_at: string
        }
        Insert: {
          id?: string
          sport_id: string
          home_team: string
          away_team: string
          home_team_normalized: string
          away_team_normalized: string
          start_time: string
          status?: 'upcoming' | 'live' | 'finished' | 'cancelled'
          external_ids?: Json
          created_at?: string
          updated_at?: string
        }
        Update: {
          id?: string
          sport_id?: string
          home_team?: string
          away_team?: string
          home_team_normalized?: string
          away_team_normalized?: string
          start_time?: string
          status?: 'upcoming' | 'live' | 'finished' | 'cancelled'
          external_ids?: Json
          created_at?: string
          updated_at?: string
        }
      }
      odds: {
        Row: {
          id: string
          event_id: string
          market_type: 'moneyline' | 'spread' | 'total'
          selection: string
          line: number | null
          best_price: number
          best_probability: number | null
          best_platform_id: string | null
          platform_url: string | null
          all_odds: Json
          updated_at: string
        }
        Insert: {
          id?: string
          event_id: string
          market_type: 'moneyline' | 'spread' | 'total'
          selection: string
          line?: number | null
          best_price: number
          best_probability?: number | null
          best_platform_id?: string | null
          platform_url?: string | null
          all_odds?: Json
          updated_at?: string
        }
        Update: {
          id?: string
          event_id?: string
          market_type?: 'moneyline' | 'spread' | 'total'
          selection?: string
          line?: number | null
          best_price?: number
          best_probability?: number | null
          best_platform_id?: string | null
          platform_url?: string | null
          all_odds?: Json
          updated_at?: string
        }
      }
      arbitrage_opportunities: {
        Row: {
          id: string
          event_id: string
          market_type: string
          margin: number
          side1_selection: string
          side1_price: number
          side1_platform_id: string | null
          side2_selection: string
          side2_price: number
          side2_platform_id: string | null
          is_active: boolean
          detected_at: string
          resolved_at: string | null
        }
        Insert: {
          id?: string
          event_id: string
          market_type: string
          margin: number
          side1_selection: string
          side1_price: number
          side1_platform_id?: string | null
          side2_selection: string
          side2_price: number
          side2_platform_id?: string | null
          is_active?: boolean
          detected_at?: string
          resolved_at?: string | null
        }
        Update: {
          id?: string
          event_id?: string
          market_type?: string
          margin?: number
          side1_selection?: string
          side1_price?: number
          side1_platform_id?: string | null
          side2_selection?: string
          side2_price?: number
          side2_platform_id?: string | null
          is_active?: boolean
          detected_at?: string
          resolved_at?: string | null
        }
      }
    }
    Views: {
      [_ in never]: never
    }
    Functions: {
      [_ in never]: never
    }
    Enums: {
      [_ in never]: never
    }
  }
}

// Helper types
export type Event = Database['public']['Tables']['events']['Row']
export type Odds = Database['public']['Tables']['odds']['Row']
export type Platform = Database['public']['Tables']['platforms']['Row']
export type Sport = Database['public']['Tables']['sports']['Row']
export type Profile = Database['public']['Tables']['profiles']['Row']
export type ArbitrageOpportunity = Database['public']['Tables']['arbitrage_opportunities']['Row']
