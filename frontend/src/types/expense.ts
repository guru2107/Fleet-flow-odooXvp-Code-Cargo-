export type ExpenseType = 'fuel' | 'toll' | 'parking' | 'other'

export interface Expense {
  id: string
  vehicle_id: string
  trip_id: string | null
  vehicle_name?: string
  vehicle_plate?: string
  expense_type: ExpenseType
  amount: number
  fuel_liters: number | null
  odometer_reading: number | null
  expense_date: string
  notes: string | null
  created_at: string
}

export interface ExpenseCreate {
  vehicle_id: string
  trip_id?: string
  expense_type: ExpenseType
  amount: number
  fuel_liters?: number
  odometer_reading?: number
  expense_date: string
  notes?: string
}

export interface ExpenseListResponse {
  expenses: Expense[]
  total: number
}

export interface VehicleCostSummary {
  vehicle_id: string
  vehicle_name: string
  vehicle_plate: string
  total_fuel_cost: number
  total_fuel_liters: number
  total_maintenance_cost: number
  total_other_costs: number
  total_operational_cost: number
  total_distance_km: number
  fuel_efficiency_kmpl: number | null
  cost_per_km: number | null
}
