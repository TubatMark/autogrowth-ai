"""
Tests for leads app
"""
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from apps.leads.models import Lead, LeadTag

User = get_user_model()


class LeadManagementTest(APITestCase):
    """Test lead management"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)
    
    def test_create_lead_success(self):
        """Test successful lead creation"""
        data = {
            'name': 'John Doe',
            'email': 'john@example.com',
            'company': 'Test Company',
            'job_title': 'Software Engineer'
        }
        
        response = self.client.post(reverse('lead-list'), data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Lead.objects.filter(email='john@example.com').exists())
    
    def test_create_lead_duplicate_email(self):
        """Test lead creation with duplicate email"""
        Lead.objects.create(
            user=self.user,
            name='Existing Lead',
            email='john@example.com'
        )
        
        data = {
            'name': 'John Doe',
            'email': 'john@example.com',
            'company': 'Test Company'
        }
        
        response = self.client.post(reverse('lead-list'), data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_list_leads(self):
        """Test listing leads"""
        Lead.objects.create(
            user=self.user,
            name='Lead 1',
            email='lead1@example.com'
        )
        Lead.objects.create(
            user=self.user,
            name='Lead 2',
            email='lead2@example.com'
        )
        
        response = self.client.get(reverse('lead-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 2)
    
    def test_update_lead(self):
        """Test updating a lead"""
        lead = Lead.objects.create(
            user=self.user,
            name='John Doe',
            email='john@example.com'
        )
        
        data = {'name': 'John Smith'}
        response = self.client.patch(reverse('lead-detail', kwargs={'pk': lead.id}), data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        lead.refresh_from_db()
        self.assertEqual(lead.name, 'John Smith')
    
    def test_delete_lead(self):
        """Test deleting a lead"""
        lead = Lead.objects.create(
            user=self.user,
            name='John Doe',
            email='john@example.com'
        )
        
        response = self.client.delete(reverse('lead-detail', kwargs={'pk': lead.id}))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Lead.objects.filter(id=lead.id).exists())


class LeadTagTest(APITestCase):
    """Test lead tagging"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)
        self.lead = Lead.objects.create(
            user=self.user,
            name='John Doe',
            email='john@example.com'
        )
    
    def test_create_tag(self):
        """Test creating a lead tag"""
        data = {
            'name': 'Hot Lead',
            'color': '#FF0000'
        }
        
        response = self.client.post(reverse('tag-list'), data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(LeadTag.objects.filter(name='Hot Lead').exists())
    
    def test_assign_tag_to_lead(self):
        """Test assigning a tag to a lead"""
        tag = LeadTag.objects.create(
            user=self.user,
            name='Hot Lead'
        )
        
        response = self.client.post(
            reverse('assign-tag', kwargs={'lead_id': self.lead.id, 'tag_id': tag.id})
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(self.lead.tag_assignments.filter(tag=tag).exists())
    
    def test_remove_tag_from_lead(self):
        """Test removing a tag from a lead"""
        tag = LeadTag.objects.create(
            user=self.user,
            name='Hot Lead'
        )
        self.lead.tag_assignments.create(tag=tag)
        
        response = self.client.delete(
            reverse('remove-tag', kwargs={'lead_id': self.lead.id, 'tag_id': tag.id})
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(self.lead.tag_assignments.filter(tag=tag).exists())


class LeadStatsTest(APITestCase):
    """Test lead statistics"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)
        
        # Create test leads
        Lead.objects.create(
            user=self.user,
            name='Lead 1',
            email='lead1@example.com',
            status='new'
        )
        Lead.objects.create(
            user=self.user,
            name='Lead 2',
            email='lead2@example.com',
            status='contacted'
        )
        Lead.objects.create(
            user=self.user,
            name='Lead 3',
            email='lead3@example.com',
            status='converted'
        )
    
    def test_lead_stats(self):
        """Test lead statistics endpoint"""
        response = self.client.get(reverse('lead-stats'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        data = response.data
        self.assertEqual(data['total_leads'], 3)
        self.assertEqual(data['leads_by_status']['new'], 1)
        self.assertEqual(data['leads_by_status']['contacted'], 1)
        self.assertEqual(data['leads_by_status']['converted'], 1)
