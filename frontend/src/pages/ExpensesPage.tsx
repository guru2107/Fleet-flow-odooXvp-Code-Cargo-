import { useState } from 'react'
import { Plus, Fuel } from 'lucide-react'
import { useExpenses, useVehicles, useCreateExpense, useVehicleCostSummary } from '@/hooks'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter } from '@/components/ui/dialog'
import { Label } from '@/components/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Textarea } from '@/components/ui/textarea'
import { PageLoader } from '@/components/common'
import { EXPENSE_TYPES } from '@/constants'
import type { ExpenseCreate, ExpenseType } from '@/types'
import { formatDate, formatCurrency, formatNumber } from '@/lib/utils'

export function ExpensesPage() {
  const [vehicleFilter, setVehicleFilter] = useState<string>('')
  const [typeFilter, setTypeFilter] = useState<string>('')
  const [isDialogOpen, setIsDialogOpen] = useState(false)
  const [formData, setFormData] = useState<Partial<ExpenseCreate>>({})

  const { data, isLoading } = useExpenses({
    vehicle_id: vehicleFilter && vehicleFilter !== 'all' ? vehicleFilter : undefined,
    expense_type: typeFilter && typeFilter !== 'all' ? typeFilter : undefined,
  })
  const { data: vehiclesData } = useVehicles()
  const { data: costSummary } = useVehicleCostSummary(vehicleFilter && vehicleFilter !== 'all' ? vehicleFilter : '')
  const createMutation = useCreateExpense()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await createMutation.mutateAsync(formData as ExpenseCreate)
      setIsDialogOpen(false)
      setFormData({})
    } catch (error) {
      console.error('Failed to create expense:', error)
    }
  }

  if (isLoading) {
    return <PageLoader />
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Expense & Fuel Logging</h1>
          <p className="text-muted-foreground">Track operational costs and fuel consumption</p>
        </div>
        <Button onClick={() => setIsDialogOpen(true)}>
          <Plus className="mr-2 h-4 w-4" />
          Add Expense
        </Button>
      </div>

      {/* Cost Summary Card */}
      {vehicleFilter && costSummary && (
        <div className="grid gap-4 md:grid-cols-4">
          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center gap-2">
                <Fuel className="h-5 w-5 text-blue-600" />
                <span className="text-sm text-muted-foreground">Fuel Cost</span>
              </div>
              <p className="mt-2 text-2xl font-bold">{formatCurrency(costSummary.total_fuel_cost)}</p>
              <p className="text-xs text-muted-foreground">{formatNumber(costSummary.total_fuel_liters, 1)} liters</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <div className="text-sm text-muted-foreground">Maintenance Cost</div>
              <p className="mt-2 text-2xl font-bold">{formatCurrency(costSummary.total_maintenance_cost)}</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <div className="text-sm text-muted-foreground">Total Operational Cost</div>
              <p className="mt-2 text-2xl font-bold">{formatCurrency(costSummary.total_operational_cost)}</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <div className="text-sm text-muted-foreground">Fuel Efficiency</div>
              <p className="mt-2 text-2xl font-bold">
                {costSummary.fuel_efficiency_kmpl ? `${formatNumber(costSummary.fuel_efficiency_kmpl, 2)} km/L` : 'N/A'}
              </p>
              <p className="text-xs text-muted-foreground">
                {costSummary.cost_per_km ? `${formatCurrency(costSummary.cost_per_km)}/km` : ''}
              </p>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Filters */}
      <Card>
        <CardContent className="flex gap-4 pt-6">
          <span className="text-sm font-medium">Filters:</span>
          <Select value={vehicleFilter} onValueChange={setVehicleFilter}>
            <SelectTrigger className="w-60">
              <SelectValue placeholder="All Vehicles" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Vehicles</SelectItem>
              {vehiclesData?.vehicles.map((vehicle) => (
                <SelectItem key={vehicle.id} value={vehicle.id}>
                  {vehicle.name} ({vehicle.license_plate})
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
          <Select value={typeFilter} onValueChange={setTypeFilter}>
            <SelectTrigger className="w-40">
              <SelectValue placeholder="All Types" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Types</SelectItem>
              {EXPENSE_TYPES.map((type) => (
                <SelectItem key={type.value} value={type.value}>
                  {type.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </CardContent>
      </Card>

      {/* Expenses Table */}
      <Card>
        <CardHeader>
          <CardTitle>Expenses ({data?.total || 0})</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Vehicle</TableHead>
                <TableHead>Type</TableHead>
                <TableHead>Amount</TableHead>
                <TableHead>Fuel (L)</TableHead>
                <TableHead>Odometer</TableHead>
                <TableHead>Date</TableHead>
                <TableHead>Notes</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {data?.expenses.map((expense) => (
                <TableRow key={expense.id}>
                  <TableCell>
                    <div>
                      <div className="font-medium">{expense.vehicle_name}</div>
                      <div className="text-xs text-muted-foreground">{expense.vehicle_plate}</div>
                    </div>
                  </TableCell>
                  <TableCell className="capitalize">{expense.expense_type}</TableCell>
                  <TableCell>{formatCurrency(expense.amount)}</TableCell>
                  <TableCell>{expense.fuel_liters ? formatNumber(expense.fuel_liters, 1) : '-'}</TableCell>
                  <TableCell>{expense.odometer_reading ? `${formatNumber(expense.odometer_reading, 0)} km` : '-'}</TableCell>
                  <TableCell>{formatDate(expense.expense_date)}</TableCell>
                  <TableCell className="max-w-xs truncate">{expense.notes || '-'}</TableCell>
                </TableRow>
              ))}
              {data?.expenses.length === 0 && (
                <TableRow>
                  <TableCell colSpan={7} className="text-center text-muted-foreground">
                    No expenses found
                  </TableCell>
                </TableRow>
              )}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      {/* Add Expense Dialog */}
      <Dialog open={isDialogOpen} onOpenChange={setIsDialogOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Add New Expense</DialogTitle>
          </DialogHeader>
          <form onSubmit={handleSubmit}>
            <div className="grid gap-4 py-4">
              <div className="grid gap-2">
                <Label htmlFor="vehicle_id">Vehicle</Label>
                <Select
                  value={formData.vehicle_id || ''}
                  onValueChange={(value) => setFormData({ ...formData, vehicle_id: value })}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="Select vehicle" />
                  </SelectTrigger>
                  <SelectContent>
                    {vehiclesData?.vehicles.map((vehicle) => (
                      <SelectItem key={vehicle.id} value={vehicle.id}>
                        {vehicle.name} ({vehicle.license_plate})
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="grid gap-2">
                <Label htmlFor="expense_type">Expense Type</Label>
                <Select
                  value={formData.expense_type || ''}
                  onValueChange={(value) => setFormData({ ...formData, expense_type: value as ExpenseType })}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="Select type" />
                  </SelectTrigger>
                  <SelectContent>
                    {EXPENSE_TYPES.map((type) => (
                      <SelectItem key={type.value} value={type.value}>
                        {type.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div className="grid gap-2">
                  <Label htmlFor="amount">Amount ($)</Label>
                  <Input
                    id="amount"
                    type="number"
                    step="0.01"
                    value={formData.amount || ''}
                    onChange={(e) => setFormData({ ...formData, amount: Number(e.target.value) })}
                    placeholder="e.g., 50.00"
                    required
                  />
                </div>
                <div className="grid gap-2">
                  <Label htmlFor="expense_date">Date</Label>
                  <Input
                    id="expense_date"
                    type="date"
                    value={formData.expense_date || ''}
                    onChange={(e) => setFormData({ ...formData, expense_date: e.target.value })}
                    required
                  />
                </div>
              </div>
              {formData.expense_type === 'fuel' && (
                <div className="grid grid-cols-2 gap-4">
                  <div className="grid gap-2">
                    <Label htmlFor="fuel_liters">Fuel (Liters)</Label>
                    <Input
                      id="fuel_liters"
                      type="number"
                      step="0.1"
                      value={formData.fuel_liters || ''}
                      onChange={(e) => setFormData({ ...formData, fuel_liters: Number(e.target.value) })}
                      placeholder="e.g., 45.5"
                    />
                  </div>
                  <div className="grid gap-2">
                    <Label htmlFor="odometer_reading">Odometer (km)</Label>
                    <Input
                      id="odometer_reading"
                      type="number"
                      value={formData.odometer_reading || ''}
                      onChange={(e) => setFormData({ ...formData, odometer_reading: Number(e.target.value) })}
                      placeholder="e.g., 51000"
                    />
                  </div>
                </div>
              )}
              <div className="grid gap-2">
                <Label htmlFor="notes">Notes</Label>
                <Textarea
                  id="notes"
                  value={formData.notes || ''}
                  onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
                  placeholder="Additional notes..."
                  rows={2}
                />
              </div>
            </div>
            <DialogFooter>
              <Button type="button" variant="outline" onClick={() => setIsDialogOpen(false)}>
                Cancel
              </Button>
              <Button type="submit" disabled={createMutation.isPending}>
                Add Expense
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  )
}
