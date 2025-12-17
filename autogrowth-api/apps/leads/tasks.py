"""
Celery tasks for leads app
"""
from celery import shared_task
from django.utils import timezone
from django.db import transaction
import csv
import io
import requests
from bs4 import BeautifulSoup
import time
import random

from .models import Lead, LeadImport, ScrapingJob
from apps.auth.models import User


@shared_task(bind=True)
def process_csv_import(self, import_id):
    """
    Process CSV import asynchronously
    """
    try:
        import_record = LeadImport.objects.get(id=import_id)
        import_record.status = 'processing'
        import_record.save(update_fields=['status'])
        
        # Read CSV file
        with open(f"media/{import_record.file_path}", 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        import_record.total_rows = len(rows)
        import_record.save(update_fields=['total_rows'])
        
        imported_count = 0
        failed_count = 0
        error_log = []
        
        user = import_record.user
        
        for i, row in enumerate(rows):
            try:
                # Check if user can import more leads
                if not user.can_import_leads(1):
                    error_log.append({
                        'row': i + 1,
                        'error': 'Monthly lead limit reached'
                    })
                    failed_count += 1
                    continue
                
                # Validate required fields
                if not row.get('name') or not row.get('email'):
                    error_log.append({
                        'row': i + 1,
                        'error': 'Missing required fields: name or email'
                    })
                    failed_count += 1
                    continue
                
                # Check if lead already exists
                if Lead.objects.filter(user=user, email=row['email']).exists():
                    error_log.append({
                        'row': i + 1,
                        'error': 'Lead with this email already exists'
                    })
                    failed_count += 1
                    continue
                
                # Create lead
                lead_data = {
                    'name': row.get('name', '').strip(),
                    'email': row.get('email', '').strip(),
                    'phone': row.get('phone', '').strip() or None,
                    'company': row.get('company', '').strip(),
                    'job_title': row.get('job_title', '').strip(),
                    'website': row.get('website', '').strip() or None,
                    'country': row.get('country', '').strip(),
                    'city': row.get('city', '').strip(),
                    'state': row.get('state', '').strip(),
                    'linkedin_url': row.get('linkedin_url', '').strip() or None,
                    'twitter_handle': row.get('twitter_handle', '').strip(),
                    'source': 'csv',
                }
                
                # Parse custom fields
                custom_fields = {}
                for key, value in row.items():
                    if key not in ['name', 'email', 'phone', 'company', 'job_title', 
                                 'website', 'country', 'city', 'state', 'linkedin_url', 'twitter_handle']:
                        if value.strip():
                            custom_fields[key] = value.strip()
                
                lead_data['custom_fields'] = custom_fields
                
                with transaction.atomic():
                    lead = Lead.objects.create(user=user, **lead_data)
                    user.increment_usage(leads=1)
                    imported_count += 1
                
            except Exception as e:
                error_log.append({
                    'row': i + 1,
                    'error': str(e)
                })
                failed_count += 1
        
        # Update import record
        import_record.status = 'completed'
        import_record.imported_count = imported_count
        import_record.failed_count = failed_count
        import_record.error_log = error_log
        import_record.completed_at = timezone.now()
        import_record.save()
        
        return {
            'imported': imported_count,
            'failed': failed_count,
            'errors': error_log
        }
    
    except LeadImport.DoesNotExist:
        return {'error': 'Import record not found'}
    except Exception as e:
        import_record.status = 'failed'
        import_record.error_log = [{'error': str(e)}]
        import_record.completed_at = timezone.now()
        import_record.save()
        raise self.retry(exc=e, countdown=60, max_retries=3)


@shared_task(bind=True)
def scrape_leads(self, job_id):
    """
    Scrape leads from web sources
    """
    try:
        job = ScrapingJob.objects.get(id=job_id)
        job.status = 'running'
        job.started_at = timezone.now()
        job.save(update_fields=['status', 'started_at'])
        
        user = job.user
        leads_found = 0
        leads_imported = 0
        
        # Simulate web scraping (replace with actual scraping logic)
        # This is a placeholder implementation
        scraped_data = simulate_web_scraping(
            category=job.category,
            location=job.location,
            keywords=job.keywords,
            max_results=job.max_results
        )
        
        for data in scraped_data:
            leads_found += 1
            
            # Check if user can import more leads
            if not user.can_import_leads(1):
                break
            
            # Check if lead already exists
            if Lead.objects.filter(user=user, email=data['email']).exists():
                continue
            
            try:
                with transaction.atomic():
                    lead = Lead.objects.create(
                        user=user,
                        name=data['name'],
                        email=data['email'],
                        company=data.get('company', ''),
                        job_title=data.get('job_title', ''),
                        website=data.get('website'),
                        country=data.get('country', ''),
                        city=data.get('city', ''),
                        linkedin_url=data.get('linkedin_url'),
                        source='scraping',
                        custom_fields={
                            'scraped_from': job.category,
                            'scraped_at': timezone.now().isoformat()
                        }
                    )
                    user.increment_usage(leads=1)
                    leads_imported += 1
                    
            except Exception as e:
                # Log error but continue processing
                continue
        
        # Update job status
        job.status = 'completed'
        job.leads_found = leads_found
        job.leads_imported = leads_imported
        job.completed_at = timezone.now()
        job.save()
        
        return {
            'leads_found': leads_found,
            'leads_imported': leads_imported
        }
    
    except ScrapingJob.DoesNotExist:
        return {'error': 'Scraping job not found'}
    except Exception as e:
        job.status = 'failed'
        job.error_message = str(e)
        job.completed_at = timezone.now()
        job.save()
        raise self.retry(exc=e, countdown=60, max_retries=3)


def simulate_web_scraping(category, location, keywords, max_results):
    """
    Simulate web scraping with mock data
    Replace this with actual scraping logic
    """
    mock_data = []
    
    # Generate mock leads based on category
    categories = {
        'tech': ['Software Engineer', 'Product Manager', 'Data Scientist', 'DevOps Engineer'],
        'marketing': ['Marketing Manager', 'Content Creator', 'SEO Specialist', 'Social Media Manager'],
        'sales': ['Sales Manager', 'Account Executive', 'Business Development', 'Sales Representative'],
        'finance': ['Financial Analyst', 'Accountant', 'Investment Advisor', 'CFO'],
    }
    
    job_titles = categories.get(category, ['Professional', 'Manager', 'Specialist', 'Director'])
    
    for i in range(min(max_results, 50)):  # Limit to 50 for demo
        mock_data.append({
            'name': f'John Doe {i+1}',
            'email': f'john.doe{i+1}@example.com',
            'company': f'Tech Company {i+1}',
            'job_title': random.choice(job_titles),
            'website': f'https://company{i+1}.com',
            'country': location or 'United States',
            'city': 'San Francisco',
            'linkedin_url': f'https://linkedin.com/in/johndoe{i+1}',
        })
    
    return mock_data


@shared_task
def cleanup_old_imports():
    """
    Clean up old import files and records
    """
    from datetime import timedelta
    
    # Delete imports older than 30 days
    cutoff_date = timezone.now() - timedelta(days=30)
    old_imports = LeadImport.objects.filter(created_at__lt=cutoff_date)
    
    for import_record in old_imports:
        try:
            # Delete file
            import os
            file_path = f"media/{import_record.file_path}"
            if os.path.exists(file_path):
                os.remove(file_path)
            
            # Delete record
            import_record.delete()
        except Exception:
            continue
    
    return f"Cleaned up {old_imports.count()} old imports"
