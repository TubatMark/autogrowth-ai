"""
Views for leads app
"""
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.utils.decorators import method_decorator
from django_ratelimit.decorators import ratelimit
from django.db import transaction
from django.core.paginator import Paginator
import csv
import io
import uuid
from celery import current_app

from .models import Lead, ContactAttempt, ScrapingJob, LeadImport, LeadTag, LeadTagAssignment
from .serializers import (
    LeadSerializer, LeadCreateSerializer, ContactAttemptSerializer,
    ScrapingJobSerializer, ScrapingJobCreateSerializer, LeadImportSerializer,
    LeadTagSerializer, LeadTagAssignmentSerializer, CSVImportSerializer,
    BulkLeadUpdateSerializer
)
from .tasks import process_csv_import, scrape_leads


class LeadListView(generics.ListCreateAPIView):
    """
    List and create leads
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return LeadCreateSerializer
        return LeadSerializer
    
    def get_queryset(self):
        queryset = Lead.objects.filter(user=self.request.user)
        
        # Filter by status
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # Filter by source
        source_filter = self.request.query_params.get('source')
        if source_filter:
            queryset = queryset.filter(source=source_filter)
        
        # Search by name or email
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                models.Q(name__icontains=search) |
                models.Q(email__icontains=search) |
                models.Q(company__icontains=search)
            )
        
        return queryset.select_related('user').prefetch_related('tag_assignments__tag')
    
    def perform_create(self, serializer):
        # Check if user can import more leads
        if not self.request.user.can_import_leads(1):
            raise serializers.ValidationError("You have reached your monthly lead limit")
        
        lead = serializer.save(user=self.request.user)
        
        # Increment usage counter
        self.request.user.increment_usage(leads=1)


class LeadDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update, or delete a lead
    """
    serializer_class = LeadSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Lead.objects.filter(user=self.request.user)
    
    def perform_update(self, serializer):
        lead = serializer.save()
        
        # Update last_contacted if status changed to contacted
        if 'status' in serializer.validated_data and lead.status == 'contacted':
            lead.last_contacted = timezone.now()
            lead.save(update_fields=['last_contacted'])


class ContactAttemptListView(generics.ListAPIView):
    """
    List contact attempts for a lead
    """
    serializer_class = ContactAttemptSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        lead_id = self.kwargs['lead_id']
        return ContactAttempt.objects.filter(
            lead_id=lead_id,
            lead__user=self.request.user
        ).select_related('lead', 'campaign')


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
@method_decorator(ratelimit(key='ip', rate='10/h', method='POST'))
def import_csv(request):
    """
    Import leads from CSV file
    """
    serializer = CSVImportSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    csv_file = serializer.validated_data['file']
    
    # Create import record
    import_record = LeadImport.objects.create(
        user=request.user,
        filename=csv_file.name,
        file_path=f"imports/{uuid.uuid4()}_{csv_file.name}",
        total_rows=0  # Will be updated by the task
    )
    
    # Save file temporarily
    with open(f"media/{import_record.file_path}", 'wb') as f:
        for chunk in csv_file.chunks():
            f.write(chunk)
    
    # Start async task
    task = process_csv_import.delay(import_record.id)
    import_record.celery_task_id = task.id
    import_record.save(update_fields=['celery_task_id'])
    
    return Response({
        'import_id': import_record.id,
        'status': 'processing',
        'message': 'CSV import started'
    }, status=status.HTTP_202_ACCEPTED)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def import_status(request, import_id):
    """
    Get import status
    """
    try:
        import_record = LeadImport.objects.get(
            id=import_id,
            user=request.user
        )
        serializer = LeadImportSerializer(import_record)
        return Response(serializer.data)
    except LeadImport.DoesNotExist:
        return Response(
            {'error': 'Import not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
@method_decorator(ratelimit(key='ip', rate='10/h', method='POST'))
def start_scraping(request):
    """
    Start a web scraping job
    """
    serializer = ScrapingJobCreateSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    # Check if user can import more leads
    max_results = serializer.validated_data.get('max_results', 100)
    if not request.user.can_import_leads(max_results):
        return Response(
            {'error': 'You have reached your monthly lead limit'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Create scraping job
    job = ScrapingJob.objects.create(
        user=request.user,
        **serializer.validated_data
    )
    
    # Start async task
    task = scrape_leads.delay(job.id)
    job.celery_task_id = task.id
    job.status = 'running'
    job.started_at = timezone.now()
    job.save(update_fields=['celery_task_id', 'status', 'started_at'])
    
    return Response({
        'job_id': job.id,
        'status': 'running',
        'message': 'Scraping job started'
    }, status=status.HTTP_202_ACCEPTED)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def scraping_status(request, job_id):
    """
    Get scraping job status
    """
    try:
        job = ScrapingJob.objects.get(
            id=job_id,
            user=request.user
        )
        serializer = ScrapingJobSerializer(job)
        return Response(serializer.data)
    except ScrapingJob.DoesNotExist:
        return Response(
            {'error': 'Job not found'},
            status=status.HTTP_404_NOT_FOUND
        )


class LeadTagListView(generics.ListCreateAPIView):
    """
    List and create lead tags
    """
    serializer_class = LeadTagSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return LeadTag.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class LeadTagDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update, or delete a lead tag
    """
    serializer_class = LeadTagSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return LeadTag.objects.filter(user=self.request.user)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def assign_tag(request, lead_id, tag_id):
    """
    Assign a tag to a lead
    """
    try:
        lead = Lead.objects.get(id=lead_id, user=request.user)
        tag = LeadTag.objects.get(id=tag_id, user=request.user)
        
        assignment, created = LeadTagAssignment.objects.get_or_create(
            lead=lead,
            tag=tag
        )
        
        if created:
            return Response({'message': 'Tag assigned successfully'})
        else:
            return Response({'message': 'Tag already assigned'})
    
    except Lead.DoesNotExist:
        return Response(
            {'error': 'Lead not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    except LeadTag.DoesNotExist:
        return Response(
            {'error': 'Tag not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def remove_tag(request, lead_id, tag_id):
    """
    Remove a tag from a lead
    """
    try:
        assignment = LeadTagAssignment.objects.get(
            lead_id=lead_id,
            tag_id=tag_id,
            lead__user=request.user
        )
        assignment.delete()
        return Response({'message': 'Tag removed successfully'})
    
    except LeadTagAssignment.DoesNotExist:
        return Response(
            {'error': 'Tag assignment not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def bulk_update_leads(request):
    """
    Bulk update leads
    """
    serializer = BulkLeadUpdateSerializer(data=request.data, context={'request': request})
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    lead_ids = serializer.validated_data['lead_ids']
    status_update = serializer.validated_data.get('status')
    tags = serializer.validated_data.get('tags', [])
    
    with transaction.atomic():
        # Update status if provided
        if status_update:
            Lead.objects.filter(
                id__in=lead_ids,
                user=request.user
            ).update(status=status_update)
        
        # Assign tags if provided
        if tags:
            for lead_id in lead_ids:
                lead = Lead.objects.get(id=lead_id, user=request.user)
                for tag_name in tags:
                    tag, created = LeadTag.objects.get_or_create(
                        name=tag_name,
                        user=request.user
                    )
                    LeadTagAssignment.objects.get_or_create(
                        lead=lead,
                        tag=tag
                    )
    
    return Response({'message': 'Leads updated successfully'})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def lead_stats(request):
    """
    Get lead statistics for the user
    """
    user = request.user
    leads = Lead.objects.filter(user=user)
    
    stats = {
        'total_leads': leads.count(),
        'leads_by_status': {},
        'leads_by_source': {},
        'leads_this_month': leads.filter(
            created_at__month=timezone.now().month,
            created_at__year=timezone.now().year
        ).count(),
        'contacted_leads': leads.filter(status='contacted').count(),
        'converted_leads': leads.filter(status='converted').count(),
    }
    
    # Status breakdown
    for status_choice in Lead.STATUS_CHOICES:
        count = leads.filter(status=status_choice[0]).count()
        stats['leads_by_status'][status_choice[0]] = count
    
    # Source breakdown
    for source_choice in Lead.SOURCE_CHOICES:
        count = leads.filter(source=source_choice[0]).count()
        stats['leads_by_source'][source_choice[0]] = count
    
    return Response(stats)
