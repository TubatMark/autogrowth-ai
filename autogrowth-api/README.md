# AutoGrowth AI - Django REST API

A production-ready Django REST Framework API for AutoGrowth AI, an AI-powered marketing automation platform.

## Features

- **Secure Authentication**: JWT with refresh tokens stored in HttpOnly cookies
- **Multi-tenant Architecture**: Complete user isolation with encrypted sensitive data
- **Rate Limiting**: Protection against DDoS and brute-force attacks
- **Async Processing**: Celery tasks for scraping, email sending, and reports
- **Comprehensive API**: Full CRUD operations for leads, campaigns, and reports
- **Auto-generated Documentation**: OpenAPI/Swagger documentation
- **Production Ready**: Docker setup with PostgreSQL and Redis

## Tech Stack

- **Backend**: Django 4.2 + Django REST Framework
- **Database**: PostgreSQL
- **Cache/Queue**: Redis
- **Async Tasks**: Celery
- **Authentication**: JWT with SimpleJWT
- **Documentation**: drf-spectacular (OpenAPI/Swagger)
- **Containerization**: Docker + Docker Compose

## API Endpoints

### Authentication
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `POST /api/auth/refresh` - Refresh JWT token
- `POST /api/auth/logout` - User logout
- `GET /api/auth/user/` - Get current user
- `PATCH /api/auth/profile/` - Update user profile

### Leads Management
- `GET /api/leads/list/` - List user's leads
- `POST /api/leads/list/` - Create new lead
- `GET /api/leads/{id}/` - Get lead details
- `PATCH /api/leads/{id}/` - Update lead
- `DELETE /api/leads/{id}/` - Delete lead
- `POST /api/leads/import/` - Import leads from CSV
- `POST /api/leads/scrape/` - Start web scraping job
- `GET /api/leads/stats/` - Get lead statistics

### Campaigns
- `GET /api/campaigns/list/` - List campaigns
- `POST /api/campaigns/list/` - Create campaign
- `GET /api/campaigns/{id}/` - Get campaign details
- `POST /api/campaigns/generate-email/` - Generate AI email
- `POST /api/campaigns/send-email/` - Send email
- `GET /api/campaigns/email-logs/` - Get email logs
- `GET /api/campaigns/stats/` - Get campaign statistics

### Reports
- `GET /api/reports/weekly/` - Weekly report
- `GET /api/reports/export/` - Export reports (CSV/PDF)
- `GET /api/reports/dashboard/` - Dashboard statistics

### Admin (Superuser Only)
- `GET /api/admin/users/` - List all users
- `GET /api/admin/users/{id}/usage/` - User usage stats
- `POST /api/admin/users/{id}/suspend/` - Suspend user
- `GET /api/admin/stats/` - System statistics

## Quick Start

### Development Setup

1. **Clone and setup**:
```bash
cd autogrowth-api
cp env.example .env
# Edit .env with your settings
```

2. **Run with Docker**:
```bash
# Development
docker-compose -f docker-compose.dev.yml up --build

# Production
docker-compose up --build
```

3. **Manual setup** (without Docker):
```bash
# Install dependencies
pip install -r requirements.txt

# Setup database
createdb autogrowth
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run development server
python manage.py runserver

# Run Celery worker (in another terminal)
celery -A autogrowth worker --loglevel=info
```

### Environment Variables

Copy `env.example` to `.env` and configure:

```bash
# Required
SECRET_KEY=your-secret-key
DB_PASSWORD=your-db-password
ENCRYPTION_KEY=your-encryption-key

# Optional
DEBUG=True
OPENAI_API_KEY=your-openai-key
EMAIL_HOST=your-smtp-host
```

## Security Features

### Authentication & Authorization
- JWT tokens with 15-minute access token lifetime
- Refresh tokens with 7-day lifetime
- HttpOnly cookies for token storage
- Argon2 password hashing
- Multi-tenant data isolation

### Rate Limiting
- Login: 5 attempts per minute per IP
- Scraping: 10 jobs per hour per IP
- Email sending: 50 emails per hour per user
- API calls: Based on user plan limits

### Data Protection
- Encrypted email and phone fields
- HTTPS enforcement in production
- HSTS headers
- Input validation and sanitization
- SQL injection protection

## Usage Limits by Plan

| Feature | Starter | Growth | Scale |
|---------|---------|--------|-------|
| Leads/month | 1,000 | 5,000 | Unlimited |
| Emails/month | 500 | 2,500 | Unlimited |
| API calls/month | 1,000 | 5,000 | Unlimited |

## API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/api/docs/
- **ReDoc**: http://localhost:8000/api/redoc/
- **OpenAPI Schema**: http://localhost:8000/api/schema/

## Testing

```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test apps.auth
python manage.py test apps.leads

# Run with coverage
coverage run --source='.' manage.py test
coverage report
coverage html
```

## Deployment

### Production Checklist

1. **Environment Variables**:
   - Set `DEBUG=False`
   - Configure production database
   - Set strong `SECRET_KEY` and `ENCRYPTION_KEY`
   - Configure email settings
   - Set `ALLOWED_HOSTS`

2. **Security**:
   - Enable HTTPS
   - Configure firewall
   - Set up monitoring
   - Regular backups

3. **Performance**:
   - Configure Redis for caching
   - Set up CDN for static files
   - Monitor database performance
   - Scale Celery workers as needed

### Docker Production

```bash
# Build and run
docker-compose up --build -d

# Run migrations
docker-compose exec web python manage.py migrate

# Create superuser
docker-compose exec web python manage.py createsuperuser

# Collect static files
docker-compose exec web python manage.py collectstatic --noinput
```

## Monitoring & Maintenance

### Celery Tasks
- Monitor task queues in Redis
- Set up alerts for failed tasks
- Regular cleanup of old data

### Database
- Regular backups
- Monitor query performance
- Clean up old logs and imports

### Logs
- Application logs in `/app/logs/`
- Monitor error rates
- Set up log aggregation

## Contributing

1. Fork the repository
2. Create a feature branch
3. Write tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## License

This project is licensed under the MIT License.
