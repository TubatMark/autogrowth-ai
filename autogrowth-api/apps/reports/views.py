"""
Views for reports app
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status, permissions
from django.utils import timezone
from django.db.models import Count, Q
from datetime import timedelta
import io
import csv
from django.http import HttpResponse

from apps.leads.models import Lead
from apps.campaigns.models import Campaign, EmailLog


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def weekly_report(request):
    """
    Get weekly report data
    """
    user = request.user
    
    # Date range for this week
    today = timezone.now().date()
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)
    
    # Leads data
    leads_added = Lead.objects.filter(
        user=user,
        created_at__date__range=[week_start, week_end]
    ).count()
    
    # Email data
    emails_sent = EmailLog.objects.filter(
        user=user,
        sent_at__date__range=[week_start, week_end]
    ).count()
    
    emails_delivered = EmailLog.objects.filter(
        user=user,
        sent_at__date__range=[week_start, week_end],
        status__in=['delivered', 'opened', 'clicked', 'replied']
    ).count()
    
    emails_opened = EmailLog.objects.filter(
        user=user,
        sent_at__date__range=[week_start, week_end],
        status__in=['opened', 'clicked', 'replied']
    ).count()
    
    replies = EmailLog.objects.filter(
        user=user,
        sent_at__date__range=[week_start, week_end],
        status='replied'
    ).count()
    
    # Calculate rates
    open_rate = (emails_opened / emails_delivered * 100) if emails_delivered > 0 else 0
    reply_rate = (replies / emails_sent * 100) if emails_sent > 0 else 0
    
    # Campaign performance
    campaigns = Campaign.objects.filter(
        user=user,
        created_at__date__range=[week_start, week_end]
    )
    
    report_data = {
        'period': {
            'start': week_start.isoformat(),
            'end': week_end.isoformat(),
        },
        'leads': {
            'added': leads_added,
        },
        'emails': {
            'sent': emails_sent,
            'delivered': emails_delivered,
            'opened': emails_opened,
            'replies': replies,
            'open_rate': round(open_rate, 2),
            'reply_rate': round(reply_rate, 2),
        },
        'campaigns': {
            'created': campaigns.count(),
            'active': campaigns.filter(status='active').count(),
        },
        'usage': {
            'leads_imported_this_month': user.leads_imported_this_month,
            'emails_sent_this_month': user.emails_sent_this_month,
            'api_calls_this_month': user.api_calls_this_month,
            'limits': user.get_plan_limits(),
        }
    }
    
    return Response(report_data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def export_report(request):
    """
    Export report data in CSV or PDF format
    """
    format_type = request.query_params.get('format', 'csv')
    
    if format_type not in ['csv', 'pdf']:
        return Response(
            {'error': 'Invalid format. Use csv or pdf'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    user = request.user
    
    if format_type == 'csv':
        return export_csv_report(user)
    elif format_type == 'pdf':
        return export_pdf_report(user)


def export_csv_report(user):
    """
    Export report data as CSV
    """
    # Create CSV response
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="autogrowth_report_{user.id}.csv"'
    
    writer = csv.writer(response)
    
    # Write headers
    writer.writerow(['Metric', 'Value', 'Period'])
    
    # Get data
    today = timezone.now().date()
    month_start = today.replace(day=1)
    
    # Leads data
    total_leads = Lead.objects.filter(user=user).count()
    leads_this_month = Lead.objects.filter(
        user=user,
        created_at__date__gte=month_start
    ).count()
    
    # Email data
    total_emails = EmailLog.objects.filter(user=user).count()
    emails_this_month = EmailLog.objects.filter(
        user=user,
        sent_at__date__gte=month_start
    ).count()
    
    replies_this_month = EmailLog.objects.filter(
        user=user,
        sent_at__date__gte=month_start,
        status='replied'
    ).count()
    
    # Campaign data
    total_campaigns = Campaign.objects.filter(user=user).count()
    active_campaigns = Campaign.objects.filter(user=user, status='active').count()
    
    # Write data
    writer.writerow(['Total Leads', total_leads, 'All Time'])
    writer.writerow(['Leads This Month', leads_this_month, 'This Month'])
    writer.writerow(['Total Emails Sent', total_emails, 'All Time'])
    writer.writerow(['Emails This Month', emails_this_month, 'This Month'])
    writer.writerow(['Replies This Month', replies_this_month, 'This Month'])
    writer.writerow(['Total Campaigns', total_campaigns, 'All Time'])
    writer.writerow(['Active Campaigns', active_campaigns, 'Current'])
    
    return response


def export_pdf_report(user):
    """
    Export report data as PDF
    """
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import inch
        
        # Create PDF response
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="autogrowth_report_{user.id}.pdf"'
        
        # Create PDF document
        doc = SimpleDocTemplate(response, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []
        
        # Title
        title = Paragraph("AutoGrowth AI Report", styles['Title'])
        story.append(title)
        story.append(Spacer(1, 12))
        
        # User info
        user_info = Paragraph(f"User: {user.email}<br/>Plan: {user.plan}<br/>Generated: {timezone.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal'])
        story.append(user_info)
        story.append(Spacer(1, 12))
        
        # Get data
        today = timezone.now().date()
        month_start = today.replace(day=1)
        
        # Leads data
        total_leads = Lead.objects.filter(user=user).count()
        leads_this_month = Lead.objects.filter(
            user=user,
            created_at__date__gte=month_start
        ).count()
        
        # Email data
        total_emails = EmailLog.objects.filter(user=user).count()
        emails_this_month = EmailLog.objects.filter(
            user=user,
            sent_at__date__gte=month_start
        ).count()
        
        replies_this_month = EmailLog.objects.filter(
            user=user,
            sent_at__date__gte=month_start,
            status='replied'
        ).count()
        
        # Campaign data
        total_campaigns = Campaign.objects.filter(user=user).count()
        active_campaigns = Campaign.objects.filter(user=user, status='active').count()
        
        # Add data to PDF
        data = [
            ("Total Leads", str(total_leads)),
            ("Leads This Month", str(leads_this_month)),
            ("Total Emails Sent", str(total_emails)),
            ("Emails This Month", str(emails_this_month)),
            ("Replies This Month", str(replies_this_month)),
            ("Total Campaigns", str(total_campaigns)),
            ("Active Campaigns", str(active_campaigns)),
        ]
        
        for metric, value in data:
            para = Paragraph(f"<b>{metric}:</b> {value}", styles['Normal'])
            story.append(para)
            story.append(Spacer(1, 6))
        
        # Build PDF
        doc.build(story)
        
        return response
    
    except ImportError:
        return Response(
            {'error': 'PDF export not available. Install reportlab package.'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def dashboard_stats(request):
    """
    Get dashboard statistics
    """
    user = request.user
    
    # Recent activity (last 7 days)
    week_ago = timezone.now() - timedelta(days=7)
    
    recent_leads = Lead.objects.filter(
        user=user,
        created_at__gte=week_ago
    ).count()
    
    recent_emails = EmailLog.objects.filter(
        user=user,
        sent_at__gte=week_ago
    ).count()
    
    recent_replies = EmailLog.objects.filter(
        user=user,
        sent_at__gte=week_ago,
        status='replied'
    ).count()
    
    # Top performing campaigns
    top_campaigns = Campaign.objects.filter(
        user=user
    ).annotate(
        reply_count=Count('emaillog', filter=Q(emaillog__status='replied'))
    ).order_by('-reply_count')[:5]
    
    campaign_data = []
    for campaign in top_campaigns:
        campaign_data.append({
            'id': str(campaign.id),
            'name': campaign.name,
            'emails_sent': campaign.emails_sent,
            'replies': campaign.replies_received,
            'reply_rate': campaign.get_reply_rate(),
        })
    
    # Lead sources breakdown
    lead_sources = Lead.objects.filter(user=user).values('source').annotate(
        count=Count('id')
    ).order_by('-count')
    
    source_data = {item['source']: item['count'] for item in lead_sources}
    
    stats = {
        'recent_activity': {
            'leads_added': recent_leads,
            'emails_sent': recent_emails,
            'replies_received': recent_replies,
        },
        'top_campaigns': campaign_data,
        'lead_sources': source_data,
        'usage': {
            'leads_imported_this_month': user.leads_imported_this_month,
            'emails_sent_this_month': user.emails_sent_this_month,
            'api_calls_this_month': user.api_calls_this_month,
            'limits': user.get_plan_limits(),
        }
    }
    
    return Response(stats)
