export type ServiceType = 'routine' | 'repair' | 'inspection' | 'emergency'

export interface MaintenanceLog {
  id: string
  vehicle_id: string
  vehicle_name?: string
  vehicle_plate?: string
  service_type: ServiceType
  description: string
  cost: number | null
  service_date: string
  odometer_at_service: number | null
  performed_by: string | null
  next_service_date: string | null
  created_at: string
}

export interface MaintenanceCreate {
  vehicle_id: string
  service_type: ServiceType
  description: string
  cost?: number
  service_date: string
  odometer_at_service?: number
  performed_by?: string
  next_service_date?: string
}

export interface MaintenanceListResponse {
  logs: MaintenanceLog[]
  total: number
}
