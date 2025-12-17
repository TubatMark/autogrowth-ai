"""
URLs for campaigns app
"""
from django.urls import path
from . import views

urlpatterns = [
    # Campaign management
    path('list/', views.CampaignListView.as_view(), name='campaign-list'),
    path('<uuid:pk>/', views.CampaignDetailView.as_view(), name='campaign-detail'),
    path('<uuid:campaign_id>/leads/', views.CampaignLeadListView.as_view(), name='campaign-leads'),
    path('<uuid:campaign_id>/add-leads/', views.add_leads_to_campaign, name='add-leads-to-campaign'),
    path('<uuid:campaign_id>/start/', views.start_campaign, name='start-campaign'),
    path('<uuid:campaign_id>/pause/', views.pause_campaign, name='pause-campaign'),
    path('stats/', views.campaign_stats, name='campaign-stats'),
    
    # Email functionality
    path('generate-email/', views.generate_email, name='generate-email'),
    path('send-email/', views.send_email, name='send-email'),
    path('email-logs/', views.email_logs, name='email-logs'),
    
    # Email templates
    path('templates/', views.EmailTemplateListView.as_view(), name='template-list'),
    path('templates/<uuid:pk>/', views.EmailTemplateDetailView.as_view(), name='template-detail'),
    
    # Email sequences
    path('sequences/', views.EmailSequenceListView.as_view(), name='sequence-list'),
    path('sequences/<uuid:pk>/', views.EmailSequenceDetailView.as_view(), name='sequence-detail'),
]
