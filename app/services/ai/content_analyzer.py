import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re
from typing import List, Dict, Any

class ContentAnalyzer:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')

    def extract_keywords(self, text: str, top_k: int = 10) -> List[str]:
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        word_freq = {}
        for word in words:
            word_freq[word] = word_freq.get(word, 0) + 1
        
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word[0] for word in sorted_words[:top_k]]

    def analyze_readability(self, text: str) -> Dict[str, float]:
        words = len(text.split())
        sentences = len(re.split(r'[.!?]+', text))
        avg_sentence_length = words / max(sentences, 1)
        
        return {
            'word_count': words,
            'sentence_count': sentences,
            'avg_sentence_length': avg_sentence_length,
            'complexity_score': min(avg_sentence_length / 15, 1.0)
        }

    def extract_concepts(self, text: str) -> List[str]:
        # Simple concept extraction using capitalized words
        concepts = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', text)
        return list(set(concepts))[:10]

    def generate_summary(self, text: str, max_sentences: int = 3) -> str:
        sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
        if len(sentences) <= max_sentences:
            return text
        
        # Score sentences by word frequency
        words = text.lower().split()
        word_freq = {}
        for word in words:
            word_freq[word] = word_freq.get(word, 0) + 1
        
        sentence_scores = {}
        for sentence in sentences:
            score = sum(word_freq.get(word.lower(), 0) for word in sentence.split())
            sentence_scores[sentence] = score
        
        top_sentences = sorted(sentence_scores.items(), key=lambda x: x[1], reverse=True)
        return '. '.join([sent[0] for sent in top_sentences[:max_sentences]]) + '.'

    def get_content_embeddings(self, texts: List[str]) -> np.ndarray:
        try:
            return self.vectorizer.fit_transform(texts).toarray()
        except:
            return np.zeros((len(texts), 100))

    def calculate_similarity(self, text1: str, text2: str) -> float:
        try:
            vectors = self.vectorizer.fit_transform([text1, text2])
            similarity = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]
            return float(similarity)
        except:
            return 0.0