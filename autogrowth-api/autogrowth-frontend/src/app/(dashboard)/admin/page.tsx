'use client'

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { apiClient } from '@/lib/api'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { 
  Users, 
  Mail, 
  BarChart3, 
  Shield, 
  ShieldOff,
  MoreHorizontal,
  Eye,
  Search
} from 'lucide-react'
import { toast } from 'sonner'
import { Skeleton } from '@/components/ui/skeleton'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu'

export default function AdminPage() {
  const [searchTerm, setSearchTerm] = useState('')
  const queryClient = useQueryClient()

  const { data: usersData, isLoading: usersLoading } = useQuery({
    queryKey: ['admin-users', { search: searchTerm }],
    queryFn: () => apiClient.getUsers(),
    select: (response) => response.data,
  })

  const { data: systemStats, isLoading: statsLoading } = useQuery({
    queryKey: ['admin-system-stats'],
    queryFn: () => apiClient.getSystemStats(),
    select: (response) => response.data,
  })

  const suspendUserMutation = useMutation({
    mutationFn: (userId: string) => apiClient.suspendUser(userId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['admin-users'] })
      toast.success('User suspended successfully!')
    },
    onError: (error: any) => {
      toast.error(error.message || 'Failed to suspend user')
    },
  })

  const unsuspendUserMutation = useMutation({
    mutationFn: (userId: string) => apiClient.unsuspendUser(userId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['admin-users'] })
      toast.success('User unsuspended successfully!')
    },
    onError: (error: any) => {
      toast.error(error.message || 'Failed to unsuspend user')
    },
  })

  const handleSuspendUser = (userId: string) => {
    if (confirm('Are you sure you want to suspend this user?')) {
      suspendUserMutation.mutate(userId)
    }
  }

  const handleUnsuspendUser = (userId: string) => {
    if (confirm('Are you sure you want to unsuspend this user?')) {
      unsuspendUserMutation.mutate(userId)
    }
  }

  const getPlanBadge = (plan: string) => {
    const variants: Record<string, any> = {
      starter: 'outline',
      growth: 'default',
      scale: 'secondary',
    }
    return <Badge variant={variants[plan] || 'outline'} className="capitalize">{plan}</Badge>
  }

  const getStatusBadge = (isSuspended: boolean) => {
    return isSuspended ? (
      <Badge variant="destructive">Suspended</Badge>
    ) : (
      <Badge variant="default">Active</Badge>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Admin Panel</h1>
        <p className="text-gray-600">Manage users and monitor system performance</p>
      </div>

      {/* System Stats */}
      {systemStats && (
        <div className="grid gap-4 md:grid-cols-4">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Total Users</CardTitle>
              <Users className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{systemStats.users?.total || 0}</div>
              <p className="text-xs text-muted-foreground">
                {systemStats.users?.new_this_month || 0} new this month
              </p>
            </CardContent>
          </Card>
          
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Active Users</CardTitle>
              <Shield className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{systemStats.users?.active || 0}</div>
              <p className="text-xs text-muted-foreground">
                {systemStats.users?.suspended || 0} suspended
              </p>
            </CardContent>
          </Card>
          
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Total Leads</CardTitle>
              <BarChart3 className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{systemStats.usage?.total_leads || 0}</div>
              <p className="text-xs text-muted-foreground">
                {systemStats.usage?.leads_this_month || 0} this month
              </p>
            </CardContent>
          </Card>
          
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Total Emails</CardTitle>
              <Mail className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{systemStats.usage?.total_emails || 0}</div>
              <p className="text-xs text-muted-foreground">
                {systemStats.usage?.emails_this_month || 0} this month
              </p>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Plan Distribution */}
      {systemStats?.plan_distribution && (
        <Card>
          <CardHeader>
            <CardTitle>Plan Distribution</CardTitle>
            <CardDescription>User distribution across different plans</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid gap-4 md:grid-cols-3">
              {Object.entries(systemStats.plan_distribution).map(([plan, count]) => (
                <div key={plan} className="flex items-center justify-between p-4 border rounded-lg">
                  <div>
                    <p className="font-medium capitalize">{plan} Plan</p>
                    <p className="text-sm text-muted-foreground">
                      {count as number} users
                    </p>
                  </div>
                  <Badge variant="outline" className="capitalize">
                    {plan}
                  </Badge>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Top Users */}
      {systemStats?.top_users && systemStats.top_users.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Top Active Users</CardTitle>
            <CardDescription>Users with the most activity</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {systemStats.top_users.slice(0, 5).map((user: any, index: number) => (
                <div key={index} className="flex items-center justify-between p-4 border rounded-lg">
                  <div className="flex items-center space-x-4">
                    <div className="w-8 h-8 bg-primary rounded-full flex items-center justify-center text-white text-sm font-bold">
                      {index + 1}
                    </div>
                    <div>
                      <p className="font-medium">{user.email}</p>
                      <p className="text-sm text-muted-foreground">
                        {user.plan} Plan
                      </p>
                    </div>
                  </div>
                  <div className="text-right">
                    <p className="font-medium">{user.leads} leads</p>
                    <p className="text-sm text-muted-foreground">
                      {user.emails} emails
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* User Management */}
      <Card>
        <CardHeader>
          <CardTitle>User Management</CardTitle>
          <CardDescription>Manage all users in the system</CardDescription>
        </CardHeader>
        <CardContent>
          {/* Search */}
          <div className="mb-4">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
              <Input
                placeholder="Search users..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="pl-10"
              />
            </div>
          </div>

          {usersLoading ? (
            <div className="space-y-4">
              {[...Array(5)].map((_, i) => (
                <div key={i} className="flex items-center space-x-4">
                  <Skeleton className="h-12 w-12 rounded-full" />
                  <div className="space-y-2">
                    <Skeleton className="h-4 w-[200px]" />
                    <Skeleton className="h-4 w-[160px]" />
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>User</TableHead>
                  <TableHead>Plan</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Leads</TableHead>
                  <TableHead>Campaigns</TableHead>
                  <TableHead>Emails Sent</TableHead>
                  <TableHead>Created</TableHead>
                  <TableHead className="w-[50px]"></TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {usersData?.results?.map((user: any) => (
                  <TableRow key={user.id}>
                    <TableCell>
                      <div>
                        <p className="font-medium">{user.email}</p>
                        <p className="text-sm text-muted-foreground">{user.username}</p>
                      </div>
                    </TableCell>
                    <TableCell>{getPlanBadge(user.plan)}</TableCell>
                    <TableCell>{getStatusBadge(user.is_suspended)}</TableCell>
                    <TableCell>{user.leads_count}</TableCell>
                    <TableCell>{user.campaigns_count}</TableCell>
                    <TableCell>{user.emails_sent}</TableCell>
                    <TableCell>
                      {new Date(user.created_at).toLocaleDateString()}
                    </TableCell>
                    <TableCell>
                      <DropdownMenu>
                        <DropdownMenuTrigger asChild>
                          <Button variant="ghost" size="icon">
                            <MoreHorizontal className="h-4 w-4" />
                          </Button>
                        </DropdownMenuTrigger>
                        <DropdownMenuContent align="end">
                          <DropdownMenuItem>
                            <Eye className="h-4 w-4 mr-2" />
                            View Details
                          </DropdownMenuItem>
                          {user.is_suspended ? (
                            <DropdownMenuItem onClick={() => handleUnsuspendUser(user.id)}>
                              <Shield className="h-4 w-4 mr-2" />
                              Unsuspend
                            </DropdownMenuItem>
                          ) : (
                            <DropdownMenuItem 
                              onClick={() => handleSuspendUser(user.id)}
                              className="text-red-600"
                            >
                              <ShieldOff className="h-4 w-4 mr-2" />
                              Suspend
                            </DropdownMenuItem>
                          )}
                        </DropdownMenuContent>
                      </DropdownMenu>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
