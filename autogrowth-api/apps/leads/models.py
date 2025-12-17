"""
Models for leads app
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from apps.auth.models import EncryptedField
import uuid

User = get_user_model()


class Lead(models.Model):
    """
    Lead model for storing prospect information
    """
    STATUS_CHOICES = [
        ('new', 'New'),
        ('contacted', 'Contacted'),
        ('responded', 'Responded'),
        ('qualified', 'Qualified'),
        ('unqualified', 'Unqualified'),
        ('converted', 'Converted'),
    ]
    
    SOURCE_CHOICES = [
        ('manual', 'Manual Import'),
        ('scraping', 'Web Scraping'),
        ('api', 'API Import'),
        ('csv', 'CSV Upload'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='leads')
    
    # Basic information
    name = models.CharField(max_length=255)
    email = EncryptedField()  # Encrypted email field
    phone = EncryptedField(blank=True, null=True)  # Encrypted phone field
    company = models.CharField(max_length=255, blank=True)
    job_title = models.CharField(max_length=255, blank=True)
    website = models.URLField(blank=True)
    
    # Location information
    country = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    
    # Lead status and metadata
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default='manual')
    score = models.PositiveIntegerField(default=0, help_text="Lead quality score 0-100")
    
    # Social media profiles
    linkedin_url = models.URLField(blank=True)
    twitter_handle = models.CharField(max_length=100, blank=True)
    
    # Custom fields (JSON)
    custom_fields = models.JSONField(default=dict, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_contacted = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'leads'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['email']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.email})"
    
    def get_contact_history(self):
        """Get all contact attempts for this lead"""
        return self.contact_attempts.all().order_by('-created_at')


class ContactAttempt(models.Model):
    """
    Track contact attempts for leads
    """
    METHOD_CHOICES = [
        ('email', 'Email'),
        ('linkedin', 'LinkedIn'),
        ('phone', 'Phone'),
        ('twitter', 'Twitter'),
    ]
    
    RESULT_CHOICES = [
        ('sent', 'Sent'),
        ('delivered', 'Delivered'),
        ('opened', 'Opened'),
        ('clicked', 'Clicked'),
        ('replied', 'Replied'),
        ('bounced', 'Bounced'),
        ('failed', 'Failed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name='contact_attempts')
    campaign = models.ForeignKey('campaigns.Campaign', on_delete=models.SET_NULL, null=True, blank=True)
    
    method = models.CharField(max_length=20, choices=METHOD_CHOICES)
    result = models.CharField(max_length=20, choices=RESULT_CHOICES, default='sent')
    
    # Message content
    subject = models.CharField(max_length=255, blank=True)
    message = models.TextField(blank=True)
    
    # Tracking data
    sent_at = models.DateTimeField(auto_now_add=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    opened_at = models.DateTimeField(null=True, blank=True)
    clicked_at = models.DateTimeField(null=True, blank=True)
    replied_at = models.DateTimeField(null=True, blank=True)
    
    # Response tracking
    response_content = models.TextField(blank=True)
    response_sentiment = models.CharField(max_length=20, blank=True)
    
    # Error tracking
    error_message = models.TextField(blank=True)
    
    class Meta:
        db_table = 'contact_attempts'
        ordering = ['-sent_at']
    
    def __str__(self):
        return f"{self.lead.name} - {self.method} - {self.result}"


class ScrapingJob(models.Model):
    """
    Track web scraping jobs
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='scraping_jobs')
    
    # Job parameters
    category = models.CharField(max_length=100)
    location = models.CharField(max_length=100, blank=True)
    keywords = models.TextField(blank=True)
    max_results = models.PositiveIntegerField(default=100)
    
    # Job status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    celery_task_id = models.CharField(max_length=255, blank=True)
    
    # Results
    leads_found = models.PositiveIntegerField(default=0)
    leads_imported = models.PositiveIntegerField(default=0)
    error_message = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'scraping_jobs'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Scraping Job {self.id} - {self.category}"


class LeadImport(models.Model):
    """
    Track CSV imports
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='lead_imports')
    
    # Import details
    filename = models.CharField(max_length=255)
    file_path = models.CharField(max_length=500)
    total_rows = models.PositiveIntegerField(default=0)
    
    # Results
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    imported_count = models.PositiveIntegerField(default=0)
    failed_count = models.PositiveIntegerField(default=0)
    error_log = models.JSONField(default=list, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'lead_imports'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Import {self.id} - {self.filename}"


class LeadTag(models.Model):
    """
    Tags for organizing leads
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='lead_tags')
    name = models.CharField(max_length=100)
    color = models.CharField(max_length=7, default='#3B82F6')  # Hex color
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'lead_tags'
        unique_together = ['user', 'name']
    
    def __str__(self):
        return self.name


class LeadTagAssignment(models.Model):
    """
    Many-to-many relationship between leads and tags
    """
    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name='tag_assignments')
    tag = models.ForeignKey(LeadTag, on_delete=models.CASCADE, related_name='lead_assignments')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'lead_tag_assignments'
        unique_together = ['lead', 'tag']
    
    def __str__(self):
        return f"{self.lead.name} - {self.tag.name}"
