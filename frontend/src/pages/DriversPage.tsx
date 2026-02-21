import { useState } from 'react'
import { Plus, AlertTriangle } from 'lucide-react'
import { useDrivers, useCreateDriver, useUpdateDriver, useDeleteDriver } from '@/hooks'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter } from '@/components/ui/dialog'
import { Label } from '@/components/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { StatusBadge, PageLoader } from '@/components/common'
import { LICENSE_CATEGORIES } from '@/constants'
import type { Driver, DriverCreate } from '@/types'
import { formatDate, cn } from '@/lib/utils'

export function DriversPage() {
  const [statusFilter, setStatusFilter] = useState<string>('')
  const [isDialogOpen, setIsDialogOpen] = useState(false)
  const [editingDriver, setEditingDriver] = useState<Driver | null>(null)
  const [formData, setFormData] = useState<Partial<DriverCreate>>({})

  const { data, isLoading } = useDrivers({
    status: statusFilter && statusFilter !== 'all' ? statusFilter : undefined,
  })
  const createMutation = useCreateDriver()
  const updateMutation = useUpdateDriver()
  const deleteMutation = useDeleteDriver()

  const isLicenseExpiringSoon = (expiryDate: string) => {
    const expiry = new Date(expiryDate)
    const today = new Date()
    const daysUntilExpiry = Math.ceil((expiry.getTime() - today.getTime()) / (1000 * 60 * 60 * 24))
    return daysUntilExpiry <= 30 && daysUntilExpiry > 0
  }

  const isLicenseExpired = (expiryDate: string) => {
    return new Date(expiryDate) < new Date()
  }

  const handleOpenDialog = (driver?: Driver) => {
    if (driver) {
      setEditingDriver(driver)
      setFormData({
        full_name: driver.full_name,
        license_number: driver.license_number,
        license_category: driver.license_category,
        license_expiry_date: driver.license_expiry_date,
        phone: driver.phone || '',
        email: driver.email || '',
      })
    } else {
      setEditingDriver(null)
      setFormData({})
    }
    setIsDialogOpen(true)
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      if (editingDriver) {
        await updateMutation.mutateAsync({
          id: editingDriver.id,
          data: formData,
        })
      } else {
        await createMutation.mutateAsync(formData as DriverCreate)
      }
      setIsDialogOpen(false)
      setFormData({})
      setEditingDriver(null)
    } catch (error) {
      console.error('Failed to save driver:', error)
    }
  }

  const handleDelete = async (driverId: string) => {
    if (window.confirm('Are you sure you want to delete this driver?')) {
      try {
        await deleteMutation.mutateAsync(driverId)
      } catch (error) {
        console.error('Failed to delete driver:', error)
      }
    }
  }

  if (isLoading) {
    return <PageLoader />
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Driver Management</h1>
          <p className="text-muted-foreground">Manage driver profiles and compliance</p>
        </div>
        <Button onClick={() => handleOpenDialog()}>
          <Plus className="mr-2 h-4 w-4" />
          Add Driver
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
              <SelectItem value="on_duty">On Duty</SelectItem>
              <SelectItem value="off_duty">Off Duty</SelectItem>
              <SelectItem value="on_trip">On Trip</SelectItem>
              <SelectItem value="suspended">Suspended</SelectItem>
            </SelectContent>
          </Select>
        </CardContent>
      </Card>

      {/* Drivers Table */}
      <Card>
        <CardHeader>
          <CardTitle>Drivers ({data?.total || 0})</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Name</TableHead>
                <TableHead>License #</TableHead>
                <TableHead>Category</TableHead>
                <TableHead>License Expiry</TableHead>
                <TableHead>Phone</TableHead>
                <TableHead>Safety Score</TableHead>
                <TableHead>Trips</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {data?.drivers.map((driver) => (
                <TableRow key={driver.id}>
                  <TableCell className="font-medium">{driver.full_name}</TableCell>
                  <TableCell>{driver.license_number}</TableCell>
                  <TableCell>{driver.license_category}</TableCell>
                  <TableCell>
                    <div className="flex items-center gap-2">
                      <span className={cn(
                        isLicenseExpired(driver.license_expiry_date) && 'text-red-600',
                        isLicenseExpiringSoon(driver.license_expiry_date) && 'text-yellow-600'
                      )}>
                        {formatDate(driver.license_expiry_date)}
                      </span>
                      {(isLicenseExpired(driver.license_expiry_date) || isLicenseExpiringSoon(driver.license_expiry_date)) && (
                        <AlertTriangle className={cn(
                          'h-4 w-4',
                          isLicenseExpired(driver.license_expiry_date) ? 'text-red-600' : 'text-yellow-600'
                        )} />
                      )}
                    </div>
                  </TableCell>
                  <TableCell>{driver.phone || '-'}</TableCell>
                  <TableCell>{driver.safety_score}%</TableCell>
                  <TableCell>
                    {driver.completed_trips}/{driver.total_trips}
                  </TableCell>
                  <TableCell>
                    <StatusBadge status={driver.status} type="driver" />
                  </TableCell>
                  <TableCell>
                    <div className="flex gap-2">
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => handleOpenDialog(driver)}
                      >
                        Edit
                      </Button>
                      {driver.status !== 'on_trip' && (
                        <Button
                          variant="destructive"
                          size="sm"
                          onClick={() => handleDelete(driver.id)}
                        >
                          Delete
                        </Button>
                      )}
                    </div>
                  </TableCell>
                </TableRow>
              ))}
              {data?.drivers.length === 0 && (
                <TableRow>
                  <TableCell colSpan={9} className="text-center text-muted-foreground">
                    No drivers found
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
              {editingDriver ? 'Edit Driver' : 'Add New Driver'}
            </DialogTitle>
          </DialogHeader>
          <form onSubmit={handleSubmit}>
            <div className="grid gap-4 py-4">
              <div className="grid gap-2">
                <Label htmlFor="full_name">Full Name</Label>
                <Input
                  id="full_name"
                  value={formData.full_name || ''}
                  onChange={(e) => setFormData({ ...formData, full_name: e.target.value })}
                  placeholder="e.g., John Doe"
                  required
                />
              </div>
              <div className="grid gap-2">
                <Label htmlFor="license_number">License Number</Label>
                <Input
                  id="license_number"
                  value={formData.license_number || ''}
                  onChange={(e) => setFormData({ ...formData, license_number: e.target.value })}
                  placeholder="e.g., DL-123456"
                  required
                  disabled={!!editingDriver}
                />
              </div>
              <div className="grid gap-2">
                <Label htmlFor="license_category">License Category</Label>
                <Select
                  value={formData.license_category || ''}
                  onValueChange={(value) => setFormData({ ...formData, license_category: value as DriverCreate['license_category'] })}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="Select category" />
                  </SelectTrigger>
                  <SelectContent>
                    {LICENSE_CATEGORIES.map((cat) => (
                      <SelectItem key={cat.value} value={cat.value}>
                        {cat.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="grid gap-2">
                <Label htmlFor="license_expiry_date">License Expiry Date</Label>
                <Input
                  id="license_expiry_date"
                  type="date"
                  value={formData.license_expiry_date || ''}
                  onChange={(e) => setFormData({ ...formData, license_expiry_date: e.target.value })}
                  required
                />
              </div>
              <div className="grid gap-2">
                <Label htmlFor="phone">Phone</Label>
                <Input
                  id="phone"
                  value={formData.phone || ''}
                  onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                  placeholder="e.g., +1234567890"
                />
              </div>
              <div className="grid gap-2">
                <Label htmlFor="email">Email</Label>
                <Input
                  id="email"
                  type="email"
                  value={formData.email || ''}
                  onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                  placeholder="e.g., john@company.com"
                />
              </div>
            </div>
            <DialogFooter>
              <Button type="button" variant="outline" onClick={() => setIsDialogOpen(false)}>
                Cancel
              </Button>
              <Button type="submit" disabled={createMutation.isPending || updateMutation.isPending}>
                {editingDriver ? 'Update' : 'Create'}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  )
}
