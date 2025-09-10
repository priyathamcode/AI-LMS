import random
from typing import Dict, List
import json

class ContentGenerator:
    def __init__(self):
        self.templates = {
            'lesson_intro': [
                "In this lesson, we will explore {topic} and understand its key concepts.",
                "Welcome to our comprehensive guide on {topic}. Let's dive into the fundamentals.",
                "Today we'll learn about {topic} and how it applies to real-world scenarios."
            ],
            'quiz_questions': {
                'multiple_choice': [
                    "What is the primary purpose of {concept}?",
                    "Which of the following best describes {concept}?",
                    "How does {concept} relate to {related_concept}?"
                ],
                'true_false': [
                    "{concept} is essential for understanding {topic}.",
                    "The main benefit of {concept} is improved performance.",
                    "{concept} can be implemented without considering {related_concept}."
                ]
            },
            'assignment_prompts': [
                "Analyze the relationship between {concept1} and {concept2} in the context of {topic}.",
                "Create a practical example demonstrating how {concept} can be applied to solve real problems.",
                "Compare and contrast different approaches to implementing {concept}."
            ]
        }

    def generate_lesson_content(self, topic: str, concepts: List[str]) -> Dict[str, str]:
        intro_template = random.choice(self.templates['lesson_intro'])
        intro = intro_template.format(topic=topic)
        
        content_sections = []
        for concept in concepts[:3]:
            section = f"## {concept}\n\n{concept} is a fundamental aspect of {topic}. "
            section += f"Understanding {concept} helps you grasp the broader implications of {topic}. "
            section += f"Key points about {concept} include its practical applications and theoretical foundations."
            content_sections.append(section)
        
        return {
            'introduction': intro,
            'content': '\n\n'.join(content_sections),
            'summary': f"In summary, {topic} encompasses several key concepts including {', '.join(concepts[:3])}."
        }

    def generate_quiz_questions(self, topic: str, concepts: List[str], count: int = 5) -> List[Dict]:
        questions = []
        
        for i in range(min(count, len(concepts))):
            concept = concepts[i]
            question_type = random.choice(['multiple_choice', 'true_false'])
            
            if question_type == 'multiple_choice':
                template = random.choice(self.templates['quiz_questions']['multiple_choice'])
                question_text = template.format(
                    concept=concept, 
                    topic=topic,
                    related_concept=concepts[(i+1) % len(concepts)]
                )
                
                questions.append({
                    'type': 'multiple_choice',
                    'question': question_text,
                    'options': [
                        f"Primary function of {concept}",
                        f"Secondary aspect of {concept}",
                        f"Unrelated to {concept}",
                        f"Advanced application of {concept}"
                    ],
                    'correct_answer': 0
                })
            else:
                template = random.choice(self.templates['quiz_questions']['true_false'])
                question_text = template.format(
                    concept=concept,
                    topic=topic,
                    related_concept=concepts[(i+1) % len(concepts)]
                )
                
                questions.append({
                    'type': 'true_false',
                    'question': question_text,
                    'correct_answer': random.choice([True, False])
                })
        
        return questions

    def generate_assignment(self, topic: str, concepts: List[str], difficulty: str = 'intermediate') -> Dict[str, str]:
        template = random.choice(self.templates['assignment_prompts'])
        
        if len(concepts) >= 2:
            prompt = template.format(
                concept=concepts[0],
                concept1=concepts[0],
                concept2=concepts[1],
                topic=topic
            )
        else:
            prompt = template.format(
                concept=concepts[0] if concepts else topic,
                concept1=topic,
                concept2=topic,
                topic=topic
            )
        
        difficulty_requirements = {
            'beginner': "Provide basic examples and focus on fundamental understanding.",
            'intermediate': "Include practical applications and analyze different approaches.",
            'advanced': "Demonstrate deep understanding with critical analysis and original insights."
        }
        
        return {
            'title': f"Assignment: {topic} Analysis",
            'prompt': prompt,
            'requirements': difficulty_requirements.get(difficulty, difficulty_requirements['intermediate']),
            'estimated_time': {'beginner': 60, 'intermediate': 120, 'advanced': 180}.get(difficulty, 120)
        }

    def enhance_content(self, content: str, keywords: List[str]) -> str:
        enhanced = content
        
        # Add keyword emphasis
        for keyword in keywords[:5]:
            enhanced = enhanced.replace(
                keyword, 
                f"**{keyword}**", 
                1  # Replace only first occurrence
            )
        
        # Add learning objectives
        objectives = [f"Understand {keyword}" for keyword in keywords[:3]]
        learning_objectives = "### Learning Objectives\n" + "\n".join([f"- {obj}" for obj in objectives])
        
        return f"{learning_objectives}\n\n{enhanced}"