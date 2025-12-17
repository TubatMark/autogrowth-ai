"""
URLs for admin app
"""
from django.urls import path
from . import views

urlpatterns = [
    path('users/', views.user_list, name='admin-user-list'),
    path('users/<int:user_id>/usage/', views.user_usage_stats, name='admin-user-usage'),
    path('users/<int:user_id>/suspend/', views.suspend_user, name='admin-suspend-user'),
    path('users/<int:user_id>/unsuspend/', views.unsuspend_user, name='admin-unsuspend-user'),
    path('stats/', views.system_stats, name='admin-system-stats'),
]
