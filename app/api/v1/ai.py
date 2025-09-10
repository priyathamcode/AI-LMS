from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.auth.auth_service import get_current_user
from app.services.ai.content_analyzer import ContentAnalyzer
from app.services.ai.content_generator import ContentGenerator
from app.services.ai.plagiarism_detector import PlagiarismDetector
from app.services.ai.recommendation_engine import RecommendationEngine
from app.services.ai.learning_analytics import LearningAnalytics
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter(prefix="/ai", tags=["ai"])

class ContentAnalysisRequest(BaseModel):
    text: str

class ContentGenerationRequest(BaseModel):
    topic: str
    concepts: List[str]
    content_type: str = "lesson"

class PlagiarismCheckRequest(BaseModel):
    submission_text: str
    reference_texts: List[str]

@router.post("/analyze-content")
async def analyze_content(request: ContentAnalysisRequest):
    analyzer = ContentAnalyzer()
    
    keywords = analyzer.extract_keywords(request.text)
    readability = analyzer.analyze_readability(request.text)
    concepts = analyzer.extract_concepts(request.text)
    summary = analyzer.generate_summary(request.text)
    
    return {
        "keywords": keywords,
        "readability": readability,
        "concepts": concepts,
        "summary": summary
    }

@router.post("/generate-content")
async def generate_content(request: ContentGenerationRequest):
    generator = ContentGenerator()
    
    if request.content_type == "lesson":
        content = generator.generate_lesson_content(request.topic, request.concepts)
    elif request.content_type == "quiz":
        content = generator.generate_quiz_questions(request.topic, request.concepts)
    elif request.content_type == "assignment":
        content = generator.generate_assignment(request.topic, request.concepts)
    else:
        raise HTTPException(status_code=400, detail="Invalid content type")
    
    return content

@router.post("/check-plagiarism")
async def check_plagiarism(request: PlagiarismCheckRequest):
    detector = PlagiarismDetector()
    
    results = detector.check_plagiarism(request.submission_text, request.reference_texts)
    report = detector.generate_report(results)
    
    return report

@router.get("/recommendations/{user_id}")
async def get_recommendations(user_id: int, db: Session = Depends(get_db)):
    # Mock data for demonstration
    available_courses = [
        {"id": 1, "title": "Python Basics", "keywords": ["python", "programming"], "difficulty_level": "beginner"},
        {"id": 2, "title": "Data Science", "keywords": ["data", "analysis"], "difficulty_level": "intermediate"}
    ]
    
    user_interactions = {
        user_id: [
            {"course_id": 1, "topic": "programming", "time_spent_minutes": 120, "completed": True, "rating": 4}
        ]
    }
    
    engine = RecommendationEngine()
    engine.build_user_profile(user_id, user_interactions[user_id])
    
    recommendations = engine.generate_recommendations(
        user_id, available_courses, user_interactions
    )
    
    return recommendations

@router.get("/analytics/engagement/{user_id}")
async def get_user_analytics(user_id: int):
    analytics = LearningAnalytics()
    
    # Mock interaction data
    interactions = [
        {"time_spent_minutes": 45, "completed": True},
        {"time_spent_minutes": 60, "completed": False}
    ]
    
    engagement_score = analytics.calculate_engagement_score(interactions)
    
    return {"engagement_score": engagement_score}