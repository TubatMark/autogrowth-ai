"""
Models for campaigns app
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
import uuid

User = get_user_model()


class Campaign(models.Model):
    """
    Campaign model for organizing outreach efforts
    """
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('paused', 'Paused'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    TEMPLATE_CHOICES = [
        ('cold_outreach', 'Cold Outreach'),
        ('follow_up', 'Follow Up'),
        ('introduction', 'Introduction'),
        ('partnership', 'Partnership'),
        ('custom', 'Custom'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='campaigns')
    
    # Basic information
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    template_type = models.CharField(max_length=20, choices=TEMPLATE_CHOICES, default='cold_outreach')
    
    # Campaign settings
    subject_line = models.CharField(max_length=255)
    email_template = models.TextField()
    follow_up_days = models.PositiveIntegerField(default=3)
    max_follow_ups = models.PositiveIntegerField(default=3)
    
    # AI Context
    ai_context = models.JSONField(default=dict, help_text="Context for AI email generation")
    
    # Metrics
    total_leads = models.PositiveIntegerField(default=0)
    emails_sent = models.PositiveIntegerField(default=0)
    emails_delivered = models.PositiveIntegerField(default=0)
    emails_opened = models.PositiveIntegerField(default=0)
    emails_clicked = models.PositiveIntegerField(default=0)
    replies_received = models.PositiveIntegerField(default=0)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'campaigns'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.status})"
    
    def get_open_rate(self):
        """Calculate email open rate"""
        if self.emails_delivered == 0:
            return 0
        return (self.emails_opened / self.emails_delivered) * 100
    
    def get_click_rate(self):
        """Calculate email click rate"""
        if self.emails_delivered == 0:
            return 0
        return (self.emails_clicked / self.emails_delivered) * 100
    
    def get_reply_rate(self):
        """Calculate reply rate"""
        if self.emails_sent == 0:
            return 0
        return (self.replies_received / self.emails_sent) * 100


class CampaignLead(models.Model):
    """
    Many-to-many relationship between campaigns and leads
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('sent', 'Sent'),
        ('delivered', 'Delivered'),
        ('opened', 'Opened'),
        ('clicked', 'Clicked'),
        ('replied', 'Replied'),
        ('bounced', 'Bounced'),
        ('unsubscribed', 'Unsubscribed'),
    ]
    
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name='campaign_leads')
    lead = models.ForeignKey('leads.Lead', on_delete=models.CASCADE, related_name='campaign_assignments')
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    follow_up_count = models.PositiveIntegerField(default=0)
    
    # Timestamps
    added_at = models.DateTimeField(auto_now_add=True)
    last_email_sent = models.DateTimeField(null=True, blank=True)
    last_opened = models.DateTimeField(null=True, blank=True)
    last_clicked = models.DateTimeField(null=True, blank=True)
    replied_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'campaign_leads'
        unique_together = ['campaign', 'lead']
    
    def __str__(self):
        return f"{self.campaign.name} - {self.lead.name}"


class EmailTemplate(models.Model):
    """
    Reusable email templates
    """
    TEMPLATE_TYPE_CHOICES = [
        ('cold_outreach', 'Cold Outreach'),
        ('follow_up', 'Follow Up'),
        ('introduction', 'Introduction'),
        ('partnership', 'Partnership'),
        ('custom', 'Custom'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='email_templates')
    
    name = models.CharField(max_length=255)
    template_type = models.CharField(max_length=20, choices=TEMPLATE_TYPE_CHOICES)
    subject_line = models.CharField(max_length=255)
    content = models.TextField()
    
    # Template variables
    variables = models.JSONField(default=list, help_text="Available template variables")
    
    # Usage tracking
    usage_count = models.PositiveIntegerField(default=0)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'email_templates'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.template_type})"


class EmailSequence(models.Model):
    """
    Email sequences for automated follow-ups
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='email_sequences')
    
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    
    # Sequence settings
    is_active = models.BooleanField(default=True)
    max_emails = models.PositiveIntegerField(default=5)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'email_sequences'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name


class EmailSequenceStep(models.Model):
    """
    Individual steps in an email sequence
    """
    sequence = models.ForeignKey(EmailSequence, on_delete=models.CASCADE, related_name='steps')
    
    step_number = models.PositiveIntegerField()
    delay_days = models.PositiveIntegerField(default=1)
    subject_line = models.CharField(max_length=255)
    content = models.TextField()
    
    # Conditions for sending
    conditions = models.JSONField(default=dict, help_text="Conditions for sending this step")
    
    class Meta:
        db_table = 'email_sequence_steps'
        ordering = ['step_number']
        unique_together = ['sequence', 'step_number']
    
    def __str__(self):
        return f"{self.sequence.name} - Step {self.step_number}"


class EmailLog(models.Model):
    """
    Log of all emails sent through the system
    """
    STATUS_CHOICES = [
        ('sent', 'Sent'),
        ('delivered', 'Delivered'),
        ('opened', 'Opened'),
        ('clicked', 'Clicked'),
        ('replied', 'Replied'),
        ('bounced', 'Bounced'),
        ('failed', 'Failed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='email_logs')
    campaign = models.ForeignKey(Campaign, on_delete=models.SET_NULL, null=True, blank=True)
    lead = models.ForeignKey('leads.Lead', on_delete=models.CASCADE, related_name='email_logs')
    
    # Email details
    to_email = models.EmailField()
    subject = models.CharField(max_length=255)
    content = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='sent')
    
    # Tracking data
    sent_at = models.DateTimeField(auto_now_add=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    opened_at = models.DateTimeField(null=True, blank=True)
    clicked_at = models.DateTimeField(null=True, blank=True)
    replied_at = models.DateTimeField(null=True, blank=True)
    
    # Response tracking
    reply_content = models.TextField(blank=True)
    reply_sentiment = models.CharField(max_length=20, blank=True)
    
    # Error tracking
    error_message = models.TextField(blank=True)
    bounce_reason = models.CharField(max_length=255, blank=True)
    
    class Meta:
        db_table = 'email_logs'
        ordering = ['-sent_at']
    
    def __str__(self):
        return f"{self.to_email} - {self.subject} ({self.status})"
