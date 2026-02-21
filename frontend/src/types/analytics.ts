export interface DashboardKPIs {
  total_vehicles: number
  available_vehicles: number
  on_trip_vehicles: number
  in_shop_vehicles: number
  out_of_service_vehicles: number
  utilization_rate: number
  total_drivers: number
  available_drivers: number
  on_trip_drivers: number
  pending_trips: number
  active_trips: number
  completed_trips_today: number
  maintenance_alerts: number
  license_expiry_alerts: number
}

export interface Alert {
  type: string
  severity: 'high' | 'medium' | 'low'
  entity_id: string
  entity_name: string
  message: string
  date: string | null
}

export interface AlertsResponse {
  alerts: Alert[]
  total: number
}

export interface FuelEfficiency {
  vehicle_id: string
  vehicle_name: string
  vehicle_plate: string
  total_distance_km: number
  total_fuel_liters: number
  efficiency_kmpl: number | null
}

export interface VehicleROI {
  vehicle_id: string
  vehicle_name: string
  vehicle_plate: string
  purchase_cost: number | null
  total_revenue: number
  total_fuel_cost: number
  total_maintenance_cost: number
  total_expenses: number
  net_profit: number
  roi_percentage: number | null
}
