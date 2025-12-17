"""
URLs for reports app
"""
from django.urls import path
from . import views

urlpatterns = [
    path('weekly/', views.weekly_report, name='weekly-report'),
    path('export/', views.export_report, name='export-report'),
    path('dashboard/', views.dashboard_stats, name='dashboard-stats'),
]
