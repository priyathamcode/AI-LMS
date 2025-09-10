#!/usr/bin/env python3
"""
Simple LMS startup without complex dependencies
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sqlite3
import hashlib
import json
from datetime import datetime

app = FastAPI(title="LMS API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple database setup
def init_db():
    conn = sqlite3.connect('simple_lms.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE,
            email TEXT UNIQUE,
            password_hash TEXT,
            first_name TEXT,
            last_name TEXT,
            role TEXT DEFAULT 'student'
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY,
            title TEXT,
            description TEXT,
            instructor_id INTEGER,
            created_at TEXT
        )
    ''')
    
    conn.commit()
    conn.close()

# Models
class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    first_name: str
    last_name: str
    role: str = "student"

class UserLogin(BaseModel):
    email_or_username: str
    password: str

class CourseCreate(BaseModel):
    title: str
    description: str = ""

# Routes
@app.get("/")
async def root():
    return {"message": "LMS API is running", "status": "ok"}

@app.get("/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/api/v1/auth/register")
async def register(user: UserCreate):
    conn = sqlite3.connect('simple_lms.db')
    cursor = conn.cursor()
    
    password_hash = hashlib.sha256(user.password.encode()).hexdigest()
    
    try:
        cursor.execute('''
            INSERT INTO users (username, email, password_hash, first_name, last_name, role)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (user.username, user.email, password_hash, user.first_name, user.last_name, user.role))
        
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()
        
        return {"message": "User created successfully", "user_id": user_id}
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(status_code=400, detail="Username or email already exists")

@app.post("/api/v1/auth/login")
async def login(credentials: UserLogin):
    conn = sqlite3.connect('simple_lms.db')
    cursor = conn.cursor()
    
    password_hash = hashlib.sha256(credentials.password.encode()).hexdigest()
    
    cursor.execute('''
        SELECT id, username, email, first_name, last_name, role 
        FROM users 
        WHERE (username = ? OR email = ?) AND password_hash = ?
    ''', (credentials.email_or_username, credentials.email_or_username, password_hash))
    
    user = cursor.fetchone()
    conn.close()
    
    if user:
        return {
            "access_token": f"token_{user[0]}",
            "token_type": "bearer",
            "user": {
                "id": user[0],
                "username": user[1],
                "email": user[2],
                "first_name": user[3],
                "last_name": user[4],
                "role": user[5]
            }
        }
    else:
        raise HTTPException(status_code=401, detail="Invalid credentials")

@app.get("/api/v1/courses/")
async def get_courses():
    conn = sqlite3.connect('simple_lms.db')
    cursor = conn.cursor()
    
    cursor.execute('SELECT id, title, description, instructor_id, created_at FROM courses')
    courses = cursor.fetchall()
    conn.close()
    
    return [
        {
            "id": course[0],
            "title": course[1],
            "description": course[2],
            "instructor_id": course[3],
            "created_at": course[4],
            "status": "published"
        }
        for course in courses
    ]

@app.post("/api/v1/courses/")
async def create_course(course: CourseCreate):
    conn = sqlite3.connect('simple_lms.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO courses (title, description, instructor_id, created_at)
        VALUES (?, ?, ?, ?)
    ''', (course.title, course.description, 1, datetime.now().isoformat()))
    
    conn.commit()
    course_id = cursor.lastrowid
    conn.close()
    
    return {"id": course_id, "title": course.title, "description": course.description}

@app.get("/api/v1/ai/analyze-content")
async def analyze_content():
    return {
        "keywords": ["python", "programming", "learning"],
        "readability": {"word_count": 100, "complexity_score": 0.5},
        "concepts": ["Variables", "Functions"],
        "summary": "This content covers basic programming concepts."
    }

if __name__ == "__main__":
    init_db()
    print("Starting Simple LMS...")
    print("API available at: http://localhost:8001")
    print("Docs available at: http://localhost:8001/docs")
    
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)