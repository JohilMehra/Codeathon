"""
Final Hiring Decision Engine
Computes hire/hold/reject decision based on interview performance metrics
"""

from typing import List, Dict
from statistics import mean, stdev


def compute_final_decision(
    score_history: List[Dict],
    weakness_history: List[List[str]],
    confidence_history: List[int],
    resume_match_score: int = 75
) -> Dict:
    """
    Compute final hiring decision based on interview metrics.
    
    Decision Rules:
    - Reject if technical_accuracy_avg < 3
    - Reject if evidence_avg < 2
    - Hold if confidence_avg < 3 OR too many weaknesses
    - Hire if overall_avg >= 3.8 AND technical_accuracy_avg >= 3.5 AND evidence_avg >= 3
    - Otherwise Hold
    
    Args:
        score_history: List of score dictionaries from each turn
        weakness_history: List of weakness lists from each turn
        confidence_history: List of confidence scores from each turn
        resume_match_score: Resume match score 0-100
        
    Returns:
        Decision dictionary with reasoning
    """
    if not score_history:
        return {
            "decision": "Hold",
            "confidence_in_decision": 1,
            "role_fit": "Fullstack",
            "reasoning": ["Insufficient data for evaluation"],
            "score_summary": {
                "clarity_avg": 0,
                "technical_accuracy_avg": 0,
                "completeness_avg": 0,
                "depth_avg": 0,
                "evidence_avg": 0,
                "confidence_avg": 0,
                "overall_avg": 0
            }
        }
    
    # Calculate averages for each dimension
    clarity_scores = [s.get("clarity", 0) for s in score_history if "clarity" in s]
    technical_accuracy_scores = [s.get("technical_accuracy", 0) for s in score_history if "technical_accuracy" in s]
    completeness_scores = [s.get("completeness", 0) for s in score_history if "completeness" in s]
    depth_scores = [s.get("depth", 0) for s in score_history if "depth" in s]
    evidence_scores = [s.get("evidence", 0) for s in score_history if "evidence" in s]
    
    clarity_avg = mean(clarity_scores) if clarity_scores else 0
    technical_accuracy_avg = mean(technical_accuracy_scores) if technical_accuracy_scores else 0
    completeness_avg = mean(completeness_scores) if completeness_scores else 0
    depth_avg = mean(depth_scores) if depth_scores else 0
    evidence_avg = mean(evidence_scores) if evidence_scores else 0
    confidence_avg = mean(confidence_history) if confidence_history else 0
    
    # Calculate overall average
    all_scores = clarity_scores + technical_accuracy_scores + completeness_scores + depth_scores + evidence_scores
    overall_avg = mean(all_scores) if all_scores else 0
    
    # Flatten weakness history and count
    all_weaknesses = []
    for weakness_list in weakness_history:
        all_weaknesses.extend(weakness_list)
    weakness_count = len(all_weaknesses)
    unique_weakness_types = len(set(all_weaknesses))
    
    # Apply decision rules
    reasoning = []
    decision = "Hold"
    confidence_in_decision = 3
    
    # Rule 1: Reject if technical accuracy too low
    if technical_accuracy_avg < 3:
        decision = "Reject"
        confidence_in_decision = 5
        reasoning.append(f"Technical accuracy average ({technical_accuracy_avg:.2f}) below threshold of 3.0")
    
    # Rule 2: Reject if evidence too low
    elif evidence_avg < 2:
        decision = "Reject"
        confidence_in_decision = 5
        reasoning.append(f"Evidence score average ({evidence_avg:.2f}) below threshold of 2.0 - insufficient concrete examples")
    
    # Rule 3: Hold if confidence too low or too many weaknesses
    elif confidence_avg < 3:
        decision = "Hold"
        confidence_in_decision = 4
        reasoning.append(f"Confidence level low ({confidence_avg:.2f}/5) - candidate answers lack conviction")
    
    elif unique_weakness_types >= 4:
        decision = "Hold"
        confidence_in_decision = 3
        reasoning.append(f"Multiple weakness types detected ({unique_weakness_types}) - needs improvement in several areas")
    
    # Rule 4: Hire if all criteria met
    elif overall_avg >= 3.8 and technical_accuracy_avg >= 3.5 and evidence_avg >= 3:
        decision = "Hire"
        confidence_in_decision = 5
        reasoning.append(f"Strong overall performance (avg: {overall_avg:.2f}) with solid technical accuracy ({technical_accuracy_avg:.2f})")
        reasoning.append(f"Excellent evidence and examples provided (avg: {evidence_avg:.2f})")
    
    else:
        decision = "Hold"
        confidence_in_decision = 3
        if overall_avg < 3.0:
            reasoning.append(f"Overall performance average ({overall_avg:.2f}) below expected threshold")
        if technical_accuracy_avg < 3.5:
            reasoning.append(f"Technical accuracy needs improvement ({technical_accuracy_avg:.2f})")
        if evidence_avg < 3:
            reasoning.append(f"Need more concrete evidence and examples ({evidence_avg:.2f})")
    
    # Determine role fit
    role_fit = _determine_role_fit(clarity_avg, technical_accuracy_avg, depth_avg, evidence_avg)
    
    return {
        "decision": decision,
        "confidence_in_decision": confidence_in_decision,
        "role_fit": role_fit,
        "reasoning": reasoning,
        "score_summary": {
            "clarity_avg": round(clarity_avg, 2),
            "technical_accuracy_avg": round(technical_accuracy_avg, 2),
            "completeness_avg": round(completeness_avg, 2),
            "depth_avg": round(depth_avg, 2),
            "evidence_avg": round(evidence_avg, 2),
            "confidence_avg": round(confidence_avg, 2),
            "overall_avg": round(overall_avg, 2),
            "resume_match_score": resume_match_score,
            "weakness_count": weakness_count,
            "unique_weakness_types": unique_weakness_types
        }
    }


def _determine_role_fit(clarity_avg: float, technical_accuracy_avg: float, 
                        depth_avg: float, evidence_avg: float) -> str:
    """
    Determine best role fit based on scoring profile.
    
    Args:
        clarity_avg: Average clarity score
        technical_accuracy_avg: Average technical accuracy
        depth_avg: Average depth score
        evidence_avg: Average evidence score
        
    Returns:
        Role fit: Backend|Frontend|Fullstack|Data
    """
    
    # Backend: high technical accuracy and depth
    if technical_accuracy_avg >= 4.0 and depth_avg >= 4.0:
        return "Backend"
    
    # Frontend: high clarity and evidence but lower depth
    if clarity_avg >= 4.0 and evidence_avg >= 3.5 and depth_avg < 3.5:
        return "Frontend"
    
    # Data: high evidence and technical accuracy (metrics-heavy)
    if evidence_avg >= 4.0 and technical_accuracy_avg >= 4.0:
        return "Data"
    
    # Fullstack: balanced scores
    return "Fullstack"


def get_recommendation_message(decision: Dict) -> str:
    """
    Generate human-readable recommendation message.
    
    Args:
        decision: Decision dictionary from compute_final_decision()
        
    Returns:
        Formatted recommendation message
    """
    decision_text = decision["decision"]
    role_fit = decision["role_fit"]
    confidence = decision["confidence_in_decision"]
    
    if decision_text == "Hire":
        msg = f"✓ HIRE - Strong candidate for {role_fit} role (confidence: {confidence}/5)"
    elif decision_text == "Hold":
        msg = f"◐ HOLD - Further evaluation needed for {role_fit} role (confidence: {confidence}/5)"
    else:  # Reject
        msg = f"✗ REJECT - Does not meet requirements for {role_fit} role (confidence: {confidence}/5)"
    
    return msg
