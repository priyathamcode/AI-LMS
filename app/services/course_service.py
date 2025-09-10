from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from app.models.course_models import Course, Lesson, Enrollment, LessonProgress
from app.models.postgresql_models import User
from typing import List, Optional
from datetime import datetime

class CourseService:
    def __init__(self, db: Session):
        self.db = db

    def create_course(self, course_data: dict, instructor_id: int) -> Course:
        course = Course(
            title=course_data["title"],
            description=course_data.get("description"),
            instructor_id=instructor_id
        )
        self.db.add(course)
        self.db.commit()
        self.db.refresh(course)
        return course

    def get_course(self, course_id: int) -> Optional[Course]:
        return self.db.query(Course).filter(Course.id == course_id).first()

    def get_courses(self, skip: int = 0, limit: int = 100) -> List[Course]:
        return self.db.query(Course).offset(skip).limit(limit).all()

    def get_instructor_courses(self, instructor_id: int) -> List[Course]:
        return self.db.query(Course).filter(Course.instructor_id == instructor_id).all()

    def update_course(self, course_id: int, course_data: dict) -> Optional[Course]:
        course = self.get_course(course_id)
        if course:
            for key, value in course_data.items():
                setattr(course, key, value)
            self.db.commit()
            self.db.refresh(course)
        return course

    def delete_course(self, course_id: int) -> bool:
        course = self.get_course(course_id)
        if course:
            self.db.delete(course)
            self.db.commit()
            return True
        return False

    def enroll_student(self, user_id: int, course_id: int) -> Enrollment:
        enrollment = Enrollment(user_id=user_id, course_id=course_id)
        self.db.add(enrollment)
        self.db.commit()
        self.db.refresh(enrollment)
        return enrollment

    def get_student_enrollments(self, user_id: int) -> List[Enrollment]:
        return self.db.query(Enrollment).filter(Enrollment.user_id == user_id).all()

    def create_lesson(self, lesson_data: dict) -> Lesson:
        lesson = Lesson(**lesson_data)
        self.db.add(lesson)
        self.db.commit()
        self.db.refresh(lesson)
        return lesson

    def get_course_lessons(self, course_id: int) -> List[Lesson]:
        return self.db.query(Lesson).filter(Lesson.course_id == course_id).order_by(Lesson.order_index).all()

    def update_lesson_progress(self, user_id: int, lesson_id: int, completed: bool = False, time_spent: int = 0) -> LessonProgress:
        progress = self.db.query(LessonProgress).filter(
            and_(LessonProgress.user_id == user_id, LessonProgress.lesson_id == lesson_id)
        ).first()
        
        if not progress:
            progress = LessonProgress(user_id=user_id, lesson_id=lesson_id)
            self.db.add(progress)
        
        progress.completed = completed
        progress.time_spent_minutes += time_spent
        if completed:
            progress.completed_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(progress)
        return progress