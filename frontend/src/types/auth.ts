export type UserRole = 'fleet_manager' | 'dispatcher' | 'safety_officer' | 'financial_analyst'

export interface User {
  id: string
  email: string
  full_name: string
  role: UserRole
  is_active: boolean
  created_at: string
}

export interface LoginCredentials {
  email: string
  password: string
}

export interface RegisterData {
  email: string
  password: string
  full_name: string
  role: UserRole
}

export interface AuthResponse {
  access_token: string
  token_type: string
  user: User
}
