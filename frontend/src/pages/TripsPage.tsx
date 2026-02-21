import { useState } from 'react'
import { Plus, Play, CheckCircle, XCircle } from 'lucide-react'
import { useTrips, useVehicles, useDrivers, useCreateTrip, useDispatchTrip, useCompleteTrip, useCancelTrip } from '@/hooks'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter } from '@/components/ui/dialog'
import { Label } from '@/components/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Textarea } from '@/components/ui/textarea'
import { StatusBadge, PageLoader } from '@/components/common'
import type { TripCreate } from '@/types'
import { formatDateTime, formatNumber, cn } from '@/lib/utils'

export function TripsPage() {
  const [statusFilter, setStatusFilter] = useState<string>('')
  const [isCreateDialogOpen, setIsCreateDialogOpen] = useState(false)
  const [isCompleteDialogOpen, setIsCompleteDialogOpen] = useState(false)
  const [selectedTripId, setSelectedTripId] = useState<string | null>(null)
  const [endOdometer, setEndOdometer] = useState<string>('')
  const [formData, setFormData] = useState<Partial<TripCreate>>({})
  const [formError, setFormError] = useState<string>('')

  const { data: tripsData, isLoading: tripsLoading } = useTrips({
    status: statusFilter && statusFilter !== 'all' ? statusFilter : undefined,
  })
  const { data: vehiclesData } = useVehicles({ status: 'available' })
  const { data: driversData } = useDrivers({ license_valid: true })

  const createMutation = useCreateTrip()
  const dispatchMutation = useDispatchTrip()
  const completeMutation = useCompleteTrip()
  const cancelMutation = useCancelTrip()

  const availableVehicles = vehiclesData?.vehicles || []
  const availableDrivers = driversData?.drivers.filter(d => d.status !== 'on_trip' && d.status !== 'suspended') || []

  const selectedVehicle = availableVehicles.find(v => v.id === formData.vehicle_id)

  const handleCreateSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setFormError('')

    // Validate cargo weight
    if (selectedVehicle && formData.cargo_weight_kg) {
      if (formData.cargo_weight_kg > selectedVehicle.max_capacity_kg) {
        setFormError(`Cargo weight (${formData.cargo_weight_kg}kg) exceeds vehicle capacity (${selectedVehicle.max_capacity_kg}kg)`)
        return
      }
    }

    try {
      await createMutation.mutateAsync(formData as TripCreate)
      setIsCreateDialogOpen(false)
      setFormData({})
    } catch (error: unknown) {
      const errorMessage = error instanceof Error ? error.message : 'Failed to create trip'
      setFormError(errorMessage)
    }
  }

  const handleDispatch = async (tripId: string) => {
    try {
      await dispatchMutation.mutateAsync(tripId)
    } catch (error) {
      console.error('Failed to dispatch trip:', error)
    }
  }

  const handleOpenCompleteDialog = (tripId: string) => {
    setSelectedTripId(tripId)
    setEndOdometer('')
    setIsCompleteDialogOpen(true)
  }

  const handleComplete = async () => {
    if (!selectedTripId || !endOdometer) return
    try {
      await completeMutation.mutateAsync({
        id: selectedTripId,
        data: { end_odometer: Number(endOdometer) }
      })
      setIsCompleteDialogOpen(false)
      setSelectedTripId(null)
    } catch (error) {
      console.error('Failed to complete trip:', error)
    }
  }

  const handleCancel = async (tripId: string) => {
    if (window.confirm('Are you sure you want to cancel this trip?')) {
      try {
        await cancelMutation.mutateAsync(tripId)
      } catch (error) {
        console.error('Failed to cancel trip:', error)
      }
    }
  }

  if (tripsLoading) {
    return <PageLoader />
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Trip Dispatcher</h1>
          <p className="text-muted-foreground">Create and manage delivery trips</p>
        </div>
        <Button onClick={() => setIsCreateDialogOpen(true)}>
          <Plus className="mr-2 h-4 w-4" />
          Create Trip
        </Button>
      </div>

      {/* Filters */}
      <Card>
        <CardContent className="flex gap-4 pt-6">
          <span className="text-sm font-medium">Filter by status:</span>
          <Select value={statusFilter} onValueChange={setStatusFilter}>
            <SelectTrigger className="w-40">
              <SelectValue placeholder="All Status" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Status</SelectItem>
              <SelectItem value="draft">Draft</SelectItem>
              <SelectItem value="dispatched">Dispatched</SelectItem>
              <SelectItem value="completed">Completed</SelectItem>
              <SelectItem value="cancelled">Cancelled</SelectItem>
            </SelectContent>
          </Select>
        </CardContent>
      </Card>

      {/* Trips Table */}
      <Card>
        <CardHeader>
          <CardTitle>Trips ({tripsData?.total || 0})</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Vehicle</TableHead>
                <TableHead>Driver</TableHead>
                <TableHead>Origin</TableHead>
                <TableHead>Destination</TableHead>
                <TableHead>Cargo (kg)</TableHead>
                <TableHead>Distance (km)</TableHead>
                <TableHead>Scheduled</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {tripsData?.trips.map((trip) => (
                <TableRow key={trip.id}>
                  <TableCell>
                    <div>
                      <div className="font-medium">{trip.vehicle_name}</div>
                      <div className="text-xs text-muted-foreground">{trip.vehicle_plate}</div>
                    </div>
                  </TableCell>
                  <TableCell>{trip.driver_name}</TableCell>
                  <TableCell>{trip.origin}</TableCell>
                  <TableCell>{trip.destination}</TableCell>
                  <TableCell>{formatNumber(trip.cargo_weight_kg, 0)}</TableCell>
                  <TableCell>{trip.distance_km ? formatNumber(trip.distance_km, 1) : '-'}</TableCell>
                  <TableCell>
                    {trip.scheduled_departure ? formatDateTime(trip.scheduled_departure) : '-'}
                  </TableCell>
                  <TableCell>
                    <StatusBadge status={trip.status} type="trip" />
                  </TableCell>
                  <TableCell>
                    <div className="flex gap-2">
                      {trip.status === 'draft' && (
                        <>
                          <Button
                            variant="default"
                            size="sm"
                            onClick={() => handleDispatch(trip.id)}
                            disabled={dispatchMutation.isPending}
                          >
                            <Play className="mr-1 h-3 w-3" />
                            Dispatch
                          </Button>
                          <Button
                            variant="destructive"
                            size="sm"
                            onClick={() => handleCancel(trip.id)}
                          >
                            Cancel
                          </Button>
                        </>
                      )}
                      {trip.status === 'dispatched' && (
                        <>
                          <Button
                            variant="default"
                            size="sm"
                            onClick={() => handleOpenCompleteDialog(trip.id)}
                          >
                            <CheckCircle className="mr-1 h-3 w-3" />
                            Complete
                          </Button>
                          <Button
                            variant="destructive"
                            size="sm"
                            onClick={() => handleCancel(trip.id)}
                          >
                            <XCircle className="mr-1 h-3 w-3" />
                            Cancel
                          </Button>
                        </>
                      )}
                    </div>
                  </TableCell>
                </TableRow>
              ))}
              {tripsData?.trips.length === 0 && (
                <TableRow>
                  <TableCell colSpan={9} className="text-center text-muted-foreground">
                    No trips found
                  </TableCell>
                </TableRow>
              )}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      {/* Create Trip Dialog */}
      <Dialog open={isCreateDialogOpen} onOpenChange={setIsCreateDialogOpen}>
        <DialogContent className="max-w-lg">
          <DialogHeader>
            <DialogTitle>Create New Trip</DialogTitle>
          </DialogHeader>
          <form onSubmit={handleCreateSubmit}>
            <div className="grid gap-4 py-4">
              {formError && (
                <div className="rounded-md bg-destructive/10 p-3 text-sm text-destructive">
                  {formError}
                </div>
              )}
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
                    {availableVehicles.map((vehicle) => (
                      <SelectItem key={vehicle.id} value={vehicle.id}>
                        {vehicle.name} ({vehicle.license_plate}) - {formatNumber(vehicle.max_capacity_kg, 0)}kg max
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
                {selectedVehicle && (
                  <p className="text-xs text-muted-foreground">
                    Max capacity: {formatNumber(selectedVehicle.max_capacity_kg, 0)} kg
                  </p>
                )}
              </div>
              <div className="grid gap-2">
                <Label htmlFor="driver_id">Driver</Label>
                <Select
                  value={formData.driver_id || ''}
                  onValueChange={(value) => setFormData({ ...formData, driver_id: value })}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="Select driver" />
                  </SelectTrigger>
                  <SelectContent>
                    {availableDrivers.map((driver) => (
                      <SelectItem key={driver.id} value={driver.id}>
                        {driver.full_name} (License: {driver.license_category})
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div className="grid gap-2">
                  <Label htmlFor="origin">Origin</Label>
                  <Input
                    id="origin"
                    value={formData.origin || ''}
                    onChange={(e) => setFormData({ ...formData, origin: e.target.value })}
                    placeholder="e.g., Warehouse A"
                    required
                  />
                </div>
                <div className="grid gap-2">
                  <Label htmlFor="destination">Destination</Label>
                  <Input
                    id="destination"
                    value={formData.destination || ''}
                    onChange={(e) => setFormData({ ...formData, destination: e.target.value })}
                    placeholder="e.g., Store B"
                    required
                  />
                </div>
              </div>
              <div className="grid gap-2">
                <Label htmlFor="cargo_weight_kg">Cargo Weight (kg)</Label>
                <Input
                  id="cargo_weight_kg"
                  type="number"
                  value={formData.cargo_weight_kg || ''}
                  onChange={(e) => setFormData({ ...formData, cargo_weight_kg: Number(e.target.value) })}
                  placeholder="e.g., 450"
                  required
                  className={cn(
                    selectedVehicle && formData.cargo_weight_kg && formData.cargo_weight_kg > selectedVehicle.max_capacity_kg
                      && 'border-destructive'
                  )}
                />
                {selectedVehicle && formData.cargo_weight_kg && formData.cargo_weight_kg > selectedVehicle.max_capacity_kg && (
                  <p className="text-xs text-destructive">
                    Exceeds vehicle capacity!
                  </p>
                )}
              </div>
              <div className="grid gap-2">
                <Label htmlFor="cargo_description">Cargo Description</Label>
                <Textarea
                  id="cargo_description"
                  value={formData.cargo_description || ''}
                  onChange={(e) => setFormData({ ...formData, cargo_description: e.target.value })}
                  placeholder="Describe the cargo..."
                  rows={2}
                />
              </div>
              <div className="grid gap-2">
                <Label htmlFor="scheduled_departure">Scheduled Departure</Label>
                <Input
                  id="scheduled_departure"
                  type="datetime-local"
                  value={formData.scheduled_departure || ''}
                  onChange={(e) => setFormData({ ...formData, scheduled_departure: e.target.value })}
                />
              </div>
            </div>
            <DialogFooter>
              <Button type="button" variant="outline" onClick={() => setIsCreateDialogOpen(false)}>
                Cancel
              </Button>
              <Button type="submit" disabled={createMutation.isPending}>
                Create Trip
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* Complete Trip Dialog */}
      <Dialog open={isCompleteDialogOpen} onOpenChange={setIsCompleteDialogOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Complete Trip</DialogTitle>
          </DialogHeader>
          <div className="grid gap-4 py-4">
            <div className="grid gap-2">
              <Label htmlFor="end_odometer">End Odometer Reading (km)</Label>
              <Input
                id="end_odometer"
                type="number"
                value={endOdometer}
                onChange={(e) => setEndOdometer(e.target.value)}
                placeholder="e.g., 51000"
                required
              />
            </div>
          </div>
          <DialogFooter>
            <Button type="button" variant="outline" onClick={() => setIsCompleteDialogOpen(false)}>
              Cancel
            </Button>
            <Button onClick={handleComplete} disabled={completeMutation.isPending || !endOdometer}>
              Complete Trip
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  )
}
