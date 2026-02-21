export const VEHICLE_STATUS = {
  AVAILABLE: 'available',
  ON_TRIP: 'on_trip',
  IN_SHOP: 'in_shop',
  OUT_OF_SERVICE: 'out_of_service',
} as const

export const VEHICLE_STATUS_LABELS: Record<string, string> = {
  available: 'Available',
  on_trip: 'On Trip',
  in_shop: 'In Shop',
  out_of_service: 'Out of Service',
}

export const VEHICLE_STATUS_COLORS: Record<string, string> = {
  available: 'bg-green-100 text-green-800',
  on_trip: 'bg-blue-100 text-blue-800',
  in_shop: 'bg-yellow-100 text-yellow-800',
  out_of_service: 'bg-red-100 text-red-800',
}

export const DRIVER_STATUS = {
  ON_DUTY: 'on_duty',
  OFF_DUTY: 'off_duty',
  ON_TRIP: 'on_trip',
  SUSPENDED: 'suspended',
} as const

export const DRIVER_STATUS_LABELS: Record<string, string> = {
  on_duty: 'On Duty',
  off_duty: 'Off Duty',
  on_trip: 'On Trip',
  suspended: 'Suspended',
}

export const DRIVER_STATUS_COLORS: Record<string, string> = {
  on_duty: 'bg-green-100 text-green-800',
  off_duty: 'bg-gray-100 text-gray-800',
  on_trip: 'bg-blue-100 text-blue-800',
  suspended: 'bg-red-100 text-red-800',
}

export const TRIP_STATUS = {
  DRAFT: 'draft',
  DISPATCHED: 'dispatched',
  IN_PROGRESS: 'in_progress',
  COMPLETED: 'completed',
  CANCELLED: 'cancelled',
} as const

export const TRIP_STATUS_LABELS: Record<string, string> = {
  draft: 'Draft',
  dispatched: 'Dispatched',
  in_progress: 'In Progress',
  completed: 'Completed',
  cancelled: 'Cancelled',
}

export const TRIP_STATUS_COLORS: Record<string, string> = {
  draft: 'bg-gray-100 text-gray-800',
  dispatched: 'bg-blue-100 text-blue-800',
  in_progress: 'bg-purple-100 text-purple-800',
  completed: 'bg-green-100 text-green-800',
  cancelled: 'bg-red-100 text-red-800',
}

export const VEHICLE_TYPES = [
  { value: 'truck', label: 'Truck' },
  { value: 'van', label: 'Van' },
  { value: 'trailer', label: 'Trailer' },
  { value: 'bike', label: 'Bike' },
  { value: 'car', label: 'Car' },
]

export const LICENSE_CATEGORIES = [
  { value: 'A', label: 'A - Motorcycles' },
  { value: 'B', label: 'B - Light Vehicles' },
  { value: 'C', label: 'C - Heavy Vehicles' },
  { value: 'D', label: 'D - Buses' },
  { value: 'E', label: 'E - Trailers' },
]

export const SERVICE_TYPES = [
  { value: 'routine', label: 'Routine Maintenance' },
  { value: 'repair', label: 'Repair' },
  { value: 'inspection', label: 'Inspection' },
  { value: 'emergency', label: 'Emergency' },
]

export const EXPENSE_TYPES = [
  { value: 'fuel', label: 'Fuel' },
  { value: 'toll', label: 'Toll' },
  { value: 'parking', label: 'Parking' },
  { value: 'other', label: 'Other' },
]
