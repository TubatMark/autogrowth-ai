"""
URLs for authentication app
"""
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
    # Authentication endpoints
    path('register/', views.UserRegistrationView.as_view(), name='user-register'),
    path('login/', views.UserLoginView.as_view(), name='user-login'),
    path('refresh/', views.TokenRefreshView.as_view(), name='token-refresh'),
    path('logout/', views.logout_view, name='user-logout'),
    
    # User management
    path('user/', views.UserView.as_view(), name='user-detail'),
    path('profile/', views.UserProfileView.as_view(), name='user-profile'),
    path('change-password/', views.PasswordChangeView.as_view(), name='password-change'),
    
    # API Key management
    path('api-key/generate/', views.generate_api_key, name='generate-api-key'),
    path('api-key/revoke/', views.revoke_api_key, name='revoke-api-key'),
]
