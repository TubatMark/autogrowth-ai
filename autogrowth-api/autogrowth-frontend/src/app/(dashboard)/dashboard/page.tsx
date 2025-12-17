'use client'

import { useQuery } from '@tanstack/react-query'
import { apiClient } from '@/lib/api'
import { useAuth } from '@/contexts/AuthContext'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { 
  Users, 
  Mail, 
  TrendingUp, 
  Activity,
  ArrowUpRight,
  ArrowDownRight
} from 'lucide-react'
import { Skeleton } from '@/components/ui/skeleton'

function MetricCard({ 
  title, 
  value, 
  change, 
  icon: Icon, 
  isLoading 
}: {
  title: string
  value: string | number
  change?: { value: number; isPositive: boolean }
  icon: any
  isLoading?: boolean
}) {
  if (isLoading) {
    return (
      <Card>
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium">
            <Skeleton className="h-4 w-20" />
          </CardTitle>
          <Skeleton className="h-4 w-4" />
        </CardHeader>
        <CardContent>
          <Skeleton className="h-8 w-16 mb-2" />
          <Skeleton className="h-3 w-24" />
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium">{title}</CardTitle>
        <Icon className="h-4 w-4 text-muted-foreground" />
      </CardHeader>
      <CardContent>
        <div className="text-2xl font-bold">{value}</div>
        {change && (
          <div className="flex items-center text-xs text-muted-foreground">
            {change.isPositive ? (
              <ArrowUpRight className="h-3 w-3 text-green-600 mr-1" />
            ) : (
              <ArrowDownRight className="h-3 w-3 text-red-600 mr-1" />
            )}
            <span className={change.isPositive ? 'text-green-600' : 'text-red-600'}>
              {Math.abs(change.value)}%
            </span>
            <span className="ml-1">from last week</span>
          </div>
        )}
      </CardContent>
    </Card>
  )
}

export default function DashboardPage() {
  const { user } = useAuth()

  const { data: dashboardStats, isLoading: statsLoading } = useQuery({
    queryKey: ['dashboard-stats'],
    queryFn: () => apiClient.getDashboardStats(),
    select: (response) => response.data,
  })

  const { data: weeklyReport, isLoading: reportLoading } = useQuery({
    queryKey: ['weekly-report'],
    queryFn: () => apiClient.getWeeklyReport(),
    select: (response) => response.data,
  })

  const metrics = [
    {
      title: 'Total Leads',
      value: dashboardStats?.recent_activity?.leads_added || 0,
      change: { value: 12, isPositive: true },
      icon: Users,
    },
    {
      title: 'Emails Sent',
      value: dashboardStats?.recent_activity?.emails_sent || 0,
      change: { value: 8, isPositive: true },
      icon: Mail,
    },
    {
      title: 'Replies Received',
      value: dashboardStats?.recent_activity?.replies_received || 0,
      change: { value: 15, isPositive: true },
      icon: TrendingUp,
    },
    {
      title: 'Active Campaigns',
      value: dashboardStats?.top_campaigns?.length || 0,
      change: { value: 3, isPositive: true },
      icon: Activity,
    },
  ]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600">
          Welcome back, {user?.email}. Here's what's happening with your marketing automation.
        </p>
      </div>

      {/* Plan Badge */}
      <div className="flex items-center space-x-2">
        <span className="text-sm text-gray-600">Current Plan:</span>
        <Badge variant="secondary" className="capitalize">
          {user?.plan} Plan
        </Badge>
      </div>

      {/* Metrics Grid */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {metrics.map((metric, index) => (
          <MetricCard
            key={index}
            title={metric.title}
            value={metric.value}
            change={metric.change}
            icon={metric.icon}
            isLoading={statsLoading}
          />
        ))}
      </div>

      {/* Usage Stats */}
      {user?.usage_stats && (
        <Card>
          <CardHeader>
            <CardTitle>Usage This Month</CardTitle>
            <CardDescription>
              Track your current usage against your plan limits
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <div className="space-y-1">
                  <p className="text-sm font-medium">Leads Imported</p>
                  <p className="text-xs text-muted-foreground">
                    {user.usage_stats.leads_imported} / {user.usage_stats.limits.leads_per_month === -1 ? '∞' : user.usage_stats.limits.leads_per_month}
                  </p>
                </div>
                <div className="w-32 bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-primary h-2 rounded-full" 
                    style={{ 
                      width: `${user.usage_stats.limits.leads_per_month === -1 ? 0 : (user.usage_stats.leads_imported / user.usage_stats.limits.leads_per_month) * 100}%` 
                    }}
                  />
                </div>
              </div>
              
              <div className="flex items-center justify-between">
                <div className="space-y-1">
                  <p className="text-sm font-medium">Emails Sent</p>
                  <p className="text-xs text-muted-foreground">
                    {user.usage_stats.emails_sent} / {user.usage_stats.limits.emails_per_month === -1 ? '∞' : user.usage_stats.limits.emails_per_month}
                  </p>
                </div>
                <div className="w-32 bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-primary h-2 rounded-full" 
                    style={{ 
                      width: `${user.usage_stats.limits.emails_per_month === -1 ? 0 : (user.usage_stats.emails_sent / user.usage_stats.limits.emails_per_month) * 100}%` 
                    }}
                  />
                </div>
              </div>
              
              <div className="flex items-center justify-between">
                <div className="space-y-1">
                  <p className="text-sm font-medium">API Calls</p>
                  <p className="text-xs text-muted-foreground">
                    {user.usage_stats.api_calls} / {user.usage_stats.limits.api_calls_per_month === -1 ? '∞' : user.usage_stats.limits.api_calls_per_month}
                  </p>
                </div>
                <div className="w-32 bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-primary h-2 rounded-full" 
                    style={{ 
                      width: `${user.usage_stats.limits.api_calls_per_month === -1 ? 0 : (user.usage_stats.api_calls / user.usage_stats.limits.api_calls_per_month) * 100}%` 
                    }}
                  />
                </div>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Top Campaigns */}
      {dashboardStats?.top_campaigns && dashboardStats.top_campaigns.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Top Performing Campaigns</CardTitle>
            <CardDescription>
              Your best performing campaigns this week
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {dashboardStats.top_campaigns.slice(0, 3).map((campaign: any, index: number) => (
                <div key={index} className="flex items-center justify-between p-4 border rounded-lg">
                  <div>
                    <p className="font-medium">{campaign.name}</p>
                    <p className="text-sm text-muted-foreground">
                      {campaign.emails_sent} emails sent
                    </p>
                  </div>
                  <div className="text-right">
                    <p className="font-medium">{campaign.replies} replies</p>
                    <p className="text-sm text-muted-foreground">
                      {campaign.reply_rate?.toFixed(1)}% reply rate
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Lead Sources */}
      {dashboardStats?.lead_sources && Object.keys(dashboardStats.lead_sources).length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Lead Sources</CardTitle>
            <CardDescription>
              Where your leads are coming from
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              {Object.entries(dashboardStats.lead_sources).map(([source, count]) => (
                <div key={source} className="flex items-center justify-between">
                  <span className="capitalize">{source.replace('_', ' ')}</span>
                  <Badge variant="outline">{count as number}</Badge>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
