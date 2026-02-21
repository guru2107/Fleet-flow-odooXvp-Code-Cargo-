import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '@/lib/api'
import type { MaintenanceLog, MaintenanceCreate, MaintenanceListResponse } from '@/types'

export function useMaintenance(params?: {
  vehicle_id?: string
  from_date?: string
  to_date?: string
}) {
  return useQuery({
    queryKey: ['maintenance', params],
    queryFn: async () => {
      const response = await api.get<MaintenanceListResponse>('/maintenance', { params })
      return response.data
    },
  })
}

export function useMaintenanceLog(id: string) {
  return useQuery({
    queryKey: ['maintenance', id],
    queryFn: async () => {
      const response = await api.get<MaintenanceLog>(`/maintenance/${id}`)
      return response.data
    },
    enabled: !!id,
  })
}

export function useUpcomingMaintenance(days: number = 30) {
  return useQuery({
    queryKey: ['upcoming-maintenance', days],
    queryFn: async () => {
      const response = await api.get('/maintenance/upcoming', { params: { days } })
      return response.data
    },
  })
}

export function useCreateMaintenance() {
  const queryClient = useQueryClient()
  
  return useMutation({
    mutationFn: async (data: MaintenanceCreate) => {
      const response = await api.post<MaintenanceLog>('/maintenance', data)
      return response.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['maintenance'] })
      queryClient.invalidateQueries({ queryKey: ['vehicles'] })
      queryClient.invalidateQueries({ queryKey: ['dashboard'] })
    },
  })
}
