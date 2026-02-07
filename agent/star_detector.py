"""
STAR Framework Detector
Identifies presence of Situation, Task, Action, Result components in answers
"""

import re
from typing import Set


def detect_star(answer: str) -> dict:
    """
    Detect STAR framework components in candidate answer.
    
    STAR (Situation, Task, Action, Result) is a behavioral interview technique
    for structuring answers to competency-based questions.
    
    Args:
        answer: Candidate's answer text
        
    Returns:
        Dictionary containing:
            - situation: bool
            - task: bool
            - action: bool
            - result: bool
            - missing_parts: list of missing components
            - indicators: dict of detected phrases
    """
    if not answer:
        return {
            "situation": False,
            "task": False,
            "action": False,
            "result": False,
            "missing_parts": ["Situation", "Task", "Action", "Result"],
            "indicators": {}
        }
    
    answer_lower = answer.lower()
    
    # Define keyword lists for each component
    situation_keywords = [
        "when", "during", "in my internship", "in my project", "at my college",
        "at my company", "in my previous role", "while i was", "in the past",
        "one time", "previously", "at a startup", "in my experience"
    ]
    
    task_keywords = [
        "goal", "task", "responsibility", "had to", "assigned", "needed to",
        "was asked to", "tasked with", "was responsible for", "objective",
        "challenge", "problem", "requirement", "asked to"
    ]
    
    action_keywords = [
        "i implemented", "i built", "i designed", "i created", "i developed",
        "i optimized", "i refactored", "i wrote", "i engineered", "i architected",
        "i led", "i managed", "i organized", "i proposed", "i initiated",
        "implemented", "built", "designed", "created", "developed", "optimized"
    ]
    
    result_keywords = [
        "improved", "reduced", "increased", "result", "impact", "achieved",
        "delivered", "completed", "solved", "fixed", "enhanced", "success",
        "outcome", "output", "led to", "resulted in", "metrics showed"
    ]
    
    # Check for each component
    situation_found = _detect_component(answer_lower, situation_keywords)
    task_found = _detect_component(answer_lower, task_keywords)
    action_found = _detect_component(answer_lower, action_keywords)
    result_found = _detect_component(answer_lower, result_keywords)
    
    # Determine missing parts
    missing_parts = []
    if not situation_found:
        missing_parts.append("Situation")
    if not task_found:
        missing_parts.append("Task")
    if not action_found:
        missing_parts.append("Action")
    if not result_found:
        missing_parts.append("Result")
    
    # Extract indicator phrases
    indicators = {
        "situation_indicators": _extract_matching_phrases(answer_lower, situation_keywords),
        "task_indicators": _extract_matching_phrases(answer_lower, task_keywords),
        "action_indicators": _extract_matching_phrases(answer_lower, action_keywords),
        "result_indicators": _extract_matching_phrases(answer_lower, result_keywords)
    }
    
    return {
        "situation": situation_found,
        "task": task_found,
        "action": action_found,
        "result": result_found,
        "missing_parts": missing_parts,
        "indicators": indicators
    }


def _detect_component(answer_lower: str, keywords: list[str]) -> bool:
    """
    Check if any keyword from list appears in answer.
    
    Args:
        answer_lower: Lowercased answer text
        keywords: List of keywords to search for
        
    Returns:
        True if any keyword found, False otherwise
    """
    for keyword in keywords:
        if keyword in answer_lower:
            return True
    return False


def _extract_matching_phrases(answer_lower: str, keywords: list[str]) -> list[str]:
    """
    Extract phrases from answer that match keywords.
    
    Args:
        answer_lower: Lowercased answer text
        keywords: List of keywords to find
        
    Returns:
        List of matching phrases found
    """
    found_phrases = []
    for keyword in keywords:
        if keyword in answer_lower:
            found_phrases.append(keyword)
    return list(set(found_phrases))  # Remove duplicates


def get_star_completeness_score(star_dict: dict) -> float:
    """
    Calculate STAR completeness as percentage (0.0 to 1.0).
    
    Args:
        star_dict: Output from detect_star()
        
    Returns:
        Percentage of STAR components present (0.0-1.0)
    """
    components_present = sum([
        star_dict.get("situation", False),
        star_dict.get("task", False),
        star_dict.get("action", False),
        star_dict.get("result", False)
    ])
    return components_present / 4.0
