import { useQuery } from '@tanstack/react-query'
import api from '@/lib/api'
import type { DashboardKPIs, AlertsResponse, FuelEfficiency, VehicleROI } from '@/types'

export function useDashboardKPIs() {
  return useQuery({
    queryKey: ['dashboard', 'kpis'],
    queryFn: async () => {
      const response = await api.get<DashboardKPIs>('/dashboard/kpis')
      return response.data
    },
    refetchInterval: 30000, // Refetch every 30 seconds
  })
}

export function useAlerts() {
  return useQuery({
    queryKey: ['dashboard', 'alerts'],
    queryFn: async () => {
      const response = await api.get<AlertsResponse>('/dashboard/alerts')
      return response.data
    },
  })
}

export function useFuelEfficiency(params?: {
  vehicle_id?: string
  from_date?: string
  to_date?: string
}) {
  return useQuery({
    queryKey: ['analytics', 'fuel-efficiency', params],
    queryFn: async () => {
      const response = await api.get<FuelEfficiency[]>('/analytics/fuel-efficiency', { params })
      return response.data
    },
  })
}

export function useVehicleROI(vehicleId?: string) {
  return useQuery({
    queryKey: ['analytics', 'vehicle-roi', vehicleId],
    queryFn: async () => {
      const response = await api.get<VehicleROI[]>('/analytics/vehicle-roi', {
        params: vehicleId ? { vehicle_id: vehicleId } : undefined,
      })
      return response.data
    },
  })
}

export async function exportReport(reportType: string, format: string = 'csv') {
  const response = await api.post('/analytics/export', {
    report_type: reportType,
    format,
  }, {
    responseType: 'blob',
  })
  
  const url = window.URL.createObjectURL(new Blob([response.data]))
  const link = document.createElement('a')
  link.href = url
  link.setAttribute('download', `${reportType}.${format}`)
  document.body.appendChild(link)
  link.click()
  link.remove()
}
