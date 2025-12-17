'use client'

import { useQuery } from '@tanstack/react-query'
import { apiClient } from '@/lib/api'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { 
  Download, 
  FileText, 
  BarChart3,
  TrendingUp,
  Users,
  Mail,
  MessageSquare
} from 'lucide-react'
import { toast } from 'sonner'
import { Skeleton } from '@/components/ui/skeleton'
import { 
  LineChart, 
  Line, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell
} from 'recharts'

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884D8']

export default function ReportsPage() {
  const { data: weeklyReport, isLoading: reportLoading } = useQuery({
    queryKey: ['weekly-report'],
    queryFn: () => apiClient.getWeeklyReport(),
    select: (response) => response.data,
  })

  const { data: dashboardStats, isLoading: statsLoading } = useQuery({
    queryKey: ['dashboard-stats'],
    queryFn: () => apiClient.getDashboardStats(),
    select: (response) => response.data,
  })

  const handleExportReport = async (format: 'csv' | 'pdf') => {
    try {
      const response = await apiClient.exportReport(format)
      if (response.data) {
        // Create download link
        const blob = new Blob([response.data], { 
          type: format === 'pdf' ? 'application/pdf' : 'text/csv' 
        })
        const url = window.URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = `autogrowth-report.${format}`
        document.body.appendChild(a)
        a.click()
        window.URL.revokeObjectURL(url)
        document.body.removeChild(a)
        toast.success(`${format.toUpperCase()} report downloaded!`)
      }
    } catch (error) {
      toast.error('Failed to export report')
    }
  }

  // Sample data for charts (replace with real data from API)
  const emailPerformanceData = [
    { name: 'Mon', sent: 45, delivered: 42, opened: 28, clicked: 8, replied: 3 },
    { name: 'Tue', sent: 52, delivered: 48, opened: 32, clicked: 12, replied: 5 },
    { name: 'Wed', sent: 38, delivered: 35, opened: 24, clicked: 7, replied: 2 },
    { name: 'Thu', sent: 61, delivered: 58, opened: 41, clicked: 15, replied: 8 },
    { name: 'Fri', sent: 47, delivered: 44, opened: 29, clicked: 9, replied: 4 },
    { name: 'Sat', sent: 23, delivered: 21, opened: 14, clicked: 4, replied: 1 },
    { name: 'Sun', sent: 19, delivered: 18, opened: 12, clicked: 3, replied: 1 },
  ]

  const leadSourceData = [
    { name: 'Manual Import', value: 45, color: '#0088FE' },
    { name: 'CSV Upload', value: 32, color: '#00C49F' },
    { name: 'Web Scraping', value: 23, color: '#FFBB28' },
    { name: 'API Import', value: 15, color: '#FF8042' },
  ]

  const campaignPerformanceData = [
    { name: 'Cold Outreach', sent: 240, replies: 18, rate: 7.5 },
    { name: 'Follow Up', sent: 180, replies: 24, rate: 13.3 },
    { name: 'Introduction', sent: 95, replies: 12, rate: 12.6 },
    { name: 'Partnership', sent: 67, replies: 8, rate: 11.9 },
  ]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Reports</h1>
          <p className="text-gray-600">Analytics and insights for your marketing campaigns</p>
        </div>
        <div className="flex space-x-2 mt-4 sm:mt-0">
          <Button variant="outline" onClick={() => handleExportReport('csv')}>
            <Download className="h-4 w-4 mr-2" />
            Export CSV
          </Button>
          <Button variant="outline" onClick={() => handleExportReport('pdf')}>
            <FileText className="h-4 w-4 mr-2" />
            Export PDF
          </Button>
        </div>
      </div>

      {/* Weekly Summary */}
      {weeklyReport && (
        <div className="grid gap-4 md:grid-cols-4">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Leads Added</CardTitle>
              <Users className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{weeklyReport.leads?.added || 0}</div>
              <p className="text-xs text-muted-foreground">
                This week
              </p>
            </CardContent>
          </Card>
          
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Emails Sent</CardTitle>
              <Mail className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{weeklyReport.emails?.sent || 0}</div>
              <p className="text-xs text-muted-foreground">
                This week
              </p>
            </CardContent>
          </Card>
          
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Replies</CardTitle>
              <MessageSquare className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{weeklyReport.emails?.replies || 0}</div>
              <p className="text-xs text-muted-foreground">
                This week
              </p>
            </CardContent>
          </Card>
          
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Reply Rate</CardTitle>
              <TrendingUp className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{weeklyReport.emails?.reply_rate?.toFixed(1) || 0}%</div>
              <p className="text-xs text-muted-foreground">
                This week
              </p>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Email Performance Chart */}
      <Card>
        <CardHeader>
          <CardTitle>Email Performance</CardTitle>
          <CardDescription>Daily email metrics for the past week</CardDescription>
        </CardHeader>
        <CardContent>
          {reportLoading ? (
            <Skeleton className="h-[300px] w-full" />
          ) : (
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={emailPerformanceData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Line type="monotone" dataKey="sent" stroke="#8884d8" strokeWidth={2} />
                <Line type="monotone" dataKey="delivered" stroke="#82ca9d" strokeWidth={2} />
                <Line type="monotone" dataKey="opened" stroke="#ffc658" strokeWidth={2} />
                <Line type="monotone" dataKey="clicked" stroke="#ff7300" strokeWidth={2} />
                <Line type="monotone" dataKey="replied" stroke="#00ff00" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          )}
        </CardContent>
      </Card>

      <div className="grid gap-6 md:grid-cols-2">
        {/* Lead Sources */}
        <Card>
          <CardHeader>
            <CardTitle>Lead Sources</CardTitle>
            <CardDescription>Distribution of leads by source</CardDescription>
          </CardHeader>
          <CardContent>
            {statsLoading ? (
              <Skeleton className="h-[250px] w-full" />
            ) : (
              <ResponsiveContainer width="100%" height={250}>
                <PieChart>
                  <Pie
                    data={leadSourceData}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                    outerRadius={80}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {leadSourceData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            )}
          </CardContent>
        </Card>

        {/* Campaign Performance */}
        <Card>
          <CardHeader>
            <CardTitle>Campaign Performance</CardTitle>
            <CardDescription>Reply rates by campaign type</CardDescription>
          </CardHeader>
          <CardContent>
            {statsLoading ? (
              <Skeleton className="h-[250px] w-full" />
            ) : (
              <ResponsiveContainer width="100%" height={250}>
                <BarChart data={campaignPerformanceData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="rate" fill="#8884d8" />
                </BarChart>
              </ResponsiveContainer>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Top Campaigns */}
      {dashboardStats?.top_campaigns && dashboardStats.top_campaigns.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Top Performing Campaigns</CardTitle>
            <CardDescription>Your best campaigns this week</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {dashboardStats.top_campaigns.slice(0, 5).map((campaign: any, index: number) => (
                <div key={index} className="flex items-center justify-between p-4 border rounded-lg">
                  <div className="flex items-center space-x-4">
                    <div className="w-8 h-8 bg-primary rounded-full flex items-center justify-center text-white text-sm font-bold">
                      {index + 1}
                    </div>
                    <div>
                      <p className="font-medium">{campaign.name}</p>
                      <p className="text-sm text-muted-foreground">
                        {campaign.emails_sent} emails sent
                      </p>
                    </div>
                  </div>
                  <div className="text-right">
                    <p className="font-medium">{campaign.replies} replies</p>
                    <Badge variant="outline">
                      {campaign.reply_rate?.toFixed(1)}% reply rate
                    </Badge>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Usage Summary */}
      {weeklyReport?.usage && (
        <Card>
          <CardHeader>
            <CardTitle>Usage Summary</CardTitle>
            <CardDescription>Your current usage against plan limits</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <div className="space-y-1">
                  <p className="text-sm font-medium">Leads Imported This Month</p>
                  <p className="text-xs text-muted-foreground">
                    {weeklyReport.usage.leads_imported_this_month} / {weeklyReport.usage.limits.leads_per_month === -1 ? '∞' : weeklyReport.usage.limits.leads_per_month}
                  </p>
                </div>
                <div className="w-32 bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-primary h-2 rounded-full" 
                    style={{ 
                      width: `${weeklyReport.usage.limits.leads_per_month === -1 ? 0 : (weeklyReport.usage.leads_imported_this_month / weeklyReport.usage.limits.leads_per_month) * 100}%` 
                    }}
                  />
                </div>
              </div>
              
              <div className="flex items-center justify-between">
                <div className="space-y-1">
                  <p className="text-sm font-medium">Emails Sent This Month</p>
                  <p className="text-xs text-muted-foreground">
                    {weeklyReport.usage.emails_sent_this_month} / {weeklyReport.usage.limits.emails_per_month === -1 ? '∞' : weeklyReport.usage.limits.emails_per_month}
                  </p>
                </div>
                <div className="w-32 bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-primary h-2 rounded-full" 
                    style={{ 
                      width: `${weeklyReport.usage.limits.emails_per_month === -1 ? 0 : (weeklyReport.usage.emails_sent_this_month / weeklyReport.usage.limits.emails_per_month) * 100}%` 
                    }}
                  />
                </div>
              </div>
              
              <div className="flex items-center justify-between">
                <div className="space-y-1">
                  <p className="text-sm font-medium">API Calls This Month</p>
                  <p className="text-xs text-muted-foreground">
                    {weeklyReport.usage.api_calls_this_month} / {weeklyReport.usage.limits.api_calls_per_month === -1 ? '∞' : weeklyReport.usage.limits.api_calls_per_month}
                  </p>
                </div>
                <div className="w-32 bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-primary h-2 rounded-full" 
                    style={{ 
                      width: `${weeklyReport.usage.limits.api_calls_per_month === -1 ? 0 : (weeklyReport.usage.api_calls_this_month / weeklyReport.usage.limits.api_calls_per_month) * 100}%` 
                    }}
                  />
                </div>
              </div>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
