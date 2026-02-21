export type TripStatus = 'draft' | 'dispatched' | 'in_progress' | 'completed' | 'cancelled'

export interface Trip {
  id: string
  vehicle_id: string
  driver_id: string
  vehicle_name?: string
  vehicle_plate?: string
  driver_name?: string
  origin: string
  destination: string
  cargo_weight_kg: number
  cargo_description: string | null
  distance_km: number | null
  status: TripStatus
  scheduled_departure: string | null
  actual_departure: string | null
  actual_arrival: string | null
  start_odometer: number | null
  end_odometer: number | null
  created_at: string
  updated_at: string
}

export interface TripCreate {
  vehicle_id: string
  driver_id: string
  origin: string
  destination: string
  cargo_weight_kg: number
  cargo_description?: string
  scheduled_departure?: string
}

export interface TripUpdate {
  origin?: string
  destination?: string
  cargo_weight_kg?: number
  cargo_description?: string
  scheduled_departure?: string
}

export interface TripComplete {
  end_odometer: number
  distance_km?: number
  actual_arrival?: string
}

export interface TripListResponse {
  trips: Trip[]
  total: number
}
