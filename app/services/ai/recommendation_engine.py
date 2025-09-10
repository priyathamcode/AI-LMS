import numpy as np
from typing import List, Dict, Any, Tuple
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer
import json

class RecommendationEngine:
    def __init__(self):
        self.user_profiles = {}
        self.course_features = {}
        self.interaction_matrix = {}
        self.vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')

    def build_user_profile(self, user_id: int, interactions: List[Dict]) -> Dict:
        profile = {
            'preferred_topics': {},
            'difficulty_preference': 'intermediate',
            'learning_pace': 'medium',
            'completion_rate': 0.0,
            'engagement_score': 0.0
        }
        
        if not interactions:
            return profile
        
        # Analyze topic preferences
        topic_scores = {}
        total_time = 0
        completed_courses = 0
        
        for interaction in interactions:
            topic = interaction.get('topic', 'general')
            time_spent = interaction.get('time_spent_minutes', 0)
            completed = interaction.get('completed', False)
            rating = interaction.get('rating', 3)
            
            topic_scores[topic] = topic_scores.get(topic, 0) + (time_spent * rating / 60)
            total_time += time_spent
            if completed:
                completed_courses += 1
        
        profile['preferred_topics'] = dict(sorted(topic_scores.items(), key=lambda x: x[1], reverse=True)[:5])
        profile['completion_rate'] = completed_courses / len(interactions) if interactions else 0
        profile['engagement_score'] = min(total_time / (len(interactions) * 60), 5.0)  # Normalize to 0-5
        
        # Determine difficulty preference
        avg_difficulty = np.mean([self.difficulty_to_score(i.get('difficulty', 'intermediate')) for i in interactions])
        if avg_difficulty < 1.5:
            profile['difficulty_preference'] = 'beginner'
        elif avg_difficulty > 2.5:
            profile['difficulty_preference'] = 'advanced'
        
        self.user_profiles[user_id] = profile
        return profile

    def difficulty_to_score(self, difficulty: str) -> int:
        mapping = {'beginner': 1, 'intermediate': 2, 'advanced': 3}
        return mapping.get(difficulty, 2)

    def extract_course_features(self, course: Dict) -> Dict:
        features = {
            'topics': course.get('keywords', []),
            'difficulty': course.get('difficulty_level', 'intermediate'),
            'duration': course.get('estimated_duration_hours', 10),
            'rating': course.get('average_rating', 3.0),
            'enrollment_count': course.get('total_enrollments', 0),
            'content_keywords': course.get('content_keywords', [])
        }
        
        self.course_features[course['id']] = features
        return features

    def calculate_content_similarity(self, course1_id: int, course2_id: int) -> float:
        if course1_id not in self.course_features or course2_id not in self.course_features:
            return 0.0
        
        features1 = self.course_features[course1_id]
        features2 = self.course_features[course2_id]
        
        # Topic similarity
        topics1 = set(features1['topics'])
        topics2 = set(features2['topics'])
        topic_similarity = len(topics1.intersection(topics2)) / len(topics1.union(topics2)) if topics1.union(topics2) else 0
        
        # Difficulty similarity
        diff1 = self.difficulty_to_score(features1['difficulty'])
        diff2 = self.difficulty_to_score(features2['difficulty'])
        difficulty_similarity = 1 - abs(diff1 - diff2) / 2
        
        # Duration similarity
        duration_similarity = 1 - min(abs(features1['duration'] - features2['duration']) / 20, 1)
        
        return (topic_similarity * 0.5 + difficulty_similarity * 0.3 + duration_similarity * 0.2)

    def collaborative_filtering(self, user_id: int, all_users_interactions: Dict) -> List[Tuple[int, float]]:
        if user_id not in all_users_interactions:
            return []
        
        user_interactions = all_users_interactions[user_id]
        user_courses = set(interaction['course_id'] for interaction in user_interactions)
        
        similar_users = []
        
        for other_user_id, other_interactions in all_users_interactions.items():
            if other_user_id == user_id:
                continue
            
            other_courses = set(interaction['course_id'] for interaction in other_interactions)
            
            # Calculate Jaccard similarity
            intersection = len(user_courses.intersection(other_courses))
            union = len(user_courses.union(other_courses))
            similarity = intersection / union if union > 0 else 0
            
            if similarity > 0.1:  # Minimum similarity threshold
                similar_users.append((other_user_id, similarity))
        
        # Get course recommendations from similar users
        recommendations = {}
        for similar_user_id, similarity in similar_users:
            similar_user_courses = set(interaction['course_id'] for interaction in all_users_interactions[similar_user_id])
            new_courses = similar_user_courses - user_courses
            
            for course_id in new_courses:
                recommendations[course_id] = recommendations.get(course_id, 0) + similarity
        
        return sorted(recommendations.items(), key=lambda x: x[1], reverse=True)

    def content_based_filtering(self, user_id: int, available_courses: List[Dict]) -> List[Tuple[int, float]]:
        if user_id not in self.user_profiles:
            return []
        
        user_profile = self.user_profiles[user_id]
        recommendations = []
        
        for course in available_courses:
            course_features = self.extract_course_features(course)
            score = 0.0
            
            # Topic preference matching
            for topic, preference_score in user_profile['preferred_topics'].items():
                if topic in course_features['topics']:
                    score += preference_score * 0.4
            
            # Difficulty matching
            user_difficulty = user_profile['difficulty_preference']
            course_difficulty = course_features['difficulty']
            if user_difficulty == course_difficulty:
                score += 2.0
            elif abs(self.difficulty_to_score(user_difficulty) - self.difficulty_to_score(course_difficulty)) == 1:
                score += 1.0
            
            # Rating boost
            score += course_features['rating'] * 0.3
            
            # Popularity boost (but not too much)
            popularity_score = min(course_features['enrollment_count'] / 100, 1.0)
            score += popularity_score * 0.2
            
            recommendations.append((course['id'], score))
        
        return sorted(recommendations, key=lambda x: x[1], reverse=True)

    def generate_recommendations(self, user_id: int, available_courses: List[Dict], 
                               all_users_interactions: Dict, limit: int = 10) -> List[Dict]:
        
        # Get content-based recommendations
        content_recs = self.content_based_filtering(user_id, available_courses)
        
        # Get collaborative filtering recommendations
        collab_recs = self.collaborative_filtering(user_id, all_users_interactions)
        
        # Combine recommendations with weighted scoring
        combined_scores = {}
        
        # Weight content-based recommendations
        for course_id, score in content_recs:
            combined_scores[course_id] = score * 0.7
        
        # Add collaborative filtering scores
        for course_id, score in collab_recs:
            combined_scores[course_id] = combined_scores.get(course_id, 0) + score * 0.3
        
        # Sort and format recommendations
        sorted_recs = sorted(combined_scores.items(), key=lambda x: x[1], reverse=True)
        
        recommendations = []
        course_dict = {course['id']: course for course in available_courses}
        
        for course_id, score in sorted_recs[:limit]:
            if course_id in course_dict:
                course = course_dict[course_id]
                recommendations.append({
                    'course_id': course_id,
                    'title': course.get('title', 'Unknown Course'),
                    'description': course.get('description', ''),
                    'confidence_score': min(score / 5.0, 1.0),  # Normalize to 0-1
                    'reasoning': self.generate_reasoning(user_id, course_id, score)
                })
        
        return recommendations

    def generate_reasoning(self, user_id: int, course_id: int, score: float) -> str:
        if user_id not in self.user_profiles or course_id not in self.course_features:
            return "Recommended based on general popularity"
        
        user_profile = self.user_profiles[user_id]
        course_features = self.course_features[course_id]
        
        reasons = []
        
        # Check topic match
        matching_topics = set(user_profile['preferred_topics'].keys()).intersection(set(course_features['topics']))
        if matching_topics:
            reasons.append(f"Matches your interest in {', '.join(list(matching_topics)[:2])}")
        
        # Check difficulty match
        if user_profile['difficulty_preference'] == course_features['difficulty']:
            reasons.append(f"Suitable for your {course_features['difficulty']} level")
        
        # Check rating
        if course_features['rating'] > 4.0:
            reasons.append("Highly rated by other students")
        
        return "; ".join(reasons) if reasons else "Recommended based on your learning patterns"