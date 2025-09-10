import hashlib
import re
from typing import List, Dict, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class PlagiarismDetector:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 3),
            max_features=5000,
            stop_words='english'
        )
        self.reference_texts = []
        self.reference_hashes = set()

    def preprocess_text(self, text: str) -> str:
        # Remove extra whitespace and normalize
        text = re.sub(r'\s+', ' ', text.strip())
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s.,!?;:]', '', text)
        return text.lower()

    def generate_fingerprints(self, text: str, window_size: int = 5) -> List[str]:
        words = text.split()
        fingerprints = []
        
        for i in range(len(words) - window_size + 1):
            window = ' '.join(words[i:i + window_size])
            fingerprint = hashlib.md5(window.encode()).hexdigest()
            fingerprints.append(fingerprint)
        
        return fingerprints

    def calculate_similarity_score(self, text1: str, text2: str) -> float:
        try:
            texts = [self.preprocess_text(text1), self.preprocess_text(text2)]
            tfidf_matrix = self.vectorizer.fit_transform(texts)
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            return float(similarity)
        except:
            return 0.0

    def detect_exact_matches(self, text1: str, text2: str, min_length: int = 10) -> List[str]:
        text1_clean = self.preprocess_text(text1)
        text2_clean = self.preprocess_text(text2)
        
        matches = []
        words1 = text1_clean.split()
        words2 = text2_clean.split()
        
        for i in range(len(words1) - min_length + 1):
            for j in range(len(words2) - min_length + 1):
                match_length = 0
                while (i + match_length < len(words1) and 
                       j + match_length < len(words2) and
                       words1[i + match_length] == words2[j + match_length]):
                    match_length += 1
                
                if match_length >= min_length:
                    match = ' '.join(words1[i:i + match_length])
                    matches.append(match)
        
        return matches

    def check_plagiarism(self, submission_text: str, reference_texts: List[str]) -> Dict:
        submission_clean = self.preprocess_text(submission_text)
        
        results = {
            'overall_similarity': 0.0,
            'max_similarity': 0.0,
            'suspicious_passages': [],
            'exact_matches': [],
            'similarity_breakdown': []
        }
        
        similarities = []
        all_exact_matches = []
        
        for i, ref_text in enumerate(reference_texts):
            similarity = self.calculate_similarity_score(submission_text, ref_text)
            similarities.append(similarity)
            
            exact_matches = self.detect_exact_matches(submission_text, ref_text)
            if exact_matches:
                all_exact_matches.extend(exact_matches)
            
            results['similarity_breakdown'].append({
                'reference_id': i,
                'similarity_score': similarity,
                'exact_matches_count': len(exact_matches)
            })
        
        if similarities:
            results['overall_similarity'] = np.mean(similarities)
            results['max_similarity'] = max(similarities)
        
        results['exact_matches'] = list(set(all_exact_matches))
        
        # Identify suspicious passages (high similarity segments)
        if results['max_similarity'] > 0.7:
            results['suspicious_passages'] = self.identify_suspicious_passages(
                submission_text, reference_texts
            )
        
        return results

    def identify_suspicious_passages(self, text: str, references: List[str]) -> List[Dict]:
        passages = []
        sentences = re.split(r'[.!?]+', text)
        
        for i, sentence in enumerate(sentences):
            if len(sentence.strip()) < 20:
                continue
                
            max_sim = 0.0
            best_ref = -1
            
            for j, ref in enumerate(references):
                sim = self.calculate_similarity_score(sentence, ref)
                if sim > max_sim:
                    max_sim = sim
                    best_ref = j
            
            if max_sim > 0.8:
                passages.append({
                    'text': sentence.strip(),
                    'similarity_score': max_sim,
                    'reference_index': best_ref,
                    'sentence_index': i
                })
        
        return passages

    def generate_report(self, plagiarism_results: Dict) -> Dict:
        overall_sim = plagiarism_results['overall_similarity']
        
        if overall_sim > 0.8:
            risk_level = 'HIGH'
            recommendation = 'Manual review required - high similarity detected'
        elif overall_sim > 0.5:
            risk_level = 'MEDIUM'
            recommendation = 'Review recommended - moderate similarity detected'
        elif overall_sim > 0.3:
            risk_level = 'LOW'
            recommendation = 'Minor similarities detected - likely acceptable'
        else:
            risk_level = 'MINIMAL'
            recommendation = 'No significant similarities detected'
        
        return {
            'risk_level': risk_level,
            'similarity_percentage': round(overall_sim * 100, 2),
            'recommendation': recommendation,
            'exact_matches_found': len(plagiarism_results['exact_matches']),
            'suspicious_passages_count': len(plagiarism_results['suspicious_passages']),
            'detailed_results': plagiarism_results
        }