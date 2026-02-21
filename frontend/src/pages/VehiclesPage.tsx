import { useState } from 'react'
import { Plus, Filter } from 'lucide-react'
import { useVehicles, useCreateVehicle, useUpdateVehicle, useDeleteVehicle, useUpdateVehicleStatus } from '@/hooks'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter } from '@/components/ui/dialog'
import { Label } from '@/components/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { StatusBadge, PageLoader } from '@/components/common'
import { VEHICLE_TYPES } from '@/constants'
import type { Vehicle, VehicleCreate, VehicleStatus } from '@/types'
import { formatNumber } from '@/lib/utils'

export function VehiclesPage() {
  const [statusFilter, setStatusFilter] = useState<string>('')
  const [typeFilter, setTypeFilter] = useState<string>('')
  const [isDialogOpen, setIsDialogOpen] = useState(false)
  const [editingVehicle, setEditingVehicle] = useState<Vehicle | null>(null)
  const [formData, setFormData] = useState<Partial<VehicleCreate>>({})

  const { data, isLoading, isError, error, refetch } = useVehicles({
    status: statusFilter && statusFilter !== 'all' ? statusFilter : undefined,
    vehicle_type: typeFilter && typeFilter !== 'all' ? typeFilter : undefined,
  })
  const createMutation = useCreateVehicle()
  const updateMutation = useUpdateVehicle()
  const deleteMutation = useDeleteVehicle()
  const statusMutation = useUpdateVehicleStatus()

  const handleOpenDialog = (vehicle?: Vehicle) => {
    if (vehicle) {
      setEditingVehicle(vehicle)
      setFormData({
        name: vehicle.name,
        license_plate: vehicle.license_plate,
        vehicle_type: vehicle.vehicle_type,
        max_capacity_kg: vehicle.max_capacity_kg,
        odometer_km: vehicle.odometer_km,
        region: vehicle.region || '',
      })
    } else {
      setEditingVehicle(null)
      setFormData({})
    }
    setIsDialogOpen(true)
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      if (editingVehicle) {
        await updateMutation.mutateAsync({
          id: editingVehicle.id,
          data: formData,
        })
      } else {
        await createMutation.mutateAsync(formData as VehicleCreate)
      }
      setIsDialogOpen(false)
      setFormData({})
      setEditingVehicle(null)
    } catch (error) {
      console.error('Failed to save vehicle:', error)
    }
  }

  const handleStatusChange = async (vehicleId: string, status: VehicleStatus) => {
    try {
      await statusMutation.mutateAsync({ id: vehicleId, status })
    } catch (error) {
      console.error('Failed to update status:', error)
    }
  }

  const handleDelete = async (vehicleId: string) => {
    if (window.confirm('Are you sure you want to delete this vehicle?')) {
      try {
        await deleteMutation.mutateAsync(vehicleId)
      } catch (error) {
        console.error('Failed to delete vehicle:', error)
      }
    }
  }

  if (isLoading) {
    return <PageLoader />
  }

  if (isError) {
    return (
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">Vehicle Registry</h1>
        <Card>
          <CardContent className="pt-6">
            <p className="text-destructive mb-4">
              Failed to load vehicles. {(error as Error)?.message || 'Please check your connection and try again.'}
            </p>
            <Button onClick={() => refetch()}>Retry</Button>
          </CardContent>
        </Card>
      </div>
    )
  }

  const vehicles = data?.vehicles ?? []

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Vehicle Registry</h1>
          <p className="text-muted-foreground">Manage your fleet vehicles</p>
        </div>
        <Button onClick={() => handleOpenDialog()}>
          <Plus className="mr-2 h-4 w-4" />
          Add Vehicle
        </Button>
      </div>

      {/* Filters */}
      <Card>
        <CardContent className="flex gap-4 pt-6">
          <div className="flex items-center gap-2">
            <Filter className="h-4 w-4 text-muted-foreground" />
            <span className="text-sm font-medium">Filters:</span>
          </div>
          <Select value={statusFilter} onValueChange={setStatusFilter}>
            <SelectTrigger className="w-40">
              <SelectValue placeholder="All Status" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Status</SelectItem>
              <SelectItem value="available">Available</SelectItem>
              <SelectItem value="on_trip">On Trip</SelectItem>
              <SelectItem value="in_shop">In Shop</SelectItem>
              <SelectItem value="out_of_service">Out of Service</SelectItem>
            </SelectContent>
          </Select>
          <Select value={typeFilter} onValueChange={setTypeFilter}>
            <SelectTrigger className="w-40">
              <SelectValue placeholder="All Types" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Types</SelectItem>
              {VEHICLE_TYPES.map((type) => (
                <SelectItem key={type.value} value={type.value}>
                  {type.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </CardContent>
      </Card>

      {/* Vehicles Table */}
      <Card>
        <CardHeader>
          <CardTitle>Vehicles ({data?.total ?? 0})</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Name</TableHead>
                <TableHead>License Plate</TableHead>
                <TableHead>Type</TableHead>
                <TableHead>Capacity (kg)</TableHead>
                <TableHead>Odometer (km)</TableHead>
                <TableHead>Region</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {vehicles.map((vehicle) => (
                <TableRow key={vehicle.id}>
                  <TableCell className="font-medium">{vehicle.name}</TableCell>
                  <TableCell>{vehicle.license_plate}</TableCell>
                  <TableCell className="capitalize">{vehicle.vehicle_type}</TableCell>
                  <TableCell>{formatNumber(vehicle.max_capacity_kg, 0)}</TableCell>
                  <TableCell>{formatNumber(vehicle.odometer_km, 0)}</TableCell>
                  <TableCell>{vehicle.region || '-'}</TableCell>
                  <TableCell>
                    <StatusBadge status={vehicle.status} type="vehicle" />
                  </TableCell>
                  <TableCell>
                    <div className="flex gap-2">
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => handleOpenDialog(vehicle)}
                      >
                        Edit
                      </Button>
                      {vehicle.status === 'available' && (
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => handleStatusChange(vehicle.id, 'out_of_service')}
                        >
                          Retire
                        </Button>
                      )}
                      {vehicle.status === 'in_shop' && (
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => handleStatusChange(vehicle.id, 'available')}
                        >
                          Release
                        </Button>
                      )}
                      {vehicle.status !== 'on_trip' && (
                        <Button
                          variant="destructive"
                          size="sm"
                          onClick={() => handleDelete(vehicle.id)}
                        >
                          Delete
                        </Button>
                      )}
                    </div>
                  </TableCell>
                </TableRow>
              ))}
              {vehicles.length === 0 && (
                <TableRow>
                  <TableCell colSpan={8} className="text-center text-muted-foreground">
                    No vehicles found
                  </TableCell>
                </TableRow>
              )}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      {/* Add/Edit Dialog */}
      <Dialog open={isDialogOpen} onOpenChange={setIsDialogOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>
              {editingVehicle ? 'Edit Vehicle' : 'Add New Vehicle'}
            </DialogTitle>
          </DialogHeader>
          <form onSubmit={handleSubmit}>
            <div className="grid gap-4 py-4">
              <div className="grid gap-2">
                <Label htmlFor="name">Name</Label>
                <Input
                  id="name"
                  value={formData.name || ''}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  placeholder="e.g., Van-05"
                  required
                />
              </div>
              <div className="grid gap-2">
                <Label htmlFor="license_plate">License Plate</Label>
                <Input
                  id="license_plate"
                  value={formData.license_plate || ''}
                  onChange={(e) => setFormData({ ...formData, license_plate: e.target.value })}
                  placeholder="e.g., ABC-1234"
                  required
                  disabled={!!editingVehicle}
                />
              </div>
              <div className="grid gap-2">
                <Label htmlFor="vehicle_type">Vehicle Type</Label>
                <Select
                  value={formData.vehicle_type || ''}
                  onValueChange={(value) => setFormData({ ...formData, vehicle_type: value as VehicleCreate['vehicle_type'] })}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="Select type" />
                  </SelectTrigger>
                  <SelectContent>
                    {VEHICLE_TYPES.map((type) => (
                      <SelectItem key={type.value} value={type.value}>
                        {type.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="grid gap-2">
                <Label htmlFor="max_capacity_kg">Max Capacity (kg)</Label>
                <Input
                  id="max_capacity_kg"
                  type="number"
                  value={formData.max_capacity_kg || ''}
                  onChange={(e) => setFormData({ ...formData, max_capacity_kg: Number(e.target.value) })}
                  placeholder="e.g., 500"
                  required
                />
              </div>
              <div className="grid gap-2">
                <Label htmlFor="odometer_km">Odometer (km)</Label>
                <Input
                  id="odometer_km"
                  type="number"
                  value={formData.odometer_km || ''}
                  onChange={(e) => setFormData({ ...formData, odometer_km: Number(e.target.value) })}
                  placeholder="e.g., 50000"
                />
              </div>
              <div className="grid gap-2">
                <Label htmlFor="region">Region</Label>
                <Input
                  id="region"
                  value={formData.region || ''}
                  onChange={(e) => setFormData({ ...formData, region: e.target.value })}
                  placeholder="e.g., North"
                />
              </div>
            </div>
            <DialogFooter>
              <Button type="button" variant="outline" onClick={() => setIsDialogOpen(false)}>
                Cancel
              </Button>
              <Button type="submit" disabled={createMutation.isPending || updateMutation.isPending}>
                {editingVehicle ? 'Update' : 'Create'}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  )
}
