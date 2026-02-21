export type VehicleType = 'truck' | 'van' | 'trailer' | 'bike' | 'car'
export type VehicleStatus = 'available' | 'on_trip' | 'in_shop' | 'out_of_service'

export interface Vehicle {
  id: string
  name: string
  license_plate: string
  vehicle_type: VehicleType
  max_capacity_kg: number
  odometer_km: number
  status: VehicleStatus
  region: string | null
  purchase_date: string | null
  purchase_cost: number | null
  created_at: string
  updated_at: string
}

export interface VehicleCreate {
  name: string
  license_plate: string
  vehicle_type: VehicleType
  max_capacity_kg: number
  odometer_km?: number
  region?: string
  purchase_date?: string
  purchase_cost?: number
}

export interface VehicleUpdate {
  name?: string
  vehicle_type?: VehicleType
  max_capacity_kg?: number
  odometer_km?: number
  region?: string
  purchase_date?: string
  purchase_cost?: number
}

export interface VehicleListResponse {
  vehicles: Vehicle[]
  total: number
}
