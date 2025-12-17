"""
Celery tasks for campaigns app
"""
from celery import shared_task
from django.utils import timezone
from django.db import transaction
import openai
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from django.conf import settings

from .models import Campaign, CampaignLead, EmailLog
from apps.leads.models import Lead


@shared_task(bind=True)
def generate_ai_email(self, lead_id, context, template_type):
    """
    Generate AI email for a lead
    """
    try:
        lead = Lead.objects.get(id=lead_id)
        
        # This is a placeholder for AI email generation
        # Replace with actual OpenAI API call
        ai_prompt = f"""
        Generate a professional {template_type} email for:
        Name: {lead.name}
        Company: {lead.company}
        Job Title: {lead.job_title}
        
        Context: {context}
        
        Make it personalized and engaging.
        """
        
        # Simulate AI response (replace with actual OpenAI call)
        subject = f"Partnership opportunity with {lead.company}"
        content = f"""
        Hi {lead.name},
        
        I hope this email finds you well. I came across {lead.company} and was impressed by your work in the industry.
        
        I'm reaching out because I believe there might be a great opportunity for collaboration between our companies.
        
        Would you be interested in a brief conversation to explore potential synergies?
        
        Best regards,
        [Your Name]
        """
        
        return {
            'subject': subject,
            'content': content,
            'lead_id': str(lead_id)
        }
    
    except Lead.DoesNotExist:
        return {'error': 'Lead not found'}
    except Exception as e:
        raise self.retry(exc=e, countdown=60, max_retries=3)


@shared_task(bind=True)
def send_email_task(self, campaign_id, lead_id, subject, content):
    """
    Send email to a lead
    """
    try:
        campaign = Campaign.objects.get(id=campaign_id)
        lead = Lead.objects.get(id=lead_id)
        
        # Create email log
        email_log = EmailLog.objects.create(
            user=campaign.user,
            campaign=campaign,
            lead=lead,
            to_email=lead.email,
            subject=subject,
            content=content,
            status='sent'
        )
        
        # Send email (placeholder implementation)
        # Replace with actual email sending logic
        success = send_email_via_smtp(
            to_email=lead.email,
            subject=subject,
            content=content,
            from_email=settings.DEFAULT_FROM_EMAIL
        )
        
        if success:
            email_log.status = 'delivered'
            email_log.delivered_at = timezone.now()
            
            # Update campaign metrics
            campaign.emails_sent += 1
            campaign.emails_delivered += 1
            campaign.save(update_fields=['emails_sent', 'emails_delivered'])
            
            # Update campaign lead status
            campaign_lead, created = CampaignLead.objects.get_or_create(
                campaign=campaign,
                lead=lead
            )
            campaign_lead.status = 'sent'
            campaign_lead.last_email_sent = timezone.now()
            campaign_lead.save(update_fields=['status', 'last_email_sent'])
            
            # Increment user usage
            campaign.user.increment_usage(emails=1)
            
        else:
            email_log.status = 'failed'
            email_log.error_message = 'Failed to send email'
        
        email_log.save()
        
        return {
            'success': success,
            'email_log_id': str(email_log.id)
        }
    
    except (Campaign.DoesNotExist, Lead.DoesNotExist):
        return {'error': 'Campaign or lead not found'}
    except Exception as e:
        raise self.retry(exc=e, countdown=60, max_retries=3)


def send_email_via_smtp(to_email, subject, content, from_email):
    """
    Send email via SMTP (placeholder implementation)
    """
    try:
        # This is a placeholder implementation
        # Replace with actual SMTP sending logic
        print(f"Sending email to {to_email}: {subject}")
        
        # Simulate email sending
        import time
        time.sleep(1)  # Simulate network delay
        
        return True
    
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False


@shared_task
def process_campaign_follow_ups():
    """
    Process follow-up emails for campaigns
    """
    from datetime import timedelta
    
    # Find campaign leads that need follow-ups
    cutoff_date = timezone.now() - timedelta(days=1)
    
    campaign_leads = CampaignLead.objects.filter(
        status='sent',
        last_email_sent__lt=cutoff_date,
        follow_up_count__lt=models.F('campaign__max_follow_ups'),
        campaign__status='active'
    ).select_related('campaign', 'lead')
    
    for campaign_lead in campaign_leads:
        # Generate follow-up email
        follow_up_subject = f"Re: {campaign_lead.campaign.subject_line}"
        follow_up_content = f"""
        Hi {campaign_lead.lead.name},
        
        I wanted to follow up on my previous email about {campaign_lead.campaign.name}.
        
        I understand you're busy, but I believe this could be valuable for {campaign_lead.lead.company}.
        
        Would you have a few minutes for a quick call this week?
        
        Best regards,
        [Your Name]
        """
        
        # Send follow-up email
        send_email_task.delay(
            campaign_lead.campaign.id,
            campaign_lead.lead.id,
            follow_up_subject,
            follow_up_content
        )
        
        # Update follow-up count
        campaign_lead.follow_up_count += 1
        campaign_lead.save(update_fields=['follow_up_count'])
    
    return f"Processed {campaign_leads.count()} follow-ups"


@shared_task
def update_email_tracking():
    """
    Update email tracking data (opens, clicks, etc.)
    """
    # This would integrate with email service providers like SendGrid, Mailgun, etc.
    # For now, it's a placeholder
    
    # Simulate tracking updates
    recent_emails = EmailLog.objects.filter(
        status='delivered',
        opened_at__isnull=True
    ).order_by('-sent_at')[:100]
    
    updated_count = 0
    for email_log in recent_emails:
        # Simulate some emails being opened
        import random
        if random.random() < 0.3:  # 30% open rate
            email_log.status = 'opened'
            email_log.opened_at = timezone.now()
            email_log.save(update_fields=['status', 'opened_at'])
            
            # Update campaign metrics
            if email_log.campaign:
                email_log.campaign.emails_opened += 1
                email_log.campaign.save(update_fields=['emails_opened'])
            
            updated_count += 1
    
    return f"Updated {updated_count} email tracking records"


@shared_task
def cleanup_old_email_logs():
    """
    Clean up old email logs
    """
    from datetime import timedelta
    
    # Delete email logs older than 1 year
    cutoff_date = timezone.now() - timedelta(days=365)
    old_logs = EmailLog.objects.filter(sent_at__lt=cutoff_date)
    
    count = old_logs.count()
    old_logs.delete()
    
    return f"Cleaned up {count} old email logs"
