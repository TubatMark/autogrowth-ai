"""
Views for campaigns app
"""
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.utils.decorators import method_decorator
from django_ratelimit.decorators import ratelimit
from django.db import transaction
from django.utils import timezone
from django.db.models import Count, Avg, Q

from .models import Campaign, CampaignLead, EmailTemplate, EmailSequence, EmailLog
from .serializers import (
    CampaignSerializer, CampaignCreateSerializer, CampaignLeadSerializer,
    EmailTemplateSerializer, EmailSequenceSerializer, EmailLogSerializer,
    GenerateEmailSerializer, SendEmailSerializer, CampaignStatsSerializer
)
from .tasks import generate_ai_email, send_email_task


class CampaignListView(generics.ListCreateAPIView):
    """
    List and create campaigns
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return CampaignCreateSerializer
        return CampaignSerializer
    
    def get_queryset(self):
        return Campaign.objects.filter(user=self.request.user).order_by('-created_at')
    
    def perform_create(self, serializer):
        campaign = serializer.save(user=self.request.user)
        
        # Add leads to campaign if provided
        lead_ids = serializer.validated_data.get('lead_ids', [])
        if lead_ids:
            from apps.leads.models import Lead
            leads = Lead.objects.filter(id__in=lead_ids, user=self.request.user)
            
            campaign_leads = []
            for lead in leads:
                campaign_leads.append(CampaignLead(campaign=campaign, lead=lead))
            
            CampaignLead.objects.bulk_create(campaign_leads)
            campaign.total_leads = len(campaign_leads)
            campaign.save(update_fields=['total_leads'])


class CampaignDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update, or delete a campaign
    """
    serializer_class = CampaignSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Campaign.objects.filter(user=self.request.user)


class CampaignLeadListView(generics.ListAPIView):
    """
    List leads in a campaign
    """
    serializer_class = CampaignLeadSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        campaign_id = self.kwargs['campaign_id']
        return CampaignLead.objects.filter(
            campaign_id=campaign_id,
            campaign__user=self.request.user
        ).select_related('lead')


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def add_leads_to_campaign(request, campaign_id):
    """
    Add leads to a campaign
    """
    try:
        campaign = Campaign.objects.get(id=campaign_id, user=request.user)
    except Campaign.DoesNotExist:
        return Response(
            {'error': 'Campaign not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    lead_ids = request.data.get('lead_ids', [])
    if not lead_ids:
        return Response(
            {'error': 'No lead IDs provided'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    from apps.leads.models import Lead
    leads = Lead.objects.filter(id__in=lead_ids, user=request.user)
    
    if not leads.exists():
        return Response(
            {'error': 'No valid leads found'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Create campaign lead assignments
    campaign_leads = []
    for lead in leads:
        campaign_lead, created = CampaignLead.objects.get_or_create(
            campaign=campaign,
            lead=lead
        )
        if created:
            campaign_leads.append(campaign_lead)
    
    campaign.total_leads = campaign.campaign_leads.count()
    campaign.save(update_fields=['total_leads'])
    
    return Response({
        'message': f'Added {len(campaign_leads)} leads to campaign',
        'added_count': len(campaign_leads)
    })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
@method_decorator(ratelimit(key='ip', rate='10/h', method='POST'))
def generate_email(request):
    """
    Generate AI email for a lead
    """
    serializer = GenerateEmailSerializer(data=request.data, context={'request': request})
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    lead_id = serializer.validated_data['lead_id']
    context = serializer.validated_data['context']
    template_type = serializer.validated_data['template_type']
    
    # Start async task
    task = generate_ai_email.delay(lead_id, context, template_type)
    
    return Response({
        'task_id': task.id,
        'status': 'processing',
        'message': 'Email generation started'
    }, status=status.HTTP_202_ACCEPTED)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
@method_decorator(ratelimit(key='ip', rate='50/h', method='POST'))
def send_email(request):
    """
    Send email to a lead
    """
    serializer = SendEmailSerializer(data=request.data, context={'request': request})
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    campaign_id = serializer.validated_data['campaign_id']
    lead_id = serializer.validated_data['lead_id']
    subject = serializer.validated_data['subject']
    content = serializer.validated_data['content']
    
    # Check if user can send more emails
    if not request.user.can_send_emails(1):
        return Response(
            {'error': 'You have reached your monthly email limit'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Start async task
    task = send_email_task.delay(campaign_id, lead_id, subject, content)
    
    return Response({
        'task_id': task.id,
        'status': 'processing',
        'message': 'Email sending started'
    }, status=status.HTTP_202_ACCEPTED)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def email_logs(request):
    """
    Get email logs for user
    """
    logs = EmailLog.objects.filter(user=request.user).order_by('-sent_at')
    
    # Filter by campaign
    campaign_id = request.query_params.get('campaign_id')
    if campaign_id:
        logs = logs.filter(campaign_id=campaign_id)
    
    # Filter by status
    status_filter = request.query_params.get('status')
    if status_filter:
        logs = logs.filter(status=status_filter)
    
    # Pagination
    from rest_framework.pagination import PageNumberPagination
    paginator = PageNumberPagination()
    paginated_logs = paginator.paginate_queryset(logs, request)
    
    serializer = EmailLogSerializer(paginated_logs, many=True)
    return paginator.get_paginated_response(serializer.data)


class EmailTemplateListView(generics.ListCreateAPIView):
    """
    List and create email templates
    """
    serializer_class = EmailTemplateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return EmailTemplate.objects.filter(user=self.request.user).order_by('-created_at')
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class EmailTemplateDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update, or delete an email template
    """
    serializer_class = EmailTemplateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return EmailTemplate.objects.filter(user=self.request.user)


class EmailSequenceListView(generics.ListCreateAPIView):
    """
    List and create email sequences
    """
    serializer_class = EmailSequenceSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return EmailSequence.objects.filter(user=self.request.user).order_by('-created_at')
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class EmailSequenceDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update, or delete an email sequence
    """
    serializer_class = EmailSequenceSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return EmailSequence.objects.filter(user=self.request.user)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def campaign_stats(request):
    """
    Get campaign statistics for user
    """
    user = request.user
    campaigns = Campaign.objects.filter(user=user)
    email_logs = EmailLog.objects.filter(user=user)
    
    # Basic stats
    total_campaigns = campaigns.count()
    active_campaigns = campaigns.filter(status='active').count()
    total_emails_sent = email_logs.count()
    total_replies = email_logs.filter(status='replied').count()
    
    # Calculate rates
    delivered_emails = email_logs.filter(status__in=['delivered', 'opened', 'clicked', 'replied'])
    opened_emails = email_logs.filter(status__in=['opened', 'clicked', 'replied'])
    
    average_open_rate = 0
    if delivered_emails.count() > 0:
        average_open_rate = (opened_emails.count() / delivered_emails.count()) * 100
    
    average_reply_rate = 0
    if total_emails_sent > 0:
        average_reply_rate = (total_replies / total_emails_sent) * 100
    
    # Campaigns by status
    campaigns_by_status = {}
    for status_choice in Campaign.STATUS_CHOICES:
        count = campaigns.filter(status=status_choice[0]).count()
        campaigns_by_status[status_choice[0]] = count
    
    # This month stats
    this_month = timezone.now().replace(day=1)
    emails_this_month = email_logs.filter(sent_at__gte=this_month).count()
    replies_this_month = email_logs.filter(
        sent_at__gte=this_month,
        status='replied'
    ).count()
    
    stats = {
        'total_campaigns': total_campaigns,
        'active_campaigns': active_campaigns,
        'total_emails_sent': total_emails_sent,
        'total_replies': total_replies,
        'average_open_rate': round(average_open_rate, 2),
        'average_reply_rate': round(average_reply_rate, 2),
        'campaigns_by_status': campaigns_by_status,
        'emails_sent_this_month': emails_this_month,
        'replies_this_month': replies_this_month,
    }
    
    serializer = CampaignStatsSerializer(stats)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def start_campaign(request, campaign_id):
    """
    Start a campaign
    """
    try:
        campaign = Campaign.objects.get(id=campaign_id, user=request.user)
    except Campaign.DoesNotExist:
        return Response(
            {'error': 'Campaign not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if campaign.status != 'draft':
        return Response(
            {'error': 'Campaign is not in draft status'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    campaign.status = 'active'
    campaign.started_at = timezone.now()
    campaign.save(update_fields=['status', 'started_at'])
    
    return Response({'message': 'Campaign started successfully'})


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def pause_campaign(request, campaign_id):
    """
    Pause a campaign
    """
    try:
        campaign = Campaign.objects.get(id=campaign_id, user=request.user)
    except Campaign.DoesNotExist:
        return Response(
            {'error': 'Campaign not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if campaign.status != 'active':
        return Response(
            {'error': 'Campaign is not active'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    campaign.status = 'paused'
    campaign.save(update_fields=['status'])
    
    return Response({'message': 'Campaign paused successfully'})
