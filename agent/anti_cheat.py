"""
Anti-Cheating / AI-Generated Answer Detector
Identifies suspicious patterns in candidate answers
"""

import re
from typing import List


def detect_ai_generated(answer: str) -> dict:
    """
    Detect if answer was likely AI-generated or copied.
    
    Heuristics:
    - Generic AI phrases (as an AI, in conclusion, overall, moreover, therefore)
    - Missing personal pronouns (I, my, we, our)
    - No tool/tech keywords
    - No numbers or metrics
    - Over-formal transitions and polished language
    
    Args:
        answer: Candidate's answer text
        
    Returns:
        Dictionary with ai_generated_suspected, risk_score, and signals
    """
    if not answer or len(answer) < 20:
        return {
            "ai_generated_suspected": False,
            "risk_score": 0,
            "signals": ["Answer too short to analyze"]
        }
    
    answer_lower = answer.lower()
    signals = []
    risk_score = 0
    
    # Check for generic AI phrases
    ai_phrases = [
        "as an ai", "as an artificial intelligence", "in conclusion", "overall",
        "moreover", "furthermore", "therefore", "hence", "thus", "in summary",
        "to summarize", "i must emphasize", "it is important to note",
        "it should be noted", "it goes without saying", "needless to say",
        "in other words", "that said", "all in all", "by and large"
    ]
    
    ai_phrase_count = sum(1 for phrase in ai_phrases if phrase in answer_lower)
    if ai_phrase_count >= 2:
        signals.append("Multiple generic AI transition phrases detected")
        risk_score += 15
    elif ai_phrase_count >= 1:
        risk_score += 8
    
    # Check for personal pronouns
    personal_pronouns = ["i ", "i'", "my ", "we ", "our ", "me ", "us "]
    pronoun_count = sum(1 for pronoun in personal_pronouns if pronoun in answer_lower)
    
    if pronoun_count == 0:
        signals.append("No personal pronouns detected (I, my, we) - lacks personal experience")
        risk_score += 20
    elif pronoun_count < 2:
        risk_score += 10
    
    # Check for technical keywords (healthy answers have some)
    tech_keywords = [
        "python", "java", "javascript", "golang", "rust",
        "sql", "nosql", "mongodb", "postgres", "redis", "kafka",
        "docker", "kubernetes", "aws", "gcp", "azure",
        "rest", "graphql", "microservice", "cache", "database",
        "algorithm", "api", "protocol", "framework", "library"
    ]
    
    tech_keyword_count = sum(1 for kw in tech_keywords if kw in answer_lower)
    if tech_keyword_count == 0:
        signals.append("No technical keywords mentioned - lacks technical depth")
        risk_score += 15
    
    # Check for numbers/metrics (good answers have evidence)
    numbers_found = re.findall(r'\d+%|\d+\s*(ms|seconds|hours|gb|mb|kb|requests|queries|ops|rps)', answer_lower)
    if not numbers_found:
        signals.append("No metrics or measurements provided - lacks concrete evidence")
        risk_score += 10
    
    # Check for over-formality and polish (template-like)
    formal_phrases = [
        "implement", "implementation", "approach", "methodology",
        "leveraging", "utilization", "optimization", "scalability",
        "robust", "efficient", "comprehensive", "systematic"
    ]
    
    formal_count = sum(1 for phrase in formal_phrases if phrase in answer_lower)
    if formal_count >= 8 and pronoun_count == 0:
        signals.append("Over-formal language without personal experience indicators")
        risk_score += 15
    
    # Check for repeated sentence structures (template reuse)
    sentences = re.split(r'[.!?]+', answer_lower)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    if len(sentences) >= 3:
        # Check if many sentences start with similar patterns
        sentence_starts = [re.match(r'(\w+)', s) for s in sentences]
        starts = [m.group(1) for m in sentence_starts if m]
        
        if starts:
            # Count repeated starts
            from collections import Counter
            start_counts = Counter(starts)
            max_repeat = max(start_counts.values()) if start_counts else 1
            
            if max_repeat >= len(sentences) - 1:
                signals.append("Unnatural sentence structure repetition")
                risk_score += 12
    
    # Check answer length confidence (very short = suspicious, very long but generic = suspicious)
    if len(answer) < 100:
        signals.append("Unusually short answer")
        risk_score += 5
    elif len(answer) > 1000 and pronoun_count < 2:
        signals.append("Long answer with no personal experience markers")
        risk_score += 10
    
    # Check for disclaimer phrases (AI often adds these)
    disclaimer_phrases = [
        "i cannot", "i cannot provide", "i cannot guarantee",
        "please note", "it depends", "this is not professional advice",
        "apologies", "unfortunately", "limitation"
    ]
    
    disclaimer_count = sum(1 for phrase in disclaimer_phrases if phrase in answer_lower)
    if disclaimer_count >= 2:
        signals.append("Multiple disclaimer phrases - overly cautious tone")
        risk_score += 8
    
    # Ensure risk_score is 0-100
    risk_score = min(100, max(0, risk_score))
    
    # Determine if AI generated based on thresholds
    ai_generated_suspected = risk_score >= 40
    
    # Add confidence signal if score is moderate
    if 30 <= risk_score < 40:
        signals.append("Some suspicious patterns but inconclusive")
    elif risk_score >= 40:
        signals.append("High likelihood of AI-generated or templated content")
    elif risk_score == 0:
        signals.append("Authentic human response detected")
    
    return {
        "ai_generated_suspected": ai_generated_suspected,
        "risk_score": risk_score,
        "signals": signals
    }


def get_risk_rating(risk_score: int) -> str:
    """
    Get human-readable risk rating.
    
    Args:
        risk_score: Risk score 0-100
        
    Returns:
        Rating string
    """
    if risk_score < 20:
        return "Low Risk"
    elif risk_score < 40:
        return "Medium Risk"
    elif risk_score < 60:
        return "High Risk"
    else:
        return "Very High Risk"
