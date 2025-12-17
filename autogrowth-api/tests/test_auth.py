"""
Tests for authentication app
"""
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from apps.auth.models import UserProfile

User = get_user_model()


class UserRegistrationTest(APITestCase):
    """Test user registration"""
    
    def test_user_registration_success(self):
        """Test successful user registration"""
        data = {
            'email': 'test@example.com',
            'username': 'testuser',
            'password': 'testpass123',
            'password_confirm': 'testpass123',
            'plan': 'starter'
        }
        
        response = self.client.post(reverse('user-register'), data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(email='test@example.com').exists())
        
        # Check if user profile was created
        user = User.objects.get(email='test@example.com')
        self.assertTrue(hasattr(user, 'profile'))
    
    def test_user_registration_password_mismatch(self):
        """Test registration with mismatched passwords"""
        data = {
            'email': 'test@example.com',
            'username': 'testuser',
            'password': 'testpass123',
            'password_confirm': 'differentpass',
            'plan': 'starter'
        }
        
        response = self.client.post(reverse('user-register'), data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_user_registration_duplicate_email(self):
        """Test registration with duplicate email"""
        User.objects.create_user(
            email='test@example.com',
            username='existing',
            password='testpass123'
        )
        
        data = {
            'email': 'test@example.com',
            'username': 'newuser',
            'password': 'testpass123',
            'password_confirm': 'testpass123',
            'plan': 'starter'
        }
        
        response = self.client.post(reverse('user-register'), data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class UserLoginTest(APITestCase):
    """Test user login"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='testpass123'
        )
    
    def test_user_login_success(self):
        """Test successful user login"""
        data = {
            'email': 'test@example.com',
            'password': 'testpass123'
        }
        
        response = self.client.post(reverse('user-login'), data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access_token', response.data)
        self.assertIn('refresh_token', response.data)
    
    def test_user_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        data = {
            'email': 'test@example.com',
            'password': 'wrongpassword'
        }
        
        response = self.client.post(reverse('user-login'), data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_user_login_suspended_user(self):
        """Test login with suspended user"""
        self.user.is_suspended = True
        self.user.save()
        
        data = {
            'email': 'test@example.com',
            'password': 'testpass123'
        }
        
        response = self.client.post(reverse('user-login'), data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class UserProfileTest(APITestCase):
    """Test user profile management"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='testpass123'
        )
        UserProfile.objects.create(user=self.user)
        self.client.force_authenticate(user=self.user)
    
    def test_get_user_profile(self):
        """Test getting user profile"""
        response = self.client.get(reverse('user-profile'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['user']['email'], 'test@example.com')
    
    def test_update_user_profile(self):
        """Test updating user profile"""
        data = {
            'company_name': 'Test Company',
            'phone_number': '+1234567890',
            'timezone': 'America/New_York'
        }
        
        response = self.client.patch(reverse('user-profile'), data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.company_name, 'Test Company')


class PasswordChangeTest(APITestCase):
    """Test password change"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='oldpass123'
        )
        self.client.force_authenticate(user=self.user)
    
    def test_password_change_success(self):
        """Test successful password change"""
        data = {
            'old_password': 'oldpass123',
            'new_password': 'newpass123',
            'new_password_confirm': 'newpass123'
        }
        
        response = self.client.post(reverse('password-change'), data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Verify password was changed
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('newpass123'))
    
    def test_password_change_wrong_old_password(self):
        """Test password change with wrong old password"""
        data = {
            'old_password': 'wrongpass',
            'new_password': 'newpass123',
            'new_password_confirm': 'newpass123'
        }
        
        response = self.client.post(reverse('password-change'), data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
