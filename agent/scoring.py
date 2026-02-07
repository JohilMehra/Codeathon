"""
Answer Scoring Module
Scores answers across multiple dimensions
"""

import re
from typing import Dict


def score_answer(answer: str, topic_rubric: Dict) -> Dict:
    """
    Score a candidate's answer across 5 dimensions.
    
    Scoring dimensions:
    - clarity: 1-5 (structure, explanation quality)
    - technical_accuracy: 1-5 (correctness, no contradictions)
    - completeness: 1-5 (covers approach, tradeoffs, edge cases)
    - depth: 1-5 (details, constraints, reasoning)
    - evidence: 1-5 (metrics, examples, concrete outcomes)
    
    Args:
        answer: Candidate's answer text
        topic_rubric: Topic rubric dictionary with scoring rules
        
    Returns:
        Dictionary with scores for each dimension, each 1-5
    """
    if not answer:
        return {
            "clarity": 1,
            "technical_accuracy": 1,
            "completeness": 1,
            "depth": 1,
            "evidence": 1
        }
    
    answer_lower = answer.lower()
    
    # Calculate clarity
    clarity = _score_clarity(answer, answer_lower)
    
    # Calculate technical accuracy
    scoring_rules = topic_rubric.get("scoring_rules", {})
    technical_keywords = scoring_rules.get("technical_keywords", [])
    technical_accuracy = _score_technical_accuracy(answer_lower, technical_keywords)
    
    # Calculate completeness
    completeness = _score_completeness(answer, answer_lower, topic_rubric)
    
    # Calculate depth
    dependency_keywords = scoring_rules.get("dependency_keywords", [])
    depth = _score_depth(answer_lower, dependency_keywords)
    
    # Calculate evidence
    evidence = _score_evidence(answer, answer_lower)
    
    return {
        "clarity": clarity,
        "technical_accuracy": technical_accuracy,
        "completeness": completeness,
        "depth": depth,
        "evidence": evidence
    }


def _score_clarity(answer: str, answer_lower: str) -> int:
    """
    Score clarity of explanation.
    
    Based on:
    - Sentence structure (average sentence length)
    - Presence of sequential words (first, then, finally)
    - Overall organization
    
    Args:
        answer: Original answer text
        answer_lower: Lowercased answer
        
    Returns:
        Score 1-5
    """
    score = 3
    
    # Check for sequential language
    sequential_words = ["first", "then", "next", "finally", "subsequently", "lastly"]
    sequential_count = sum(1 for word in sequential_words if word in answer_lower)
    
    if sequential_count >= 2:
        score = 5
    elif sequential_count == 1:
        score = 4
    
    # Penalize for very short answers
    if len(answer) < 100:
        score = max(1, score - 2)
    elif len(answer) < 200:
        score = max(1, score - 1)
    
    # Check sentence structure
    sentences = re.split(r'[.!?]+', answer)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    if sentences:
        avg_sentence_length = sum(len(s.split()) for s in sentences) / len(sentences)
        if avg_sentence_length < 5:
            score = max(1, score - 1)
        elif avg_sentence_length > 30:
            score = max(1, score - 1)
    
    return max(1, min(5, score))


def _score_technical_accuracy(answer_lower: str, technical_keywords: list) -> int:
    """
    Score technical accuracy based on keyword presence.
    
    Args:
        answer_lower: Lowercased answer
        technical_keywords: List of expected technical keywords
        
    Returns:
        Score 1-5
    """
    if not technical_keywords:
        return 3
    
    # Count keyword matches
    keyword_matches = sum(1 for kw in technical_keywords if kw.lower() in answer_lower)
    
    # Calculate percentage of keywords covered
    coverage = keyword_matches / len(technical_keywords)
    
    if coverage >= 0.8:
        return 5
    elif coverage >= 0.6:
        return 4
    elif coverage >= 0.4:
        return 3
    elif coverage >= 0.2:
        return 2
    else:
        return 1


def _score_completeness(answer: str, answer_lower: str, topic_rubric: Dict) -> int:
    """
    Score completeness of answer.
    
    Checks for:
    - Approach/methodology
    - Tradeoffs
    - Edge cases
    - Conclusion/result
    
    Args:
        answer: Original answer
        answer_lower: Lowercased answer
        topic_rubric: Topic rubric
        
    Returns:
        Score 1-5
    """
    score = 3
    
    # Check for approach
    approach_keywords = ["approach", "method", "first", "then", "step", "process"]
    has_approach = any(kw in answer_lower for kw in approach_keywords)
    if has_approach:
        score = 4
    
    # Check for tradeoffs
    tradeoff_keywords = ["tradeoff", "however", "but", "limitation", "downside", "alternatively"]
    has_tradeoff = any(kw in answer_lower for kw in tradeoff_keywords)
    if has_tradeoff:
        score = 5
    
    # Check for edge cases
    edge_keywords = ["edge case", "corner case", "special case", "exception", "error"]
    has_edge_cases = any(kw in answer_lower for kw in edge_keywords)
    if has_edge_cases and has_tradeoff:
        score = 5
    
    # Check for conclusion
    conclusion_keywords = ["result", "outcome", "conclusion", "achieved", "delivered"]
    has_conclusion = any(kw in answer_lower for kw in conclusion_keywords)
    
    if not has_conclusion:
        score = max(1, score - 1)
    
    # Penalize short answers
    if len(answer) < 100:
        score = max(1, score - 1)
    
    return max(1, min(5, score))


def _score_depth(answer_lower: str, dependency_keywords: list) -> int:
    """
    Score depth of technical understanding.
    
    Based on:
    - Presence of dependency/related concepts
    - Tradeoff discussion (shows deep thinking)
    - Specific numbers/metrics
    
    Args:
        answer_lower: Lowercased answer
        dependency_keywords: List of dependency keywords from rubric
        
    Returns:
        Score 1-5
    """
    score = 2
    
    # Check dependency keywords
    if dependency_keywords:
        dep_coverage = sum(1 for kw in dependency_keywords if kw.lower() in answer_lower)
        if dep_coverage >= 3:
            score = 5
        elif dep_coverage >= 2:
            score = 4
        elif dep_coverage >= 1:
            score = 3
    
    # Check for tradeoff discussion (depth indicator)
    tradeoff_keywords = ["tradeoff", "limitation", "constraint", "vs", "versus"]
    if any(kw in answer_lower for kw in tradeoff_keywords):
        score = min(5, score + 1)
    
    # Check for specific numbers
    if re.search(r'\d+%|\d+\s*(ms|seconds|hours|GB|MB)', answer_lower):
        score = min(5, score + 1)
    
    return max(1, min(5, score))


def _score_evidence(answer: str, answer_lower: str) -> int:
    """
    Score evidence quality (metrics, examples, tools).
    
    Based on:
    - Presence of numbers/metrics
    - Named tools or technologies
    - Real examples or case studies
    
    Args:
        answer: Original answer
        answer_lower: Lowercased answer
        
    Returns:
        Score 1-5
    """
    score = 2
    evidence_count = 0
    
    # Check for numbers/metrics
    if re.search(r'\d+%|\d+\s*(ms|seconds|hours|requests|queries|times)', answer_lower):
        evidence_count += 2
    
    # Check for tool/technology names (all caps or known patterns)
    tools = ["redis", "kafka", "postgresql", "mongodb", "elasticsearch", "docker", "kubernetes", 
             "aws", "gcp", "azure", "mysql", "nginx", "apache"]
    tool_usage = sum(1 for tool in tools if tool in answer_lower)
    if tool_usage > 0:
        evidence_count += 2
    
    # Check for examples
    example_keywords = ["for example", "for instance", "like", "such as", "specifically"]
    if any(kw in answer_lower for kw in example_keywords):
        evidence_count += 1
    
    # Check for real project/company context
    context_keywords = ["project", "production", "deployed", "user", "customer", "client"]
    if sum(1 for kw in context_keywords if kw in answer_lower) >= 2:
        evidence_count += 1
    
    # Convert evidence count to score
    if evidence_count >= 4:
        score = 5
    elif evidence_count >= 3:
        score = 4
    elif evidence_count >= 2:
        score = 3
    elif evidence_count >= 1:
        score = 2
    
    return max(1, min(5, score))


def calculate_aggregate_score(scores: Dict) -> float:
    """
    Calculate aggregate score from individual dimensions.
    
    Args:
        scores: Dictionary with clarity, accuracy, etc.
        
    Returns:
        Aggregate score 1-5 (average)
    """
    values = scores.values()
    if not values:
        return 0.0
    
    return sum(values) / len(values)
