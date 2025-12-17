# AutoGrowth AI - Complete SaaS MVP

A production-ready SaaS MVP for AI-powered marketing automation, featuring a secure Django REST Framework backend and a modern Next.js 14 frontend.

## 🚀 Features

### Backend (Django REST Framework)
- **Secure Authentication**: JWT with refresh tokens stored in HttpOnly cookies
- **Multi-tenant Architecture**: Complete user isolation with encrypted sensitive data
- **Rate Limiting**: Protection against DDoS and brute-force attacks
- **Async Processing**: Celery tasks for scraping, email sending, and reports
- **Comprehensive API**: Full CRUD operations for leads, campaigns, and reports
- **Auto-generated Documentation**: OpenAPI/Swagger documentation
- **Production Ready**: Docker setup with PostgreSQL and Redis

### Landing Page (Next.js 14)
- **Modern Design**: Clean, flat design with TailwindCSS and Framer Motion
- **Responsive Layout**: Mobile-first approach with beautiful animations
- **Conversion Optimized**: Hero, features, pricing, and testimonials sections
- **Interactive Elements**: Smooth animations and hover effects
- **SEO Ready**: Optimized metadata and structure

### Dashboard Frontend (Next.js 14)
- **Modern UI**: Clean, flat design with TailwindCSS and shadcn/ui
- **Responsive Design**: Mobile-first approach with sidebar navigation
- **Real-time Updates**: React Query for efficient data fetching and caching
- **Form Validation**: React Hook Form with Zod validation
- **Charts & Analytics**: Recharts for beautiful data visualization
- **Protected Routes**: Authentication-based route protection
- **Toast Notifications**: User feedback with Sonner

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Next.js 14    │    │   Django API    │    │   PostgreSQL    │
│   Frontend      │◄──►│   Backend       │◄──►│   Database      │
│   (Port 3000)   │    │   (Port 8000)   │    │   (Port 5432)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       ▼                       │
         │              ┌─────────────────┐              │
         │              │     Redis       │              │
         │              │   (Port 6379)   │              │
         │              └─────────────────┘              │
         │                       │                       │
         │                       ▼                       │
         │              ┌─────────────────┐              │
         │              │     Celery      │              │
         │              │   Workers       │              │
         │              └─────────────────┘              │
         │                                               │
         ▼                                               ▼
┌─────────────────┐                            ┌─────────────────┐
│     Nginx       │                            │   Static Files  │
│  Reverse Proxy  │                            │   & Media       │
│   (Port 80)     │                            └─────────────────┘
└─────────────────┘
```

## 🛠️ Tech Stack

### Backend
- **Framework**: Django 4.2 + Django REST Framework
- **Database**: PostgreSQL 15
- **Cache/Queue**: Redis 7
- **Async Tasks**: Celery
- **Authentication**: JWT with SimpleJWT
- **Documentation**: drf-spectacular (OpenAPI/Swagger)
- **Security**: Argon2, rate limiting, HTTPS enforcement

### Frontend
- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: TailwindCSS
- **UI Components**: shadcn/ui
- **State Management**: TanStack Query (React Query)
- **Forms**: React Hook Form + Zod validation
- **Charts**: Recharts
- **Icons**: Lucide React

### Infrastructure
- **Containerization**: Docker + Docker Compose
- **Reverse Proxy**: Nginx
- **Process Management**: Gunicorn (Django), PM2 (Node.js)

## 📁 Project Structure

```
autogrowth-ai/
├── autogrowth-api/                 # Django Backend
│   ├── autogrowth/                 # Django project settings
│   ├── apps/                       # Django apps
│   │   ├── auth/                   # Authentication & user management
│   │   ├── leads/                  # Lead management & scraping
│   │   ├── campaigns/              # Email campaigns & AI generation
│   │   ├── reports/                # Analytics & reporting
│   │   └── admin/                  # Admin panel
│   ├── requirements.txt            # Python dependencies
│   ├── Dockerfile                  # Backend container
│   └── docker-compose.yml          # Backend services
├── autogrowth-frontend/            # Next.js Frontend
│   ├── src/
│   │   ├── app/                    # App Router pages
│   │   │   ├── (dashboard)/        # Protected dashboard routes
│   │   │   ├── login/              # Authentication pages
│   │   │   └── register/
│   │   ├── components/             # React components
│   │   │   ├── ui/                 # shadcn/ui components
│   │   │   ├── Layout.tsx          # Main layout
│   │   │   └── ProtectedRoute.tsx  # Route protection
│   │   ├── contexts/               # React contexts
│   │   ├── lib/                    # Utilities & API client
│   │   └── styles/                 # Global styles
│   ├── package.json                # Node.js dependencies
│   └── Dockerfile                  # Frontend container
├── docker-compose.fullstack.yml    # Full-stack deployment
├── nginx.conf                      # Reverse proxy config
└── README.md                       # This file
```

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Node.js 18+ (for local development)
- Python 3.11+ (for local development)

### Option 1: Full-Stack Docker Deployment

1. **Clone and setup**:
```bash
git clone <repository-url>
cd autogrowth-ai
```

2. **Configure environment**:
```bash
# Copy environment files
cp autogrowth-api/env.example autogrowth-api/.env
cp autogrowth-frontend/env.local autogrowth-frontend/.env.local

# Edit the .env files with your settings
```

3. **Start all services**:
```bash
docker-compose -f docker-compose.fullstack.yml up --build
```

4. **Access the application**:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/api/docs/
- Admin Panel: http://localhost:8000/admin/

### Option 2: Local Development

#### Backend Setup
```bash
cd autogrowth-api

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup database
createdb autogrowth
python manage.py migrate
python manage.py createsuperuser

# Start services
python manage.py runserver
celery -A autogrowth worker --loglevel=info
```

#### Frontend Setup
```bash
cd autogrowth-frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

## 📊 API Endpoints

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

## 🔐 Security Features

### Backend Security
- **Password Hashing**: Argon2 algorithm
- **JWT Authentication**: Secure token-based auth with refresh tokens
- **Rate Limiting**: Redis-based rate limiting for API endpoints
- **HTTPS Enforcement**: HSTS headers and SSL redirects
- **Input Validation**: Comprehensive validation and sanitization
- **Multi-tenant Isolation**: All queries filtered by user_id
- **Encrypted Fields**: Sensitive data encrypted at rest

### Frontend Security
- **HttpOnly Cookies**: JWT tokens stored securely
- **Protected Routes**: Authentication-based route protection
- **Input Validation**: Client-side validation with Zod
- **XSS Protection**: React's built-in XSS protection
- **CSRF Protection**: Django's CSRF middleware

## 📈 Usage Limits by Plan

| Feature | Starter | Growth | Scale |
|---------|---------|--------|-------|
| Leads/month | 1,000 | 5,000 | Unlimited |
| Emails/month | 500 | 2,500 | Unlimited |
| API calls/month | 1,000 | 5,000 | Unlimited |
| Price | $97/month | $297/month | $597/month |

## 🧪 Testing

### Backend Tests
```bash
cd autogrowth-api
python manage.py test
coverage run --source='.' manage.py test
coverage report
coverage html
```

### Frontend Tests
```bash
cd autogrowth-frontend
npm test
npm run test:coverage
```

## 🚀 Deployment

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

### Docker Production Deployment
```bash
# Build and run
docker-compose -f docker-compose.fullstack.yml up --build -d

# Run migrations
docker-compose exec backend python manage.py migrate

# Create superuser
docker-compose exec backend python manage.py createsuperuser

# Collect static files
docker-compose exec backend python manage.py collectstatic --noinput
```

### Vercel Deployment (Frontend Only)
```bash
cd autogrowth-frontend
npm run build
vercel --prod
```

## 📊 Monitoring & Maintenance

### Health Checks
- Backend: `GET /api/schema/`
- Database: PostgreSQL health check
- Redis: Redis ping check
- Celery: Worker status monitoring

### Logs
- Application logs: `/app/logs/`
- Docker logs: `docker-compose logs [service]`
- Nginx logs: `/var/log/nginx/`

### Backup Strategy
```bash
# Database backup
docker-compose exec db pg_dump -U postgres autogrowth > backup.sql

# Media files backup
docker-compose exec backend tar -czf media-backup.tar.gz /app/media/
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

For support, email support@autogrowth.ai or join our Slack channel.

## 🎯 Roadmap

- [ ] Advanced AI email personalization
- [ ] LinkedIn integration
- [ ] Advanced analytics dashboard
- [ ] Webhook integrations
- [ ] Mobile app
- [ ] White-label solution
- [ ] Advanced automation workflows
- [ ] CRM integrations

---

**Built with ❤️ for modern marketing teams**