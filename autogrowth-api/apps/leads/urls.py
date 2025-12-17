"""
URLs for leads app
"""
from django.urls import path
from . import views

urlpatterns = [
    # Lead management
    path('list/', views.LeadListView.as_view(), name='lead-list'),
    path('<uuid:pk>/', views.LeadDetailView.as_view(), name='lead-detail'),
    path('<uuid:lead_id>/contact-attempts/', views.ContactAttemptListView.as_view(), name='contact-attempts'),
    path('stats/', views.lead_stats, name='lead-stats'),
    
    # Import functionality
    path('import/', views.import_csv, name='import-csv'),
    path('import/<uuid:import_id>/status/', views.import_status, name='import-status'),
    
    # Scraping functionality
    path('scrape/', views.start_scraping, name='start-scraping'),
    path('scrape/<uuid:job_id>/status/', views.scraping_status, name='scraping-status'),
    
    # Tag management
    path('tags/', views.LeadTagListView.as_view(), name='tag-list'),
    path('tags/<uuid:pk>/', views.LeadTagDetailView.as_view(), name='tag-detail'),
    path('<uuid:lead_id>/tags/<uuid:tag_id>/', views.assign_tag, name='assign-tag'),
    path('<uuid:lead_id>/tags/<uuid:tag_id>/remove/', views.remove_tag, name='remove-tag'),
    
    # Bulk operations
    path('bulk-update/', views.bulk_update_leads, name='bulk-update-leads'),
]
