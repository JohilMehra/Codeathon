"""
Rubric Engine Module
Loads interview rubrics and provides weakness/dependency detection
"""

import json
import re
from typing import Optional, List, Dict


def load_topics(path: str = "rubrics/topics.json") -> List[Dict]:
    """
    Load interview topics from JSON file.
    
    Args:
        path: Path to topics.json file
        
    Returns:
        List of topic dictionaries, empty list if load fails
    """
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def load_dependency_map(path: str = "rubrics/dependency_map.json") -> Dict:
    """
    Load topic dependency map from JSON file.
    
    Args:
        path: Path to dependency_map.json file
        
    Returns:
        Dictionary mapping topics to dependencies, empty dict if load fails
    """
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def detect_topic_from_answer(answer: str, topics: List[Dict]) -> Optional[str]:
    """
    Detect most likely interview topic from answer text.
    
    Uses keyword matching against technical_keywords in scoring_rules.
    
    Args:
        answer: Candidate's answer text
        topics: List of topic dictionaries
        
    Returns:
        Topic name if match found, None otherwise
    """
    if not answer or not topics:
        return None
    
    answer_lower = answer.lower()
    best_match = None
    best_score = 0
    
    for topic in topics:
        score = 0
        topic_name = topic.get("topic", "")
        
        # Check technical keywords
        scoring_rules = topic.get("scoring_rules", {})
        technical_keywords = scoring_rules.get("technical_keywords", [])
        
        for keyword in technical_keywords:
            if keyword.lower() in answer_lower:
                score += 2
        
        # Check must_include items
        must_include = topic.get("must_include", [])
        for item in must_include:
            if item.lower() in answer_lower:
                score += 1
        
        # Update best match
        if score > best_score:
            best_score = score
            best_match = topic_name
    
    return best_match


def check_missing_dependencies(
    answer: str, 
    topic: str, 
    dependency_map: Dict
) -> List[str]:
    """
    Check for missing dependency concepts in answer.
    
    Args:
        answer: Candidate's answer text
        topic: Current topic being evaluated
        dependency_map: Topic dependency mapping
        
    Returns:
        List of missing dependency concepts
    """
    if not answer or topic not in dependency_map:
        return []
    
    answer_lower = answer.lower()
    dependencies = dependency_map.get(topic, [])
    missing = []
    
    for dep in dependencies:
        dep_lower = dep.lower()
        # Check if dependency mentioned in answer
        if dep_lower not in answer_lower:
            # Also check for variations
            if not _contains_concept(answer_lower, dep_lower):
                missing.append(dep)
    
    return missing


def detect_weaknesses(answer: str, topic_rubric: Dict) -> List[str]:
    """
    Detect weaknesses in answer based on rubric.
    
    Checks for:
    - missing_metrics: no numbers or statistics
    - generic_answer: no technical keywords
    - no_tradeoffs: missing tradeoff discussion
    - too_short: insufficient length
    - dependency_gap: missing dependency keywords
    - no_examples: missing concrete examples
    - missing_approach: no methodology/steps
    
    Args:
        answer: Candidate's answer text
        topic_rubric: Topic rubric dictionary
        
    Returns:
        List of detected weakness types
    """
    if not answer:
        return ["empty_answer"]
    
    weaknesses = []
    answer_lower = answer.lower()
    answer_length = len(answer)
    
    # Check for metrics/numbers
    if not re.search(r'\d+%|\d+\s*(ms|seconds|hours|times|requests|queries)', answer_lower):
        weaknesses.append("missing_metrics")
    
    # Check for technical keywords
    scoring_rules = topic_rubric.get("scoring_rules", {})
    technical_keywords = scoring_rules.get("technical_keywords", [])
    
    tech_keyword_count = sum(1 for kw in technical_keywords if kw.lower() in answer_lower)
    if tech_keyword_count < 2:
        weaknesses.append("shallow_technical_depth")
    
    # Check for trade-off discussion
    tradeoff_keywords = ["however", "but", "tradeoff", "limitation", "downside", "vs", "versus", "alternatively"]
    if not any(kw in answer_lower for kw in tradeoff_keywords):
        weaknesses.append("no_tradeoffs")
    
    # Check answer length
    if answer_length < 50:
        weaknesses.append("too_short")
    elif answer_length < 150:
        weaknesses.append("incomplete_answer")
    
    # Check for dependency keywords
    scoring_rules = topic_rubric.get("scoring_rules", {})
    dependency_keywords = scoring_rules.get("dependency_keywords", [])
    
    if dependency_keywords and not any(kw.lower() in answer_lower for kw in dependency_keywords):
        weaknesses.append("dependency_gap")
    
    # Check for concrete examples
    example_keywords = ["for example", "for instance", "example", "like", "such as", "specifically"]
    if not any(kw in answer_lower for kw in example_keywords):
        weaknesses.append("no_concrete_examples")
    
    # Check for approach/methodology
    approach_keywords = ["first", "then", "next", "finally", "step", "approach", "method", "process"]
    if not any(kw in answer_lower for kw in approach_keywords):
        weaknesses.append("missing_methodology")
    
    return weaknesses


def get_good_signals(answer: str, topic_rubric: Dict) -> List[str]:
    """
    Identify good signals in answer based on rubric.
    
    Args:
        answer: Candidate's answer text
        topic_rubric: Topic rubric dictionary
        
    Returns:
        List of identified good signals
    """
    answer_lower = answer.lower()
    signals = []
    
    # Check good signals from rubric
    good_signals_list = topic_rubric.get("good_signals", [])
    for signal in good_signals_list:
        if signal.lower() in answer_lower:
            signals.append(signal)
    
    # Check for technical correctness
    must_include = topic_rubric.get("must_include", [])
    for item in must_include:
        if item.lower() in answer_lower:
            signals.append(f"included: {item}")
    
    return signals


def _contains_concept(text: str, concept: str) -> bool:
    """
    Check if concept or variations exist in text.
    
    Args:
        text: Text to search
        concept: Concept to find
        
    Returns:
        True if concept found
    """
    # Split concept and check partial matches
    parts = concept.split()
    if len(parts) == 1:
        return concept in text
    
    # For multi-word concepts, check if all parts appear close together
    for part in parts:
        if part not in text:
            return False
    
    return True


def get_topic_by_name(topics: List[Dict], name: str) -> Optional[Dict]:
    """
    Retrieve topic dictionary by name.
    
    Args:
        topics: List of topic dictionaries
        name: Topic name to find
        
    Returns:
        Topic dictionary if found, None otherwise
    """
    for topic in topics:
        if topic.get("topic") == name:
            return topic
    return None
