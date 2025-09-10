from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.course_service import CourseService
from app.services.auth.auth_service import get_current_user
from app.models.postgresql_models import User
from pydantic import BaseModel
from typing import List, Optional
import os

router = APIRouter(prefix="/courses", tags=["courses"])

class CourseCreate(BaseModel):
    title: str
    description: Optional[str] = None

class CourseResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    instructor_id: int
    status: str
    created_at: str

class LessonCreate(BaseModel):
    course_id: int
    title: str
    content: Optional[str] = None
    order_index: int = 0
    duration_minutes: Optional[int] = None

class EnrollmentResponse(BaseModel):
    id: int
    course_id: int
    status: str
    enrolled_at: str
    progress_percentage: float

@router.post("/", response_model=CourseResponse)
async def create_course(
    course: CourseCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["instructor", "admin"]:
        raise HTTPException(status_code=403, detail="Only instructors can create courses")
    
    service = CourseService(db)
    new_course = service.create_course(course.dict(), current_user.id)
    return new_course

@router.get("/", response_model=List[CourseResponse])
async def get_courses(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    service = CourseService(db)
    return service.get_courses(skip, limit)

@router.get("/my-courses", response_model=List[CourseResponse])
async def get_my_courses(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    service = CourseService(db)
    if current_user.role in ["instructor", "admin"]:
        return service.get_instructor_courses(current_user.id)
    else:
        enrollments = service.get_student_enrollments(current_user.id)
        return [enrollment.course for enrollment in enrollments]

@router.get("/{course_id}", response_model=CourseResponse)
async def get_course(course_id: int, db: Session = Depends(get_db)):
    service = CourseService(db)
    course = service.get_course(course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course

@router.put("/{course_id}", response_model=CourseResponse)
async def update_course(
    course_id: int,
    course_data: CourseCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    service = CourseService(db)
    course = service.get_course(course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    if course.instructor_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to update this course")
    
    updated_course = service.update_course(course_id, course_data.dict())
    return updated_course

@router.delete("/{course_id}")
async def delete_course(
    course_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    service = CourseService(db)
    course = service.get_course(course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    if course.instructor_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to delete this course")
    
    service.delete_course(course_id)
    return {"message": "Course deleted successfully"}

@router.post("/{course_id}/enroll", response_model=EnrollmentResponse)
async def enroll_in_course(
    course_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    service = CourseService(db)
    course = service.get_course(course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    
    enrollment = service.enroll_student(current_user.id, course_id)
    return enrollment

@router.post("/{course_id}/lessons", response_model=dict)
async def create_lesson(
    course_id: int,
    lesson: LessonCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    service = CourseService(db)
    course = service.get_course(course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    if course.instructor_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to add lessons")
    
    lesson_data = lesson.dict()
    lesson_data["course_id"] = course_id
    new_lesson = service.create_lesson(lesson_data)
    return {"id": new_lesson.id, "title": new_lesson.title}

@router.get("/{course_id}/lessons")
async def get_course_lessons(course_id: int, db: Session = Depends(get_db)):
    service = CourseService(db)
    lessons = service.get_course_lessons(course_id)
    return lessons

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    upload_dir = "uploads"
    os.makedirs(upload_dir, exist_ok=True)
    
    file_path = os.path.join(upload_dir, file.filename)
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    return {"filename": file.filename, "file_path": file_path}