import { cn } from '@/lib/utils'
import {
  VEHICLE_STATUS_COLORS,
  VEHICLE_STATUS_LABELS,
  DRIVER_STATUS_COLORS,
  DRIVER_STATUS_LABELS,
  TRIP_STATUS_COLORS,
  TRIP_STATUS_LABELS,
} from '@/constants'

interface StatusBadgeProps {
  status: string
  type: 'vehicle' | 'driver' | 'trip'
  className?: string
}

export function StatusBadge({ status, type, className }: StatusBadgeProps) {
  const getColorClass = () => {
    switch (type) {
      case 'vehicle':
        return VEHICLE_STATUS_COLORS[status] || 'bg-gray-100 text-gray-800'
      case 'driver':
        return DRIVER_STATUS_COLORS[status] || 'bg-gray-100 text-gray-800'
      case 'trip':
        return TRIP_STATUS_COLORS[status] || 'bg-gray-100 text-gray-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  const getLabel = () => {
    switch (type) {
      case 'vehicle':
        return VEHICLE_STATUS_LABELS[status] || status
      case 'driver':
        return DRIVER_STATUS_LABELS[status] || status
      case 'trip':
        return TRIP_STATUS_LABELS[status] || status
      default:
        return status
    }
  }

  return (
    <span
      className={cn(
        'inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium',
        getColorClass(),
        className
      )}
    >
      {getLabel()}
    </span>
  )
}
