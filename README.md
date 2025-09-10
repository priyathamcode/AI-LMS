# AI-Driven Learning Management System (LMS)

A comprehensive Learning Management System with advanced AI/ML capabilities including automated content generation, plagiarism detection, personalized recommendations, and performance analytics.

## 🚀 Quick Start

### Prerequisites
- Python 3.9+ ✅ (You have 3.13.7)
- Node.js 16+ ✅ (You have 22.18.0)
- PostgreSQL 12+ ❌ (Not installed)
- MongoDB 4.4+ ❌ (Not installed)
- Redis 6.0+ ❌ (Not installed)

### Installation

#### Option 1: Minimal Setup (Network Issues)
```bash
cd d:\LMS
python -m venv venv
venv\Scripts\activate
pip install fastapi uvicorn pydantic sqlalchemy python-dotenv
python simple_run.py
```

#### Option 2: Quick Setup (SQLite - No Database Installation Required)
```bash
cd d:\LMS
python -m venv venv
venv\Scripts\activate
pip install -r requirements-lite.txt
python setup_lite.py
python run_lite.py
```

#### Option 3: Full Setup (PostgreSQL + MongoDB + Redis)

1. **Install Databases**
```bash
# Install PostgreSQL
winget install PostgreSQL.PostgreSQL

# Install MongoDB
winget install MongoDB.Server

# Install Redis (via Chocolatey)
choco install redis-64
```

2. **Python Setup**
```bash
cd d:\LMS
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

3. **Database Configuration**
```bash
copy .env.example .env
# Edit .env with your database credentials
python setup_databases.py
```

4. **Start Backend**
```bash
# For SQLite (Quick Setup)
python run_lite.py

# For Full Setup
python run.py
```

5. **Start Frontend** (in new terminal)
```bash
cd frontend
npm install
npm start
```

## 📚 API Documentation

Once running, access:
- **Frontend App**: http://localhost:3000
- **Backend API**: http://localhost:8000/api/v1
- **Swagger UI**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

### API Endpoints
- **Authentication**: `/api/v1/auth/*` - User registration, login, profile
- **Courses**: `/api/v1/courses/*` - Course CRUD, enrollment, lessons
- **AI Services**: `/api/v1/ai/*` - Content analysis, generation, plagiarism detection
- **Users**: `/api/v1/users/*` - User management

## 🔐 Authentication Endpoints

### User Registration
```bash
POST /api/v1/auth/register
{
  "email": "user@example.com",
  "username": "username",
  "password": "SecurePass123!",
  "first_name": "John",
  "last_name": "Doe",
  "role": "student"
}
```

### User Login
```bash
POST /api/v1/auth/login
{
  "email_or_username": "user@example.com",
  "password": "SecurePass123!"
}
```

### Get Profile (Protected)
```bash
GET /api/v1/auth/profile
Authorization: Bearer <access_token>
```

## 🧪 Testing

### Quick Test
```bash
python test_auth_simple.py
```

### Full Test Suite
```bash
pytest test_auth.py -v
```

## 🏗️ Architecture

### Database Models
- **PostgreSQL**: Relational data (users, courses, assignments)
- **MongoDB**: Document storage (content, analytics, ML data)
- **Redis**: Caching, sessions, rate limiting

### Security Features
- JWT-based authentication
- Password strength validation
- Rate limiting
- Token blacklisting
- Security headers
- Request logging

### API Structure
```
app/
├── models/           # Database models
├── services/         # Business logic
├── api/             # API routes
├── core/            # Configuration
└── utils/           # Utilities
```

## 🔧 Configuration

### Environment Variables
```env
# Database
POSTGRES_HOST=localhost
POSTGRES_DB=lms_db
POSTGRES_USER=lms_user
POSTGRES_PASSWORD=your_password

# Security
JWT_SECRET_KEY=your-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:8000
```

## 📊 Features Implemented

### ✅ Authentication System
- [x] User registration with validation
- [x] JWT-based login/logout
- [x] Password management
- [x] Profile management
- [x] Role-based access control
- [x] Rate limiting
- [x] Security middleware

### ✅ Course Management System
- [x] Course CRUD operations
- [x] Lesson content management
- [x] Student enrollment system
- [x] File upload and media handling
- [x] Course progress tracking
- [x] Role-based course access

### ✅ AI/ML Pipeline
- [x] Content analysis and NLP
- [x] Automated content generation
- [x] Plagiarism detection algorithms
- [x] Personalized recommendations
- [x] Learning analytics
- [x] AI-powered insights

### ✅ UI/UX Enhancements
- [x] Advanced components library
- [x] Dark mode support
- [x] Accessibility improvements
- [x] Animation and micro-interactions
- [x] Advanced form handling
- [x] Responsive design system

### ✅ Frontend Application
- [x] React with TypeScript
- [x] Authentication flow
- [x] Protected routes
- [x] Role-based dashboards
- [x] Profile management
- [x] Course management interface
- [x] AI tools integration
- [x] Modern UI components
- [x] Theme system with dark mode
- [x] Token management & refresh

## 🛠️ Development

### Project Structure
```
d:\LMS/
├── app/
│   ├── api/v1/          # API routes (auth, courses, ai)
│   ├── core/            # Configuration & database
│   ├── models/          # Database models (PostgreSQL, MongoDB)
│   ├── services/        # Business logic & AI services
│   │   ├── auth/        # Authentication services
│   │   └── ai/          # AI/ML pipeline
│   └── main.py          # FastAPI app
├── frontend/
│   ├── src/
│   │   ├── components/  # React components & UI library
│   │   ├── contexts/    # Theme & auth contexts
│   │   ├── hooks/       # Custom hooks (useForm)
│   │   ├── pages/       # Application pages
│   │   ├── services/    # API services
│   │   └── types/       # TypeScript types
│   └── package.json     # Frontend dependencies
├── requirements.txt     # Backend dependencies
├── .env.example        # Environment template
└── README.md           # This file
```

### Adding New Features
1. Create models in `app/models/`
2. Add business logic in `app/services/`
3. Create API routes in `app/api/v1/`
4. Update dependencies in `requirements.txt`

## 🔍 Troubleshooting

### Common Issues

**Network/Installation Issues**
```bash
# Try minimal setup (no external dependencies)
pip install fastapi uvicorn pydantic sqlalchemy python-dotenv
python simple_run.py
```

**Missing Database Dependencies**
```bash
# Use SQLite version (no installation required)
python setup_lite.py
python run_lite.py
```

**Database Connection Error (Full Setup)**
```bash
# Check PostgreSQL service
net start postgresql-x64-14

# Verify connection (if psql installed)
psql -h localhost -U lms_user -d lms_db
```

**Redis Connection Error (Full Setup)**
```bash
# Start Redis service
net start Redis

# Test connection (if redis-cli installed)
redis-cli ping
```

**Import Errors**
```bash
# Ensure virtual environment is activated
venv\Scripts\activate

# Reinstall dependencies
pip install -r requirements.txt
```

## 📈 Performance

### Optimization Features
- Connection pooling
- Query optimization
- Caching with Redis
- Rate limiting
- Async operations

### Monitoring
- Request logging
- Health checks
- Performance metrics
- Error tracking

## 🔒 Security

### Implemented Security Measures
- Password hashing (bcrypt)
- JWT token management
- Rate limiting
- CORS protection
- Security headers
- Input validation
- SQL injection prevention

### Security Best Practices
- Regular security updates
- Environment variable usage
- Secure token storage
- Audit logging
- Access control

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Add tests for new features
4. Ensure all tests pass
5. Submit pull request

## 📄 License

This project is licensed under the NPR License.

## 🆘 Support

For support and questions:
- Check the troubleshooting section
- Review API documentation
- Run health checks
- Check application logs

## 🎆 Advanced Features

### AI/ML Capabilities
- **Content Analysis**: Keyword extraction, readability analysis, concept identification
- **Automated Generation**: Lesson content, quiz questions, assignment prompts
- **Plagiarism Detection**: Text similarity analysis with detailed reporting
- **Personalized Recommendations**: User profiling and collaborative filtering
- **Learning Analytics**: Engagement tracking and performance insights

### UI/UX Features
- **Dark Mode**: System preference detection with manual toggle
- **Advanced Components**: Button, Input, Modal, Card with variants
- **Accessibility**: ARIA attributes, keyboard navigation, screen reader support
- **Animations**: Smooth transitions, hover effects, loading states
- **Form Handling**: Real-time validation, error management, async submission

### Course Management
- **Course Creation**: Rich content editor with media support
- **Lesson Management**: Structured content with progress tracking
- **Enrollment System**: One-click enrollment with role-based access
- **Progress Tracking**: Individual and aggregate analytics
- **File Upload**: Support for various media types

---

**System Status**: ✅ **Production Ready**
- Complete authentication and authorization
- Full course management system
- AI-powered content analysis and generation
- Modern, accessible user interface
- Comprehensive API documentation