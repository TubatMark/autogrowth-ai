"""
Serializers for leads app
"""
from rest_framework import serializers
from django.core.validators import EmailValidator
from .models import Lead, ContactAttempt, ScrapingJob, LeadImport, LeadTag, LeadTagAssignment


class LeadSerializer(serializers.ModelSerializer):
    """
    Serializer for Lead model
    """
    tags = serializers.StringRelatedField(many=True, read_only=True)
    contact_attempts_count = serializers.SerializerMethodField()
    last_contacted = serializers.SerializerMethodField()
    
    class Meta:
        model = Lead
        fields = [
            'id', 'name', 'email', 'phone', 'company', 'job_title', 'website',
            'country', 'city', 'state', 'status', 'source', 'score',
            'linkedin_url', 'twitter_handle', 'custom_fields',
            'created_at', 'updated_at', 'last_contacted',
            'tags', 'contact_attempts_count'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'last_contacted']
    
    def get_contact_attempts_count(self, obj):
        return obj.contact_attempts.count()
    
    def get_last_contacted(self, obj):
        last_attempt = obj.contact_attempts.first()
        return last_attempt.sent_at if last_attempt else None
    
    def validate_email(self, value):
        """Validate email format"""
        validator = EmailValidator()
        validator(value)
        return value
    
    def validate_score(self, value):
        """Validate score is between 0 and 100"""
        if not 0 <= value <= 100:
            raise serializers.ValidationError("Score must be between 0 and 100")
        return value


class LeadCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating leads
    """
    class Meta:
        model = Lead
        fields = [
            'name', 'email', 'phone', 'company', 'job_title', 'website',
            'country', 'city', 'state', 'linkedin_url', 'twitter_handle',
            'custom_fields', 'score'
        ]
    
    def validate_email(self, value):
        """Validate email format and uniqueness for user"""
        validator = EmailValidator()
        validator(value)
        
        # Check if lead with this email already exists for this user
        user = self.context['request'].user
        if Lead.objects.filter(user=user, email=value).exists():
            raise serializers.ValidationError("Lead with this email already exists")
        
        return value


class ContactAttemptSerializer(serializers.ModelSerializer):
    """
    Serializer for ContactAttempt model
    """
    lead_name = serializers.CharField(source='lead.name', read_only=True)
    lead_email = serializers.CharField(source='lead.email', read_only=True)
    
    class Meta:
        model = ContactAttempt
        fields = [
            'id', 'lead', 'lead_name', 'lead_email', 'campaign',
            'method', 'result', 'subject', 'message',
            'sent_at', 'delivered_at', 'opened_at', 'clicked_at', 'replied_at',
            'response_content', 'response_sentiment', 'error_message'
        ]
        read_only_fields = [
            'id', 'sent_at', 'delivered_at', 'opened_at', 'clicked_at', 'replied_at'
        ]


class ScrapingJobSerializer(serializers.ModelSerializer):
    """
    Serializer for ScrapingJob model
    """
    duration = serializers.SerializerMethodField()
    
    class Meta:
        model = ScrapingJob
        fields = [
            'id', 'category', 'location', 'keywords', 'max_results',
            'status', 'leads_found', 'leads_imported', 'error_message',
            'created_at', 'started_at', 'completed_at', 'duration'
        ]
        read_only_fields = [
            'id', 'status', 'leads_found', 'leads_imported', 'error_message',
            'created_at', 'started_at', 'completed_at', 'duration'
        ]
    
    def get_duration(self, obj):
        """Calculate job duration"""
        if obj.started_at and obj.completed_at:
            return (obj.completed_at - obj.started_at).total_seconds()
        return None


class ScrapingJobCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating scraping jobs
    """
    class Meta:
        model = ScrapingJob
        fields = ['category', 'location', 'keywords', 'max_results']
    
    def validate_max_results(self, value):
        """Validate max_results is reasonable"""
        if value > 1000:
            raise serializers.ValidationError("Maximum results cannot exceed 1000")
        return value


class LeadImportSerializer(serializers.ModelSerializer):
    """
    Serializer for LeadImport model
    """
    duration = serializers.SerializerMethodField()
    
    class Meta:
        model = LeadImport
        fields = [
            'id', 'filename', 'total_rows', 'status',
            'imported_count', 'failed_count', 'error_log',
            'created_at', 'completed_at', 'duration'
        ]
        read_only_fields = [
            'id', 'filename', 'total_rows', 'status',
            'imported_count', 'failed_count', 'error_log',
            'created_at', 'completed_at', 'duration'
        ]
    
    def get_duration(self, obj):
        """Calculate import duration"""
        if obj.completed_at:
            return (obj.completed_at - obj.created_at).total_seconds()
        return None


class LeadTagSerializer(serializers.ModelSerializer):
    """
    Serializer for LeadTag model
    """
    leads_count = serializers.SerializerMethodField()
    
    class Meta:
        model = LeadTag
        fields = ['id', 'name', 'color', 'leads_count', 'created_at']
        read_only_fields = ['id', 'created_at']
    
    def get_leads_count(self, obj):
        return obj.lead_assignments.count()


class LeadTagAssignmentSerializer(serializers.ModelSerializer):
    """
    Serializer for LeadTagAssignment model
    """
    tag_name = serializers.CharField(source='tag.name', read_only=True)
    lead_name = serializers.CharField(source='lead.name', read_only=True)
    
    class Meta:
        model = LeadTagAssignment
        fields = ['id', 'lead', 'tag', 'tag_name', 'lead_name', 'created_at']
        read_only_fields = ['id', 'created_at']


class CSVImportSerializer(serializers.Serializer):
    """
    Serializer for CSV import validation
    """
    file = serializers.FileField()
    
    def validate_file(self, value):
        """Validate uploaded file"""
        if not value.name.endswith('.csv'):
            raise serializers.ValidationError("File must be a CSV")
        
        if value.size > 10 * 1024 * 1024:  # 10MB limit
            raise serializers.ValidationError("File size cannot exceed 10MB")
        
        return value


class BulkLeadUpdateSerializer(serializers.Serializer):
    """
    Serializer for bulk lead updates
    """
    lead_ids = serializers.ListField(
        child=serializers.UUIDField(),
        min_length=1,
        max_length=100
    )
    status = serializers.ChoiceField(choices=Lead.STATUS_CHOICES, required=False)
    tags = serializers.ListField(
        child=serializers.CharField(max_length=100),
        required=False,
        allow_empty=True
    )
    
    def validate_lead_ids(self, value):
        """Validate that all lead IDs belong to the user"""
        user = self.context['request'].user
        existing_leads = Lead.objects.filter(
            id__in=value,
            user=user
        ).values_list('id', flat=True)
        
        if len(existing_leads) != len(value):
            raise serializers.ValidationError("Some lead IDs are invalid or don't belong to you")
        
        return value
