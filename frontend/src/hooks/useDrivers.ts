import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '@/lib/api'
import type { Driver, DriverCreate, DriverUpdate, DriverListResponse, DriverPerformance } from '@/types'

export function useDrivers(params?: {
  status?: string
  license_valid?: boolean
}) {
  return useQuery({
    queryKey: ['drivers', params],
    queryFn: async () => {
      const response = await api.get<DriverListResponse>('/drivers', { params })
      return response.data
    },
  })
}

export function useDriver(id: string) {
  return useQuery({
    queryKey: ['driver', id],
    queryFn: async () => {
      const response = await api.get<Driver>(`/drivers/${id}`)
      return response.data
    },
    enabled: !!id,
  })
}

export function useDriverPerformance(id: string) {
  return useQuery({
    queryKey: ['driver-performance', id],
    queryFn: async () => {
      const response = await api.get<DriverPerformance>(`/drivers/${id}/performance`)
      return response.data
    },
    enabled: !!id,
  })
}

export function useExpiringLicenses(days: number = 30) {
  return useQuery({
    queryKey: ['expiring-licenses', days],
    queryFn: async () => {
      const response = await api.get<Driver[]>('/drivers/expiring-licenses', { params: { days } })
      return response.data
    },
  })
}

export function useCreateDriver() {
  const queryClient = useQueryClient()
  
  return useMutation({
    mutationFn: async (data: DriverCreate) => {
      const response = await api.post<Driver>('/drivers', data)
      return response.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['drivers'] })
    },
  })
}

export function useUpdateDriver() {
  const queryClient = useQueryClient()
  
  return useMutation({
    mutationFn: async ({ id, data }: { id: string; data: DriverUpdate }) => {
      const response = await api.put<Driver>(`/drivers/${id}`, data)
      return response.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['drivers'] })
    },
  })
}

export function useDeleteDriver() {
  const queryClient = useQueryClient()
  
  return useMutation({
    mutationFn: async (id: string) => {
      await api.delete(`/drivers/${id}`)
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['drivers'] })
    },
  })
}
