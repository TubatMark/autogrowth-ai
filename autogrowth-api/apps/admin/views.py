"""
Admin views for superuser management
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status, permissions
from django.utils import timezone
from django.db.models import Count, Q
from datetime import timedelta

from apps.auth.models import User
from apps.leads.models import Lead
from apps.campaigns.models import Campaign, EmailLog


class IsSuperUser(permissions.BasePermission):
    """
    Custom permission to only allow superusers
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_superuser


@api_view(['GET'])
@permission_classes([IsSuperUser])
def user_list(request):
    """
    List all users (superuser only)
    """
    users = User.objects.all().order_by('-created_at')
    
    # Pagination
    from rest_framework.pagination import PageNumberPagination
    paginator = PageNumberPagination()
    paginated_users = paginator.paginate_queryset(users, request)
    
    user_data = []
    for user in paginated_users:
        user_data.append({
            'id': user.id,
            'email': user.email,
            'username': user.username,
            'plan': user.plan,
            'is_verified': user.is_verified,
            'is_suspended': user.is_suspended,
            'created_at': user.created_at,
            'last_login': user.last_login,
            'leads_count': user.leads.count(),
            'campaigns_count': user.campaigns.count(),
            'emails_sent': user.emails_sent_this_month,
        })
    
    return paginator.get_paginated_response(user_data)


@api_view(['GET'])
@permission_classes([IsSuperUser])
def user_usage_stats(request, user_id):
    """
    Get usage statistics for a specific user
    """
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response(
            {'error': 'User not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Get usage data
    leads_count = user.leads.count()
    campaigns_count = user.campaigns.count()
    emails_sent = EmailLog.objects.filter(user=user).count()
    
    # Monthly usage
    month_start = timezone.now().replace(day=1)
    leads_this_month = user.leads.filter(created_at__gte=month_start).count()
    emails_this_month = EmailLog.objects.filter(
        user=user,
        sent_at__gte=month_start
    ).count()
    
    # Plan limits
    limits = user.get_plan_limits()
    
    # Usage over time (last 30 days)
    usage_data = []
    for i in range(30):
        date = timezone.now().date() - timedelta(days=i)
        day_leads = user.leads.filter(created_at__date=date).count()
        day_emails = EmailLog.objects.filter(
            user=user,
            sent_at__date=date
        ).count()
        
        usage_data.append({
            'date': date.isoformat(),
            'leads': day_leads,
            'emails': day_emails,
        })
    
    stats = {
        'user': {
            'id': user.id,
            'email': user.email,
            'plan': user.plan,
            'created_at': user.created_at,
        },
        'total_usage': {
            'leads': leads_count,
            'campaigns': campaigns_count,
            'emails_sent': emails_sent,
        },
        'monthly_usage': {
            'leads': leads_this_month,
            'emails': emails_this_month,
            'api_calls': user.api_calls_this_month,
        },
        'limits': limits,
        'usage_over_time': usage_data,
    }
    
    return Response(stats)


@api_view(['POST'])
@permission_classes([IsSuperUser])
def suspend_user(request, user_id):
    """
    Suspend a user account
    """
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response(
            {'error': 'User not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if user.is_superuser:
        return Response(
            {'error': 'Cannot suspend superuser'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    user.is_suspended = True
    user.save(update_fields=['is_suspended'])
    
    return Response({'message': 'User suspended successfully'})


@api_view(['POST'])
@permission_classes([IsSuperUser])
def unsuspend_user(request, user_id):
    """
    Unsuspend a user account
    """
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response(
            {'error': 'User not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    user.is_suspended = False
    user.save(update_fields=['is_suspended'])
    
    return Response({'message': 'User unsuspended successfully'})


@api_view(['GET'])
@permission_classes([IsSuperUser])
def system_stats(request):
    """
    Get system-wide statistics
    """
    # User statistics
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    suspended_users = User.objects.filter(is_suspended=True).count()
    
    # Plan distribution
    plan_distribution = User.objects.values('plan').annotate(
        count=Count('id')
    ).order_by('-count')
    
    # Usage statistics
    total_leads = Lead.objects.count()
    total_campaigns = Campaign.objects.count()
    total_emails = EmailLog.objects.count()
    
    # Monthly growth
    month_start = timezone.now().replace(day=1)
    new_users_this_month = User.objects.filter(created_at__gte=month_start).count()
    new_leads_this_month = Lead.objects.filter(created_at__gte=month_start).count()
    new_emails_this_month = EmailLog.objects.filter(sent_at__gte=month_start).count()
    
    # Top users by activity
    top_users = User.objects.annotate(
        leads_count=Count('leads'),
        campaigns_count=Count('campaigns'),
        emails_count=Count('emaillog')
    ).order_by('-leads_count')[:10]
    
    top_users_data = []
    for user in top_users:
        top_users_data.append({
            'id': user.id,
            'email': user.email,
            'plan': user.plan,
            'leads': user.leads_count,
            'campaigns': user.campaigns_count,
            'emails': user.emails_count,
        })
    
    stats = {
        'users': {
            'total': total_users,
            'active': active_users,
            'suspended': suspended_users,
            'new_this_month': new_users_this_month,
        },
        'plan_distribution': {item['plan']: item['count'] for item in plan_distribution},
        'usage': {
            'total_leads': total_leads,
            'total_campaigns': total_campaigns,
            'total_emails': total_emails,
            'leads_this_month': new_leads_this_month,
            'emails_this_month': new_emails_this_month,
        },
        'top_users': top_users_data,
    }
    
    return Response(stats)
