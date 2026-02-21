import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '@/lib/api'
import type { Expense, ExpenseCreate, ExpenseListResponse, VehicleCostSummary } from '@/types'

export function useExpenses(params?: {
  vehicle_id?: string
  expense_type?: string
  from_date?: string
  to_date?: string
}) {
  return useQuery({
    queryKey: ['expenses', params],
    queryFn: async () => {
      const response = await api.get<ExpenseListResponse>('/expenses', { params })
      return response.data
    },
  })
}

export function useVehicleCostSummary(vehicleId: string) {
  return useQuery({
    queryKey: ['vehicle-cost-summary', vehicleId],
    queryFn: async () => {
      const response = await api.get<VehicleCostSummary>(`/expenses/vehicle/${vehicleId}/summary`)
      return response.data
    },
    enabled: !!vehicleId,
  })
}

export function useCreateExpense() {
  const queryClient = useQueryClient()
  
  return useMutation({
    mutationFn: async (data: ExpenseCreate) => {
      const response = await api.post<Expense>('/expenses', data)
      return response.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['expenses'] })
      queryClient.invalidateQueries({ queryKey: ['analytics'] })
    },
  })
}
