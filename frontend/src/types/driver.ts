export type LicenseCategory = 'A' | 'B' | 'C' | 'D' | 'E'
export type DriverStatus = 'on_duty' | 'off_duty' | 'on_trip' | 'suspended'

export interface Driver {
  id: string
  full_name: string
  license_number: string
  license_category: LicenseCategory
  license_expiry_date: string
  phone: string | null
  email: string | null
  status: DriverStatus
  safety_score: number
  total_trips: number
  completed_trips: number
  created_at: string
  updated_at: string
}

export interface DriverCreate {
  full_name: string
  license_number: string
  license_category: LicenseCategory
  license_expiry_date: string
  phone?: string
  email?: string
}

export interface DriverUpdate {
  full_name?: string
  license_category?: LicenseCategory
  license_expiry_date?: string
  phone?: string
  email?: string
  status?: DriverStatus
  safety_score?: number
}

export interface DriverListResponse {
  drivers: Driver[]
  total: number
}

export interface DriverPerformance {
  driver: Driver
  completion_rate: number
  recent_trips: Trip[]
}

import type { Trip } from './trip'
