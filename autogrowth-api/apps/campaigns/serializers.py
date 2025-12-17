"""
Serializers for campaigns app
"""
from rest_framework import serializers
from .models import Campaign, CampaignLead, EmailTemplate, EmailSequence, EmailSequenceStep, EmailLog


class CampaignSerializer(serializers.ModelSerializer):
    """
    Serializer for Campaign model
    """
    metrics = serializers.SerializerMethodField()
    leads_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Campaign
        fields = [
            'id', 'name', 'description', 'status', 'template_type',
            'subject_line', 'email_template', 'follow_up_days', 'max_follow_ups',
            'ai_context', 'total_leads', 'emails_sent', 'emails_delivered',
            'emails_opened', 'emails_clicked', 'replies_received',
            'created_at', 'updated_at', 'started_at', 'completed_at',
            'metrics', 'leads_count'
        ]
        read_only_fields = [
            'id', 'total_leads', 'emails_sent', 'emails_delivered',
            'emails_opened', 'emails_clicked', 'replies_received',
            'created_at', 'updated_at', 'started_at', 'completed_at'
        ]
    
    def get_metrics(self, obj):
        """Get campaign metrics"""
        return {
            'open_rate': obj.get_open_rate(),
            'click_rate': obj.get_click_rate(),
            'reply_rate': obj.get_reply_rate(),
        }
    
    def get_leads_count(self, obj):
        """Get number of leads in campaign"""
        return obj.campaign_leads.count()


class CampaignCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating campaigns
    """
    lead_ids = serializers.ListField(
        child=serializers.UUIDField(),
        write_only=True,
        required=False
    )
    
    class Meta:
        model = Campaign
        fields = [
            'name', 'description', 'template_type', 'subject_line',
            'email_template', 'follow_up_days', 'max_follow_ups',
            'ai_context', 'lead_ids'
        ]
    
    def validate_follow_up_days(self, value):
        """Validate follow-up days"""
        if value < 1 or value > 30:
            raise serializers.ValidationError("Follow-up days must be between 1 and 30")
        return value
    
    def validate_max_follow_ups(self, value):
        """Validate max follow-ups"""
        if value < 0 or value > 10:
            raise serializers.ValidationError("Max follow-ups must be between 0 and 10")
        return value


class CampaignLeadSerializer(serializers.ModelSerializer):
    """
    Serializer for CampaignLead model
    """
    lead_name = serializers.CharField(source='lead.name', read_only=True)
    lead_email = serializers.CharField(source='lead.email', read_only=True)
    lead_company = serializers.CharField(source='lead.company', read_only=True)
    
    class Meta:
        model = CampaignLead
        fields = [
            'id', 'campaign', 'lead', 'lead_name', 'lead_email', 'lead_company',
            'status', 'follow_up_count', 'added_at', 'last_email_sent',
            'last_opened', 'last_clicked', 'replied_at'
        ]
        read_only_fields = [
            'id', 'follow_up_count', 'added_at', 'last_email_sent',
            'last_opened', 'last_clicked', 'replied_at'
        ]


class EmailTemplateSerializer(serializers.ModelSerializer):
    """
    Serializer for EmailTemplate model
    """
    class Meta:
        model = EmailTemplate
        fields = [
            'id', 'name', 'template_type', 'subject_line', 'content',
            'variables', 'usage_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'usage_count', 'created_at', 'updated_at']


class EmailSequenceSerializer(serializers.ModelSerializer):
    """
    Serializer for EmailSequence model
    """
    steps_count = serializers.SerializerMethodField()
    
    class Meta:
        model = EmailSequence
        fields = [
            'id', 'name', 'description', 'is_active', 'max_emails',
            'steps_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_steps_count(self, obj):
        """Get number of steps in sequence"""
        return obj.steps.count()


class EmailSequenceStepSerializer(serializers.ModelSerializer):
    """
    Serializer for EmailSequenceStep model
    """
    class Meta:
        model = EmailSequenceStep
        fields = [
            'id', 'step_number', 'delay_days', 'subject_line', 'content',
            'conditions'
        ]
        read_only_fields = ['id']


class EmailLogSerializer(serializers.ModelSerializer):
    """
    Serializer for EmailLog model
    """
    lead_name = serializers.CharField(source='lead.name', read_only=True)
    campaign_name = serializers.CharField(source='campaign.name', read_only=True)
    
    class Meta:
        model = EmailLog
        fields = [
            'id', 'campaign', 'campaign_name', 'lead', 'lead_name',
            'to_email', 'subject', 'content', 'status',
            'sent_at', 'delivered_at', 'opened_at', 'clicked_at', 'replied_at',
            'reply_content', 'reply_sentiment', 'error_message', 'bounce_reason'
        ]
        read_only_fields = [
            'id', 'sent_at', 'delivered_at', 'opened_at', 'clicked_at', 'replied_at'
        ]


class GenerateEmailSerializer(serializers.Serializer):
    """
    Serializer for AI email generation
    """
    lead_id = serializers.UUIDField()
    context = serializers.JSONField(default=dict)
    template_type = serializers.ChoiceField(
        choices=EmailTemplate.TEMPLATE_TYPE_CHOICES,
        default='cold_outreach'
    )
    
    def validate_lead_id(self, value):
        """Validate lead belongs to user"""
        user = self.context['request'].user
        from apps.leads.models import Lead
        try:
            lead = Lead.objects.get(id=value, user=user)
            return value
        except Lead.DoesNotExist:
            raise serializers.ValidationError("Lead not found")


class SendEmailSerializer(serializers.Serializer):
    """
    Serializer for sending emails
    """
    campaign_id = serializers.UUIDField()
    lead_id = serializers.UUIDField()
    subject = serializers.CharField(max_length=255)
    content = serializers.CharField()
    
    def validate_campaign_id(self, value):
        """Validate campaign belongs to user"""
        user = self.context['request'].user
        try:
            campaign = Campaign.objects.get(id=value, user=user)
            return value
        except Campaign.DoesNotExist:
            raise serializers.ValidationError("Campaign not found")
    
    def validate_lead_id(self, value):
        """Validate lead belongs to user"""
        user = self.context['request'].user
        from apps.leads.models import Lead
        try:
            lead = Lead.objects.get(id=value, user=user)
            return value
        except Lead.DoesNotExist:
            raise serializers.ValidationError("Lead not found")


class CampaignStatsSerializer(serializers.Serializer):
    """
    Serializer for campaign statistics
    """
    total_campaigns = serializers.IntegerField()
    active_campaigns = serializers.IntegerField()
    total_emails_sent = serializers.IntegerField()
    total_replies = serializers.IntegerField()
    average_open_rate = serializers.FloatField()
    average_reply_rate = serializers.FloatField()
    campaigns_by_status = serializers.DictField()
    emails_sent_this_month = serializers.IntegerField()
    replies_this_month = serializers.IntegerField()
