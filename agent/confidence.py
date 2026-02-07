"""
Confidence Score Calculator
Analyzes answer quality indicators to compute confidence in candidate response
"""

import re
from typing import Optional


def compute_confidence(answer: str) -> dict:
    """
    Compute confidence score based on answer text heuristics.
    
    Analyzes filler words, uncertainty phrases, repetition, and length
    to determine how confident the candidate sounds.
    
    Args:
        answer: Candidate's answer text
        
    Returns:
        Dictionary containing:
            - confidence_score: 1-5 rating
            - signals: breakdown of detected signals
    """
    if not answer:
        return {
            "confidence_score": 1,
            "signals": {
                "filler_word_count": 0,
                "uncertainty_phrase_count": 0,
                "repetition_ratio": 0.0,
                "answer_length": 0
            }
        }
    
    # Normalize answer
    answer_lower = answer.lower().strip()
    answer_length = len(answer)
    
    # Count filler words
    filler_words = ["umm", "uh", "um", "like", "basically", "literally", "you know"]
    filler_count = sum(answer_lower.count(word) for word in filler_words)
    
    # Count uncertainty phrases
    uncertainty_phrases = [
        "i think", "i guess", "maybe", "probably", "sort of", 
        "kind of", "i'm not sure", "i believe", "possibly", "somewhat"
    ]
    uncertainty_count = sum(answer_lower.count(phrase) for phrase in uncertainty_phrases)
    
    # Calculate repetition ratio
    words = re.findall(r'\w+', answer_lower)
    repetition_ratio = _calculate_repetition_ratio(words) if words else 0.0
    
    # Base confidence score
    confidence_score = 5
    
    # Penalize short answers
    if answer_length < 40:
        confidence_score = min(confidence_score, 2)
    elif answer_length < 100:
        confidence_score = min(confidence_score, 3)
    
    # Penalize for filler words
    if filler_count >= 1:
        confidence_score = max(1, confidence_score - 1)
    if filler_count >= 3:
        confidence_score = max(1, confidence_score - 1)
    if filler_count >= 5:
        confidence_score = max(1, confidence_score - 2)
    
    # Penalize for uncertainty phrases
    if uncertainty_count >= 1:
        confidence_score = max(1, confidence_score - 1)
    if uncertainty_count >= 2:
        confidence_score = max(1, confidence_score - 1)
    if uncertainty_count >= 4:
        confidence_score = max(1, confidence_score - 2)
    
    # Penalize for high repetition
    if repetition_ratio > 0.25:
        confidence_score = max(1, confidence_score - 1)
    
    # Ensure valid range
    confidence_score = max(1, min(5, confidence_score))
    
    return {
        "confidence_score": confidence_score,
        "signals": {
            "filler_word_count": filler_count,
            "uncertainty_phrase_count": uncertainty_count,
            "repetition_ratio": round(repetition_ratio, 2),
            "answer_length": answer_length
        }
    }


def _calculate_repetition_ratio(words: list[str]) -> float:
    """
    Calculate ratio of repeated words in answer.
    
    Args:
        words: List of words from answer
        
    Returns:
        Ratio of non-unique words (0.0 to 1.0)
    """
    if len(words) < 2:
        return 0.0
    
    # Count word frequencies
    word_counts = {}
    for word in words:
        # Skip very common words
        if word in ["the", "a", "an", "is", "was", "were", "be", "to", "of", "and", "or", "in"]:
            continue
        word_counts[word] = word_counts.get(word, 0) + 1
    
    if not word_counts:
        return 0.0
    
    # Calculate repetition
    repeated_count = sum(count - 1 for count in word_counts.values() if count > 1)
    total_significant_words = len(words) - len([w for w in words if w in ["the", "a", "an", "is", "was", "were", "be", "to", "of", "and", "or", "in"]])
    
    if total_significant_words == 0:
        return 0.0
    
    return repeated_count / total_significant_words
