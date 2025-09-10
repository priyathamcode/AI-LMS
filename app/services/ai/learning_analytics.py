import numpy as np
from typing import Dict, List
from datetime import datetime, timedelta

class LearningAnalytics:
    def calculate_engagement_score(self, interactions: List[Dict]) -> float:
        if not interactions:
            return 0.0
        
        total_time = sum(i.get('time_spent_minutes', 0) for i in interactions)
        sessions = len(interactions)
        avg_session_time = total_time / sessions
        
        # Normalize to 0-1 scale
        engagement = min(avg_session_time / 60, 1.0)
        return round(engagement, 2)

    def predict_completion_probability(self, user_progress: Dict) -> float:
        progress_pct = user_progress.get('completion_percentage', 0)
        time_spent = user_progress.get('time_spent_minutes', 0)
        last_activity = user_progress.get('last_accessed')
        
        if progress_pct > 80:
            return 0.9
        elif progress_pct > 50:
            return 0.7
        elif progress_pct > 20:
            return 0.5
        else:
            return 0.3

    def identify_at_risk_students(self, student_data: List[Dict]) -> List[Dict]:
        at_risk = []
        
        for student in student_data:
            risk_score = 0
            
            # Low engagement
            if student.get('engagement_score', 0) < 0.3:
                risk_score += 3
            
            # Low progress
            if student.get('completion_percentage', 0) < 30:
                risk_score += 2
            
            # Inactive
            last_activity = student.get('last_accessed')
            if last_activity and (datetime.now() - datetime.fromisoformat(last_activity)).days > 7:
                risk_score += 2
            
            if risk_score >= 4:
                at_risk.append({
                    'student_id': student['id'],
                    'risk_score': risk_score,
                    'recommendations': self.generate_intervention_recommendations(student)
                })
        
        return at_risk

    def generate_intervention_recommendations(self, student: Dict) -> List[str]:
        recommendations = []
        
        if student.get('engagement_score', 0) < 0.3:
            recommendations.append("Send engagement reminder")
        
        if student.get('completion_percentage', 0) < 30:
            recommendations.append("Provide additional support materials")
        
        return recommendations

    def calculate_course_effectiveness(self, course_data: Dict) -> Dict:
        completion_rate = course_data.get('completion_rate', 0)
        avg_rating = course_data.get('average_rating', 0)
        engagement = course_data.get('average_engagement', 0)
        
        effectiveness_score = (completion_rate * 0.4 + avg_rating/5 * 0.3 + engagement * 0.3)
        
        return {
            'effectiveness_score': round(effectiveness_score, 2),
            'completion_rate': completion_rate,
            'student_satisfaction': avg_rating,
            'engagement_level': engagement
        }