import { Truck, Users, Route, AlertTriangle, TrendingUp, Clock, Wrench, FileWarning } from 'lucide-react'
import { useDashboardKPIs, useAlerts } from '@/hooks'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { PageLoader } from '@/components/common'
import { cn } from '@/lib/utils'

export function DashboardPage() {
  const { data: kpis, isLoading: kpisLoading } = useDashboardKPIs()
  const { data: alertsData, isLoading: alertsLoading } = useAlerts()

  if (kpisLoading) {
    return <PageLoader />
  }

  const kpiCards = [
    {
      title: 'Total Vehicles',
      value: kpis?.total_vehicles || 0,
      subtitle: `${kpis?.available_vehicles || 0} available`,
      icon: Truck,
      color: 'text-blue-600',
      bgColor: 'bg-blue-100',
    },
    {
      title: 'Active Trips',
      value: kpis?.active_trips || 0,
      subtitle: `${kpis?.pending_trips || 0} pending`,
      icon: Route,
      color: 'text-green-600',
      bgColor: 'bg-green-100',
    },
    {
      title: 'Total Drivers',
      value: kpis?.total_drivers || 0,
      subtitle: `${kpis?.available_drivers || 0} available`,
      icon: Users,
      color: 'text-purple-600',
      bgColor: 'bg-purple-100',
    },
    {
      title: 'Utilization Rate',
      value: `${kpis?.utilization_rate || 0}%`,
      subtitle: `${kpis?.on_trip_vehicles || 0} vehicles on trip`,
      icon: TrendingUp,
      color: 'text-orange-600',
      bgColor: 'bg-orange-100',
    },
  ]

  const statusCards = [
    {
      title: 'In Shop',
      value: kpis?.in_shop_vehicles || 0,
      icon: Wrench,
      color: 'text-yellow-600',
    },
    {
      title: 'Completed Today',
      value: kpis?.completed_trips_today || 0,
      icon: Clock,
      color: 'text-green-600',
    },
    {
      title: 'Maintenance Alerts',
      value: kpis?.maintenance_alerts || 0,
      icon: AlertTriangle,
      color: 'text-red-600',
    },
    {
      title: 'License Alerts',
      value: kpis?.license_expiry_alerts || 0,
      icon: FileWarning,
      color: 'text-orange-600',
    },
  ]

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Command Center</h1>
        <p className="text-muted-foreground">Fleet overview and key metrics</p>
      </div>

      {/* Main KPI Cards */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {kpiCards.map((kpi) => (
          <Card key={kpi.title}>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">
                {kpi.title}
              </CardTitle>
              <div className={cn('rounded-full p-2', kpi.bgColor)}>
                <kpi.icon className={cn('h-4 w-4', kpi.color)} />
              </div>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{kpi.value}</div>
              <p className="text-xs text-muted-foreground">{kpi.subtitle}</p>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Status Cards */}
      <div className="grid gap-4 md:grid-cols-4">
        {statusCards.map((status) => (
          <Card key={status.title}>
            <CardContent className="flex items-center gap-4 pt-6">
              <status.icon className={cn('h-8 w-8', status.color)} />
              <div>
                <p className="text-2xl font-bold">{status.value}</p>
                <p className="text-sm text-muted-foreground">{status.title}</p>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Alerts Section */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <AlertTriangle className="h-5 w-5 text-yellow-600" />
            Active Alerts
          </CardTitle>
        </CardHeader>
        <CardContent>
          {alertsLoading ? (
            <p className="text-muted-foreground">Loading alerts...</p>
          ) : alertsData?.alerts.length === 0 ? (
            <p className="text-muted-foreground">No active alerts</p>
          ) : (
            <div className="space-y-3">
              {alertsData?.alerts.slice(0, 5).map((alert, index) => (
                <div
                  key={index}
                  className={cn(
                    'flex items-center justify-between rounded-lg border p-3',
                    alert.severity === 'high' && 'border-red-200 bg-red-50',
                    alert.severity === 'medium' && 'border-yellow-200 bg-yellow-50',
                    alert.severity === 'low' && 'border-blue-200 bg-blue-50'
                  )}
                >
                  <div>
                    <p className="font-medium">{alert.entity_name}</p>
                    <p className="text-sm text-muted-foreground">{alert.message}</p>
                  </div>
                  <span
                    className={cn(
                      'rounded-full px-2 py-1 text-xs font-medium',
                      alert.severity === 'high' && 'bg-red-100 text-red-800',
                      alert.severity === 'medium' && 'bg-yellow-100 text-yellow-800',
                      alert.severity === 'low' && 'bg-blue-100 text-blue-800'
                    )}
                  >
                    {alert.severity}
                  </span>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
