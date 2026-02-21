import { useState } from 'react'
import { Download, Fuel, TrendingUp, DollarSign } from 'lucide-react'
import { useFuelEfficiency, useVehicleROI, exportReport } from '@/hooks'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { PageLoader } from '@/components/common'
import { formatNumber, formatCurrency } from '@/lib/utils'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'

export function AnalyticsPage() {
  const [isExporting, setIsExporting] = useState(false)
  const { data: fuelData, isLoading: fuelLoading } = useFuelEfficiency()
  const { data: roiData, isLoading: roiLoading } = useVehicleROI()

  const handleExport = async (reportType: string, format: string) => {
    setIsExporting(true)
    try {
      await exportReport(reportType, format)
    } catch (error) {
      console.error('Export failed:', error)
    } finally {
      setIsExporting(false)
    }
  }

  if (fuelLoading || roiLoading) {
    return <PageLoader />
  }

  const chartData = fuelData?.map(item => ({
    name: item.vehicle_name,
    efficiency: item.efficiency_kmpl || 0,
    distance: item.total_distance_km,
    fuel: item.total_fuel_liters,
  })) || []

  const roiChartData = roiData?.map(item => ({
    name: item.vehicle_name,
    expenses: item.total_expenses,
    fuel: item.total_fuel_cost,
    maintenance: item.total_maintenance_cost,
  })) || []

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Analytics & Reports</h1>
          <p className="text-muted-foreground">Fleet performance metrics and financial analysis</p>
        </div>
        <div className="flex gap-2">
          <Button
            variant="outline"
            onClick={() => handleExport('fuel_efficiency', 'csv')}
            disabled={isExporting}
          >
            <Download className="mr-2 h-4 w-4" />
            Export CSV
          </Button>
          <Button
            variant="outline"
            onClick={() => handleExport('fuel_efficiency', 'pdf')}
            disabled={isExporting}
          >
            <Download className="mr-2 h-4 w-4" />
            Export PDF
          </Button>
        </div>
      </div>

      <Tabs defaultValue="fuel" className="space-y-4">
        <TabsList>
          <TabsTrigger value="fuel" className="flex items-center gap-2">
            <Fuel className="h-4 w-4" />
            Fuel Efficiency
          </TabsTrigger>
          <TabsTrigger value="roi" className="flex items-center gap-2">
            <TrendingUp className="h-4 w-4" />
            Vehicle ROI
          </TabsTrigger>
          <TabsTrigger value="costs" className="flex items-center gap-2">
            <DollarSign className="h-4 w-4" />
            Cost Analysis
          </TabsTrigger>
        </TabsList>

        {/* Fuel Efficiency Tab */}
        <TabsContent value="fuel" className="space-y-4">
          <div className="grid gap-4 md:grid-cols-3">
            <Card>
              <CardContent className="pt-6">
                <div className="text-sm text-muted-foreground">Total Distance</div>
                <p className="text-2xl font-bold">
                  {formatNumber(fuelData?.reduce((sum, v) => sum + v.total_distance_km, 0) || 0, 0)} km
                </p>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-6">
                <div className="text-sm text-muted-foreground">Total Fuel Consumed</div>
                <p className="text-2xl font-bold">
                  {formatNumber(fuelData?.reduce((sum, v) => sum + v.total_fuel_liters, 0) || 0, 1)} L
                </p>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-6">
                <div className="text-sm text-muted-foreground">Average Efficiency</div>
                <p className="text-2xl font-bold">
                  {(() => {
                    const totalDist = fuelData?.reduce((sum, v) => sum + v.total_distance_km, 0) || 0
                    const totalFuel = fuelData?.reduce((sum, v) => sum + v.total_fuel_liters, 0) || 0
                    return totalFuel > 0 ? formatNumber(totalDist / totalFuel, 2) : '0'
                  })()} km/L
                </p>
              </CardContent>
            </Card>
          </div>

          {/* Fuel Efficiency Chart */}
          <Card>
            <CardHeader>
              <CardTitle>Fuel Efficiency by Vehicle (km/L)</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" />
                    <YAxis />
                    <Tooltip />
                    <Bar dataKey="efficiency" fill="hsl(221.2, 83.2%, 53.3%)" name="Efficiency (km/L)" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </CardContent>
          </Card>

          {/* Fuel Efficiency Table */}
          <Card>
            <CardHeader>
              <CardTitle>Detailed Fuel Metrics</CardTitle>
            </CardHeader>
            <CardContent>
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Vehicle</TableHead>
                    <TableHead>License Plate</TableHead>
                    <TableHead>Total Distance (km)</TableHead>
                    <TableHead>Total Fuel (L)</TableHead>
                    <TableHead>Efficiency (km/L)</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {fuelData?.map((item) => (
                    <TableRow key={item.vehicle_id}>
                      <TableCell className="font-medium">{item.vehicle_name}</TableCell>
                      <TableCell>{item.vehicle_plate}</TableCell>
                      <TableCell>{formatNumber(item.total_distance_km, 0)}</TableCell>
                      <TableCell>{formatNumber(item.total_fuel_liters, 1)}</TableCell>
                      <TableCell>
                        {item.efficiency_kmpl ? formatNumber(item.efficiency_kmpl, 2) : 'N/A'}
                      </TableCell>
                    </TableRow>
                  ))}
                  {fuelData?.length === 0 && (
                    <TableRow>
                      <TableCell colSpan={5} className="text-center text-muted-foreground">
                        No data available
                      </TableCell>
                    </TableRow>
                  )}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        </TabsContent>

        {/* ROI Tab */}
        <TabsContent value="roi" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Vehicle ROI Analysis</CardTitle>
            </CardHeader>
            <CardContent>
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Vehicle</TableHead>
                    <TableHead>Purchase Cost</TableHead>
                    <TableHead>Fuel Cost</TableHead>
                    <TableHead>Maintenance Cost</TableHead>
                    <TableHead>Total Expenses</TableHead>
                    <TableHead>ROI %</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {roiData?.map((item) => (
                    <TableRow key={item.vehicle_id}>
                      <TableCell>
                        <div>
                          <div className="font-medium">{item.vehicle_name}</div>
                          <div className="text-xs text-muted-foreground">{item.vehicle_plate}</div>
                        </div>
                      </TableCell>
                      <TableCell>{item.purchase_cost ? formatCurrency(item.purchase_cost) : 'N/A'}</TableCell>
                      <TableCell>{formatCurrency(item.total_fuel_cost)}</TableCell>
                      <TableCell>{formatCurrency(item.total_maintenance_cost)}</TableCell>
                      <TableCell>{formatCurrency(item.total_expenses)}</TableCell>
                      <TableCell>
                        {item.roi_percentage !== null ? `${formatNumber(item.roi_percentage, 1)}%` : 'N/A'}
                      </TableCell>
                    </TableRow>
                  ))}
                  {roiData?.length === 0 && (
                    <TableRow>
                      <TableCell colSpan={6} className="text-center text-muted-foreground">
                        No data available
                      </TableCell>
                    </TableRow>
                  )}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Cost Analysis Tab */}
        <TabsContent value="costs" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Cost Breakdown by Vehicle</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={roiChartData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" />
                    <YAxis />
                    <Tooltip formatter={(value) => formatCurrency(Number(value))} />
                    <Bar dataKey="fuel" fill="hsl(221.2, 83.2%, 53.3%)" name="Fuel" stackId="a" />
                    <Bar dataKey="maintenance" fill="hsl(142.1, 76.2%, 36.3%)" name="Maintenance" stackId="a" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </CardContent>
          </Card>

          <div className="grid gap-4 md:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle>Total Fleet Costs</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Total Fuel Costs</span>
                    <span className="font-bold">
                      {formatCurrency(roiData?.reduce((sum, v) => sum + v.total_fuel_cost, 0) || 0)}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Total Maintenance Costs</span>
                    <span className="font-bold">
                      {formatCurrency(roiData?.reduce((sum, v) => sum + v.total_maintenance_cost, 0) || 0)}
                    </span>
                  </div>
                  <div className="border-t pt-4">
                    <div className="flex justify-between">
                      <span className="font-medium">Total Operational Costs</span>
                      <span className="text-xl font-bold">
                        {formatCurrency(roiData?.reduce((sum, v) => sum + v.total_expenses, 0) || 0)}
                      </span>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Fleet Assets Value</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Total Purchase Value</span>
                    <span className="font-bold">
                      {formatCurrency(roiData?.reduce((sum, v) => sum + (v.purchase_cost || 0), 0) || 0)}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Vehicles with Data</span>
                    <span className="font-bold">{roiData?.length || 0}</span>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>
      </Tabs>
    </div>
  )
}
