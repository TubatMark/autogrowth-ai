'use client'

import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { apiClient } from '@/lib/api'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { 
  Plus, 
  Mail, 
  Play, 
  Pause, 
  MoreHorizontal,
  Eye,
  Edit,
  Trash2,
  Send,
  Bot
} from 'lucide-react'
import { toast } from 'sonner'
import { Skeleton } from '@/components/ui/skeleton'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu'

function CreateCampaignDialog({ onClose }: { onClose: () => void }) {
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    subject_line: '',
    email_template: '',
    lead_ids: [] as string[],
  })
  const [isLoading, setIsLoading] = useState(false)
  const queryClient = useQueryClient()

  const { data: leadsData } = useQuery({
    queryKey: ['leads'],
    queryFn: () => apiClient.getLeads(),
    select: (response) => response.data,
  })

  const createCampaignMutation = useMutation({
    mutationFn: (data: any) => apiClient.createCampaign(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['campaigns'] })
      toast.success('Campaign created successfully!')
      onClose()
    },
    onError: (error: any) => {
      toast.error(error.message || 'Failed to create campaign')
    },
  })

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setIsLoading(true)
    try {
      await createCampaignMutation.mutateAsync(formData)
    } finally {
      setIsLoading(false)
    }
  }

  const toggleLead = (leadId: string) => {
    setFormData(prev => ({
      ...prev,
      lead_ids: prev.lead_ids.includes(leadId)
        ? prev.lead_ids.filter(id => id !== leadId)
        : [...prev.lead_ids, leadId]
    }))
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <Card className="w-full max-w-4xl max-h-[90vh] overflow-y-auto">
        <CardHeader>
          <CardTitle>Create New Campaign</CardTitle>
          <CardDescription>Set up a new email campaign</CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="text-sm font-medium">Campaign Name *</label>
                <Input
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  required
                />
              </div>
              <div>
                <label className="text-sm font-medium">Subject Line *</label>
                <Input
                  value={formData.subject_line}
                  onChange={(e) => setFormData({ ...formData, subject_line: e.target.value })}
                  required
                />
              </div>
            </div>
            
            <div>
              <label className="text-sm font-medium">Description</label>
              <textarea
                className="flex min-h-[80px] w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
                value={formData.description}
                onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                placeholder="Describe your campaign..."
              />
            </div>

            <div>
              <label className="text-sm font-medium">Email Template *</label>
              <textarea
                className="flex min-h-[200px] w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
                value={formData.email_template}
                onChange={(e) => setFormData({ ...formData, email_template: e.target.value })}
                placeholder="Write your email template here..."
                required
              />
            </div>

            <div>
              <label className="text-sm font-medium">Select Leads</label>
              <div className="max-h-40 overflow-y-auto border rounded-md p-2 space-y-2">
                {leadsData?.results?.map((lead: any) => (
                  <div key={lead.id} className="flex items-center space-x-2">
                    <input
                      type="checkbox"
                      id={lead.id}
                      checked={formData.lead_ids.includes(lead.id)}
                      onChange={() => toggleLead(lead.id)}
                      className="rounded border-gray-300"
                    />
                    <label htmlFor={lead.id} className="text-sm">
                      {lead.name} ({lead.email})
                    </label>
                  </div>
                ))}
              </div>
              <p className="text-xs text-muted-foreground mt-1">
                {formData.lead_ids.length} leads selected
              </p>
            </div>

            <div className="flex space-x-2">
              <Button type="submit" disabled={isLoading} className="flex-1">
                {isLoading ? 'Creating...' : 'Create Campaign'}
              </Button>
              <Button type="button" variant="outline" onClick={onClose}>
                Cancel
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>
    </div>
  )
}

function GenerateEmailDialog({ 
  leadId, 
  onClose 
}: { 
  leadId: string
  onClose: () => void 
}) {
  const [context, setContext] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [generatedEmail, setGeneratedEmail] = useState<{ subject: string; content: string } | null>(null)

  const generateMutation = useMutation({
    mutationFn: (data: any) => apiClient.generateEmail(data),
    onSuccess: (response) => {
      if (response.data) {
        setGeneratedEmail(response.data)
        toast.success('Email generated successfully!')
      }
    },
    onError: (error: any) => {
      toast.error(error.message || 'Failed to generate email')
    },
  })

  const handleGenerate = async () => {
    setIsLoading(true)
    try {
      await generateMutation.mutateAsync({
        lead_id: leadId,
        context,
        template_type: 'cold_outreach'
      })
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <Card className="w-full max-w-2xl">
        <CardHeader>
          <CardTitle>Generate AI Email</CardTitle>
          <CardDescription>Let AI create a personalized email for this lead</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <label className="text-sm font-medium">Context</label>
            <textarea
              className="flex min-h-[100px] w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
              value={context}
              onChange={(e) => setContext(e.target.value)}
              placeholder="Provide context about your product/service, target audience, or campaign goals..."
            />
          </div>

          {!generatedEmail ? (
            <Button onClick={handleGenerate} disabled={isLoading} className="w-full">
              <Bot className="h-4 w-4 mr-2" />
              {isLoading ? 'Generating...' : 'Generate Email'}
            </Button>
          ) : (
            <div className="space-y-4">
              <div>
                <label className="text-sm font-medium">Subject Line</label>
                <Input value={generatedEmail.subject} readOnly />
              </div>
              <div>
                <label className="text-sm font-medium">Email Content</label>
                <textarea
                  className="flex min-h-[200px] w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background"
                  value={generatedEmail.content}
                  readOnly
                />
              </div>
              <div className="flex space-x-2">
                <Button className="flex-1">
                  <Send className="h-4 w-4 mr-2" />
                  Send Email
                </Button>
                <Button variant="outline" onClick={() => setGeneratedEmail(null)}>
                  Generate New
                </Button>
              </div>
            </div>
          )}

          <Button variant="outline" onClick={onClose} className="w-full">
            Close
          </Button>
        </CardContent>
      </Card>
    </div>
  )
}

export default function CampaignsPage() {
  const [showCreateDialog, setShowCreateDialog] = useState(false)
  const [selectedLeadId, setSelectedLeadId] = useState<string | null>(null)

  const { data: campaignsData, isLoading } = useQuery({
    queryKey: ['campaigns'],
    queryFn: () => apiClient.getCampaigns(),
    select: (response) => response.data,
  })

  const { data: stats } = useQuery({
    queryKey: ['campaign-stats'],
    queryFn: () => apiClient.getCampaignStats(),
    select: (response) => response.data,
  })

  const deleteCampaignMutation = useMutation({
    mutationFn: (id: string) => apiClient.deleteCampaign(id),
    onSuccess: () => {
      toast.success('Campaign deleted successfully!')
    },
    onError: (error: any) => {
      toast.error(error.message || 'Failed to delete campaign')
    },
  })

  const handleDeleteCampaign = (id: string) => {
    if (confirm('Are you sure you want to delete this campaign?')) {
      deleteCampaignMutation.mutate(id)
    }
  }

  const getStatusBadge = (status: string) => {
    const variants: Record<string, any> = {
      draft: 'outline',
      active: 'default',
      paused: 'secondary',
      completed: 'default',
      cancelled: 'destructive',
    }
    return <Badge variant={variants[status] || 'outline'}>{status}</Badge>
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Campaigns</h1>
          <p className="text-gray-600">Manage your email campaigns</p>
        </div>
        <div className="mt-4 sm:mt-0">
          <Button onClick={() => setShowCreateDialog(true)}>
            <Plus className="h-4 w-4 mr-2" />
            Create Campaign
          </Button>
        </div>
      </div>

      {/* Stats Cards */}
      {stats && (
        <div className="grid gap-4 md:grid-cols-4">
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium">Total Campaigns</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats.total_campaigns}</div>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium">Active</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats.active_campaigns}</div>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium">Emails Sent</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats.total_emails_sent}</div>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium">Reply Rate</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats.average_reply_rate?.toFixed(1)}%</div>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Campaigns Table */}
      <Card>
        <CardHeader>
          <CardTitle>All Campaigns</CardTitle>
          <CardDescription>
            {campaignsData?.length || 0} total campaigns
          </CardDescription>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="space-y-4">
              {[...Array(3)].map((_, i) => (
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
                  <TableHead>Name</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Leads</TableHead>
                  <TableHead>Emails Sent</TableHead>
                  <TableHead>Replies</TableHead>
                  <TableHead>Reply Rate</TableHead>
                  <TableHead>Created</TableHead>
                  <TableHead className="w-[50px]"></TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {campaignsData?.map((campaign: any) => (
                  <TableRow key={campaign.id}>
                    <TableCell className="font-medium">{campaign.name}</TableCell>
                    <TableCell>{getStatusBadge(campaign.status)}</TableCell>
                    <TableCell>{campaign.leads_count}</TableCell>
                    <TableCell>{campaign.emails_sent}</TableCell>
                    <TableCell>{campaign.replies_received}</TableCell>
                    <TableCell>
                      {campaign.metrics?.reply_rate?.toFixed(1)}%
                    </TableCell>
                    <TableCell>
                      {new Date(campaign.created_at).toLocaleDateString()}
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
                            View
                          </DropdownMenuItem>
                          <DropdownMenuItem>
                            <Edit className="h-4 w-4 mr-2" />
                            Edit
                          </DropdownMenuItem>
                          <DropdownMenuItem>
                            <Play className="h-4 w-4 mr-2" />
                            Start
                          </DropdownMenuItem>
                          <DropdownMenuItem>
                            <Pause className="h-4 w-4 mr-2" />
                            Pause
                          </DropdownMenuItem>
                          <DropdownMenuItem 
                            className="text-red-600"
                            onClick={() => handleDeleteCampaign(campaign.id)}
                          >
                            <Trash2 className="h-4 w-4 mr-2" />
                            Delete
                          </DropdownMenuItem>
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

      {/* Dialogs */}
      {showCreateDialog && (
        <CreateCampaignDialog onClose={() => setShowCreateDialog(false)} />
      )}
      {selectedLeadId && (
        <GenerateEmailDialog 
          leadId={selectedLeadId} 
          onClose={() => setSelectedLeadId(null)} 
        />
      )}
    </div>
  )
}
