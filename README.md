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

#### Option 1: Simple Setup (SQLite - No External Dependencies)
```bash
cd d:\LMS
python -m venv venv
venv\Scripts\activate
pip install fastapi uvicorn pydantic sqlalchemy python-dotenv
python simple_run.py
```
*Access at: http://localhost:8001*

#### Option 2: Full Setup (PostgreSQL + MongoDB + Redis)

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
# For Simple Setup (SQLite)
python simple_run.py

# For Full Setup
python -m uvicorn app.main:app --reload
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
- **Backend API (Full)**: http://localhost:8000/api/v1
- **Backend API (Simple)**: http://localhost:8001/api/v1
- **Swagger UI (Full)**: http://localhost:8000/docs
- **Swagger UI (Simple)**: http://localhost:8001/docs
- **Health Check**: http://localhost:8000/health or http://localhost:8001/health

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

### Quick API Test
```bash
# Test simple setup
curl http://localhost:8001/health

# Test full setup
curl http://localhost:8000/health
```

### Full Test Suite
```bash
pytest tests/ -v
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
# PostgreSQL Database
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=lms_db
POSTGRES_USER=lms_user
POSTGRES_PASSWORD=secure_password

# MongoDB Database
MONGODB_HOST=localhost
MONGODB_PORT=27017
MONGODB_DB=lms_documents
MONGODB_USER=lms_mongo_user
MONGODB_PASSWORD=secure_mongo_password

# Redis Cache
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# JWT Security
SECRET_KEY=your-super-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# AI/ML Configuration
HUGGINGFACE_API_KEY=your-huggingface-api-key
OPENAI_API_KEY=your-openai-api-key
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
PLAGIARISM_THRESHOLD=0.7

# Application
APP_NAME=AI-Driven LMS
DEBUG=true
CORS_ORIGINS=http://localhost:3000,http://localhost:8080

# File Upload
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=10485760
ALLOWED_EXTENSIONS=pdf,docx,txt,md,jpg,png,mp4,mp3
```

## 📊 Features Implemented

### ✅ Core Backend (Full Setup)
- [x] FastAPI with async support
- [x] PostgreSQL + MongoDB + Redis integration
- [x] JWT-based authentication
- [x] Role-based access control
- [x] Security middleware & headers
- [x] Request logging & monitoring
- [x] Health check endpoints
- [x] File upload handling
- [x] CORS configuration

### ✅ Simple Backend (SQLite Setup)
- [x] Basic FastAPI application
- [x] SQLite database
- [x] User registration & login
- [x] Course management
- [x] Simple AI content analysis
- [x] No external dependencies

### ✅ Frontend Application
- [x] React with TypeScript
- [x] Tailwind CSS styling
- [x] Framer Motion animations
- [x] Headless UI components
- [x] React Router navigation
- [x] Axios API integration
- [x] Responsive design

### 🚧 In Development
- [ ] Complete authentication flow
- [ ] Course enrollment system
- [ ] AI/ML pipeline integration
- [ ] Advanced UI components
- [ ] Real-time features
- [ ] Performance analytics

## 🛠️ Development

### Project Structure
```
d:\LMS/
├── app/                 # Full FastAPI application
│   ├── api/v1/          # API routes (auth, courses, ai)
│   ├── core/            # Configuration & database
│   ├── models/          # Database models
│   ├── services/        # Business logic & AI services
│   └── main.py          # Main FastAPI app
├── frontend/            # React TypeScript application
│   ├── src/
│   │   ├── components/  # React components
│   │   ├── contexts/    # React contexts
│   │   ├── hooks/       # Custom hooks
│   │   ├── pages/       # Application pages
│   │   ├── services/    # API services
│   │   └── types/       # TypeScript types
│   └── package.json     # Frontend dependencies
├── tests/               # Test files
├── uploads/             # File uploads directory
├── alembic/             # Database migrations
├── simple_run.py        # Simple SQLite setup
├── requirements.txt     # Full dependencies
├── .env.example         # Environment template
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
# Try simple setup (no external dependencies)
pip install fastapi uvicorn pydantic sqlalchemy python-dotenv
python simple_run.py
```

**Missing Database Dependencies**
```bash
# Use simple SQLite version (no installation required)
python simple_run.py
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

## 🤖 AI/ML Features

### Content Analysis API
```bash
POST /api/v1/ai/analyze-content
{
  "text": "Your content to analyze"
}
```
**Returns:**
- Keyword extraction (top 10 keywords)
- Readability metrics (word count, complexity score)
- Concept identification (capitalized terms)
- Auto-generated summary

### Content Generation API
```bash
POST /api/v1/ai/generate-content
{
  "topic": "Python Programming",
  "concepts": ["variables", "functions", "loops"],
  "content_type": "lesson"  // or "quiz", "assignment"
}
```
**Generates:**
- **Lessons**: Introduction, structured content sections, summary
- **Quizzes**: Multiple choice and true/false questions
- **Assignments**: Topic-specific prompts with difficulty levels

### Plagiarism Detection API
```bash
POST /api/v1/ai/check-plagiarism
{
  "submission_text": "Student submission",
  "reference_texts": ["Reference document 1", "Reference document 2"]
}
```
**Provides:**
- Overall similarity percentage
- Risk level assessment (HIGH/MEDIUM/LOW/MINIMAL)
- Exact match detection
- Suspicious passage identification
- Detailed similarity breakdown

### Personalized Recommendations API
```bash
GET /api/v1/ai/recommendations/{user_id}
```
**Features:**
- User profile building based on interactions
- Course recommendations using collaborative filtering
- Difficulty level matching
- Topic preference analysis

### Learning Analytics API
```bash
GET /api/v1/ai/analytics/engagement/{user_id}
```
**Tracks:**
- Engagement score calculation
- Time spent analysis
- Completion rate metrics
- Performance insights

### AI Implementation Details
- **NLP Processing**: TF-IDF vectorization, cosine similarity
- **Text Analysis**: Regex-based extraction, statistical analysis
- **Similarity Detection**: N-gram fingerprinting, exact match algorithms
- **Content Templates**: Dynamic template system for generation
- **Recommendation Engine**: User profiling and collaborative filtering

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

**System Status**: 🚧 **In Development**
- ✅ Core backend architecture (FastAPI + databases)
- ✅ Simple SQLite setup for quick testing
- ✅ Frontend foundation (React + TypeScript)
- ✅ Basic API endpoints and documentation
- 🚧 Authentication system integration
- 🚧 Course management features
- 🚧 AI/ML pipeline implementation
- 🚧 Complete UI/UX components