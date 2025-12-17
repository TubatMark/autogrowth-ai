"""
Custom User model for AutoGrowth AI
"""
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from argon2 import PasswordHasher
from cryptography.fernet import Fernet
from django.conf import settings


class User(AbstractUser):
    """
    Custom User model with additional fields for SaaS functionality
    """
    PLAN_CHOICES = [
        ('starter', 'Starter'),
        ('growth', 'Growth'),
        ('scale', 'Scale'),
    ]
    
    email = models.EmailField(unique=True)
    plan = models.CharField(max_length=20, choices=PLAN_CHOICES, default='starter')
    is_verified = models.BooleanField(default=False)
    is_suspended = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    
    # Usage tracking
    leads_imported_this_month = models.PositiveIntegerField(default=0)
    emails_sent_this_month = models.PositiveIntegerField(default=0)
    api_calls_this_month = models.PositiveIntegerField(default=0)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    class Meta:
        db_table = 'auth_user'
    
    def __str__(self):
        return self.email
    
    def get_plan_limits(self):
        """Get usage limits based on user's plan"""
        limits = {
            'starter': {
                'leads_per_month': 1000,
                'emails_per_month': 500,
                'api_calls_per_month': 1000,
            },
            'growth': {
                'leads_per_month': 5000,
                'emails_per_month': 2500,
                'api_calls_per_month': 5000,
            },
            'scale': {
                'leads_per_month': -1,  # Unlimited
                'emails_per_month': -1,  # Unlimited
                'api_calls_per_month': -1,  # Unlimited
            }
        }
        return limits.get(self.plan, limits['starter'])
    
    def can_import_leads(self, count):
        """Check if user can import specified number of leads"""
        limits = self.get_plan_limits()
        if limits['leads_per_month'] == -1:
            return True
        return (self.leads_imported_this_month + count) <= limits['leads_per_month']
    
    def can_send_emails(self, count):
        """Check if user can send specified number of emails"""
        limits = self.get_plan_limits()
        if limits['emails_per_month'] == -1:
            return True
        return (self.emails_sent_this_month + count) <= limits['emails_per_month']
    
    def can_make_api_call(self):
        """Check if user can make an API call"""
        limits = self.get_plan_limits()
        if limits['api_calls_per_month'] == -1:
            return True
        return self.api_calls_this_month < limits['api_calls_per_month']
    
    def increment_usage(self, leads=0, emails=0, api_calls=0):
        """Increment usage counters"""
        self.leads_imported_this_month += leads
        self.emails_sent_this_month += emails
        self.api_calls_this_month += api_calls
        self.save(update_fields=['leads_imported_this_month', 'emails_sent_this_month', 'api_calls_this_month'])


class UserProfile(models.Model):
    """
    Extended user profile information
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    company_name = models.CharField(max_length=255, blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    timezone = models.CharField(max_length=50, default='UTC')
    notification_preferences = models.JSONField(default=dict)
    
    # API Keys and integrations
    api_key = models.CharField(max_length=64, unique=True, null=True, blank=True)
    webhook_url = models.URLField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'user_profile'
    
    def __str__(self):
        return f"{self.user.email} - Profile"


class EncryptedField(models.TextField):
    """
    Custom field that encrypts data before storing in database
    """
    def __init__(self, *args, **kwargs):
        self.fernet = Fernet(settings.ENCRYPTION_KEY.encode())
        super().__init__(*args, **kwargs)
    
    def from_db_value(self, value, expression, connection):
        if value is None:
            return value
        try:
            return self.fernet.decrypt(value.encode()).decode()
        except:
            return value
    
    def to_python(self, value):
        if isinstance(value, str):
            return value
        if value is None:
            return value
        try:
            return self.fernet.decrypt(value.encode()).decode()
        except:
            return value
    
    def get_prep_value(self, value):
        if value is None:
            return value
        return self.fernet.encrypt(value.encode()).decode()


class UserSession(models.Model):
    """
    Track user sessions for security
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sessions')
    session_key = models.CharField(max_length=40, unique=True)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    last_activity = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'user_session'
    
    def __str__(self):
        return f"{self.user.email} - {self.session_key[:8]}..."
