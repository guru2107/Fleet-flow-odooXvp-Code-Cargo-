import { useState } from 'react'
import { Plus, Wrench } from 'lucide-react'
import { useMaintenance, useVehicles, useCreateMaintenance } from '@/hooks'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter } from '@/components/ui/dialog'
import { Label } from '@/components/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Textarea } from '@/components/ui/textarea'
import { PageLoader } from '@/components/common'
import { SERVICE_TYPES } from '@/constants'
import type { MaintenanceCreate, ServiceType } from '@/types'
import { formatDate, formatCurrency } from '@/lib/utils'

export function MaintenancePage() {
  const [vehicleFilter, setVehicleFilter] = useState<string>('')
  const [isDialogOpen, setIsDialogOpen] = useState(false)
  const [formData, setFormData] = useState<Partial<MaintenanceCreate>>({})

  const { data, isLoading } = useMaintenance({
    vehicle_id: vehicleFilter && vehicleFilter !== 'all' ? vehicleFilter : undefined,
  })
  const { data: vehiclesData } = useVehicles()
  const createMutation = useCreateMaintenance()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await createMutation.mutateAsync(formData as MaintenanceCreate)
      setIsDialogOpen(false)
      setFormData({})
    } catch (error) {
      console.error('Failed to create maintenance log:', error)
    }
  }

  if (isLoading) {
    return <PageLoader />
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Maintenance & Service Logs</h1>
          <p className="text-muted-foreground">Track vehicle maintenance and service history</p>
        </div>
        <Button onClick={() => setIsDialogOpen(true)}>
          <Plus className="mr-2 h-4 w-4" />
          Log Service
        </Button>
      </div>

      {/* Info Card */}
      <Card className="border-yellow-200 bg-yellow-50">
        <CardContent className="flex items-center gap-3 pt-6">
          <Wrench className="h-5 w-5 text-yellow-600" />
          <p className="text-sm text-yellow-800">
            Logging a service will automatically set the vehicle status to "In Shop"
          </p>
        </CardContent>
      </Card>

      {/* Filters */}
      <Card>
        <CardContent className="flex gap-4 pt-6">
          <span className="text-sm font-medium">Filter by vehicle:</span>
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
        </CardContent>
      </Card>

      {/* Maintenance Table */}
      <Card>
        <CardHeader>
          <CardTitle>Service Logs ({data?.total || 0})</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Vehicle</TableHead>
                <TableHead>Service Type</TableHead>
                <TableHead>Description</TableHead>
                <TableHead>Cost</TableHead>
                <TableHead>Service Date</TableHead>
                <TableHead>Odometer</TableHead>
                <TableHead>Performed By</TableHead>
                <TableHead>Next Service</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {data?.logs.map((log) => (
                <TableRow key={log.id}>
                  <TableCell>
                    <div>
                      <div className="font-medium">{log.vehicle_name}</div>
                      <div className="text-xs text-muted-foreground">{log.vehicle_plate}</div>
                    </div>
                  </TableCell>
                  <TableCell className="capitalize">{log.service_type}</TableCell>
                  <TableCell className="max-w-xs truncate">{log.description}</TableCell>
                  <TableCell>{log.cost ? formatCurrency(log.cost) : '-'}</TableCell>
                  <TableCell>{formatDate(log.service_date)}</TableCell>
                  <TableCell>{log.odometer_at_service ? `${log.odometer_at_service} km` : '-'}</TableCell>
                  <TableCell>{log.performed_by || '-'}</TableCell>
                  <TableCell>{log.next_service_date ? formatDate(log.next_service_date) : '-'}</TableCell>
                </TableRow>
              ))}
              {data?.logs.length === 0 && (
                <TableRow>
                  <TableCell colSpan={8} className="text-center text-muted-foreground">
                    No maintenance logs found
                  </TableCell>
                </TableRow>
              )}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      {/* Add Maintenance Dialog */}
      <Dialog open={isDialogOpen} onOpenChange={setIsDialogOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Log New Service</DialogTitle>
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
                <Label htmlFor="service_type">Service Type</Label>
                <Select
                  value={formData.service_type || ''}
                  onValueChange={(value) => setFormData({ ...formData, service_type: value as ServiceType })}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="Select type" />
                  </SelectTrigger>
                  <SelectContent>
                    {SERVICE_TYPES.map((type) => (
                      <SelectItem key={type.value} value={type.value}>
                        {type.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="grid gap-2">
                <Label htmlFor="description">Description</Label>
                <Textarea
                  id="description"
                  value={formData.description || ''}
                  onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                  placeholder="Describe the service performed..."
                  required
                />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div className="grid gap-2">
                  <Label htmlFor="cost">Cost ($)</Label>
                  <Input
                    id="cost"
                    type="number"
                    step="0.01"
                    value={formData.cost || ''}
                    onChange={(e) => setFormData({ ...formData, cost: Number(e.target.value) })}
                    placeholder="e.g., 250.00"
                  />
                </div>
                <div className="grid gap-2">
                  <Label htmlFor="service_date">Service Date</Label>
                  <Input
                    id="service_date"
                    type="date"
                    value={formData.service_date || ''}
                    onChange={(e) => setFormData({ ...formData, service_date: e.target.value })}
                    required
                  />
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div className="grid gap-2">
                  <Label htmlFor="odometer_at_service">Odometer (km)</Label>
                  <Input
                    id="odometer_at_service"
                    type="number"
                    value={formData.odometer_at_service || ''}
                    onChange={(e) => setFormData({ ...formData, odometer_at_service: Number(e.target.value) })}
                    placeholder="e.g., 50000"
                  />
                </div>
                <div className="grid gap-2">
                  <Label htmlFor="performed_by">Performed By</Label>
                  <Input
                    id="performed_by"
                    value={formData.performed_by || ''}
                    onChange={(e) => setFormData({ ...formData, performed_by: e.target.value })}
                    placeholder="e.g., John's Auto Shop"
                  />
                </div>
              </div>
              <div className="grid gap-2">
                <Label htmlFor="next_service_date">Next Service Date</Label>
                <Input
                  id="next_service_date"
                  type="date"
                  value={formData.next_service_date || ''}
                  onChange={(e) => setFormData({ ...formData, next_service_date: e.target.value })}
                />
              </div>
            </div>
            <DialogFooter>
              <Button type="button" variant="outline" onClick={() => setIsDialogOpen(false)}>
                Cancel
              </Button>
              <Button type="submit" disabled={createMutation.isPending}>
                Log Service
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  )
}
