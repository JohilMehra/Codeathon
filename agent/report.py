"""
Final Report Generator
Generates comprehensive PDF-ready interview report
"""

from typing import List, Dict, Optional
from collections import Counter
from datetime import datetime


def generate_final_report(
    state,
    decision_result: Dict,
    anti_cheat_history: Optional[List[Dict]] = None
) -> Dict:
    """
    Generate comprehensive final interview report.
    
    Includes candidate info, Q&A turns, scores, weaknesses, decision, improvement plan.
    
    Args:
        state: InterviewState object
        decision_result: Result from compute_final_decision()
        anti_cheat_history: Optional list of anti-cheat results for each turn
        
    Returns:
        Comprehensive report dictionary
    """
    if not anti_cheat_history:
        anti_cheat_history = []
    
    # Build interview turns with full details
    interview_turns = []
    for i in range(len(state.questions_asked)):
        turn = {
            "turn_number": i + 1,
            "question": state.questions_asked[i],
            "answer": state.answers[i],
            "topic": state.topic_history[i] if i < len(state.topic_history) else "Unknown",
            "scores": state.score_history[i] if i < len(state.score_history) else {},
            "weaknesses": state.weakness_history[i] if i < len(state.weakness_history) else [],
            "missing_dependencies": state.missing_dependency_history[i] if i < len(state.missing_dependency_history) else [],
            "confidence": state.confidence_history[i] if i < len(state.confidence_history) else 0,
            "anti_cheat": anti_cheat_history[i] if i < len(anti_cheat_history) else {}
        }
        interview_turns.append(turn)
    
    # Calculate aggregates
    aggregates = _calculate_aggregates(state)
    
    # Generate improvement plan
    improvement_plan = _generate_improvement_plan(state, decision_result)
    
    return {
        "metadata": {
            "report_generated_at": datetime.now().isoformat(),
            "total_turns": len(state.questions_asked),
            "interview_duration_minutes": None  # Would need start/end timestamps
        },
        "candidate": {
            "name": state.candidate_name,
            "role": state.role,
            "extracted_skills": state.extracted_skills
        },
        "resume_summary": state.resume_summary,
        "interview_turns": interview_turns,
        "aggregates": aggregates,
        "decision": decision_result,
        "improvement_plan": improvement_plan,
        "summary_metrics": {
            "total_weaknesses_detected": sum(len(w) for w in state.weakness_history),
            "average_answer_length": _calculate_average_answer_length(state),
            "star_completion_rate": _calculate_star_completion_rate(interview_turns),
            "ai_risk_assessment": _calculate_ai_risk(anti_cheat_history)
        }
    }


def _calculate_aggregates(state) -> Dict:
    """
    Calculate aggregate statistics across interview.
    
    Args:
        state: InterviewState object
        
    Returns:
        Dictionary with aggregate metrics
    """
    # Score aggregates
    all_clarity = []
    all_accuracy = []
    all_completeness = []
    all_depth = []
    all_evidence = []
    
    for score_dict in state.score_history:
        if "clarity" in score_dict:
            all_clarity.append(score_dict["clarity"])
        if "technical_accuracy" in score_dict:
            all_accuracy.append(score_dict["technical_accuracy"])
        if "completeness" in score_dict:
            all_completeness.append(score_dict["completeness"])
        if "depth" in score_dict:
            all_depth.append(score_dict["depth"])
        if "evidence" in score_dict:
            all_evidence.append(score_dict["evidence"])
    
    def safe_avg(lst):
        return sum(lst) / len(lst) if lst else 0
    
    # Weakness aggregates
    all_weaknesses = []
    for weakness_list in state.weakness_history:
        all_weaknesses.extend(weakness_list)
    
    weakness_counts = Counter(all_weaknesses)
    top_weaknesses = weakness_counts.most_common(5)
    
    # Dependency aggregates
    all_deps = []
    for dep_list in state.missing_dependency_history:
        all_deps.extend(dep_list)
    
    dep_counts = Counter(all_deps)
    top_missing_deps = dep_counts.most_common(5)
    
    return {
        "score_averages": {
            "clarity": round(safe_avg(all_clarity), 2),
            "technical_accuracy": round(safe_avg(all_accuracy), 2),
            "completeness": round(safe_avg(all_completeness), 2),
            "depth": round(safe_avg(all_depth), 2),
            "evidence": round(safe_avg(all_evidence), 2),
            "overall": round(safe_avg(all_clarity + all_accuracy + all_completeness + all_depth + all_evidence), 2)
        },
        "weakness_analysis": {
            "total_weaknesses_identified": len(all_weaknesses),
            "unique_weakness_types": len(weakness_counts),
            "top_weaknesses": [{"weakness": w, "count": c} for w, c in top_weaknesses]
        },
        "dependency_analysis": {
            "total_gaps": len(all_deps),
            "unique_gap_types": len(dep_counts),
            "top_missing_dependencies": [{"dependency": d, "count": c} for d, c in top_missing_deps]
        },
        "confidence_analysis": {
            "average_confidence": round(state.get_average_confidence(), 2),
            "min_confidence": min(state.confidence_history) if state.confidence_history else 0,
            "max_confidence": max(state.confidence_history) if state.confidence_history else 0
        },
        "topics_covered": list(set(state.topic_history))
    }


def _calculate_average_answer_length(state) -> int:
    """Calculate average answer length in characters."""
    if not state.answers:
        return 0
    return sum(len(a) for a in state.answers) // len(state.answers)


def _calculate_star_completion_rate(interview_turns: List[Dict]) -> Dict:
    """
    Calculate STAR framework completion metrics.
    
    Args:
        interview_turns: List of interview turn dictionaries
        
    Returns:
        STAR completion metrics
    """
    situation_count = 0
    task_count = 0
    action_count = 0
    result_count = 0
    total_turns = len(interview_turns)
    
    for turn in interview_turns:
        star = turn.get("star", {})
        if star.get("situation"):
            situation_count += 1
        if star.get("task"):
            task_count += 1
        if star.get("action"):
            action_count += 1
        if star.get("result"):
            result_count += 1
    
    safe_div = lambda n: (n / total_turns * 100) if total_turns > 0 else 0
    
    return {
        "situation_presence": round(safe_div(situation_count), 1),
        "task_presence": round(safe_div(task_count), 1),
        "action_presence": round(safe_div(action_count), 1),
        "result_presence": round(safe_div(result_count), 1),
        "overall_completion": round((situation_count + task_count + action_count + result_count) / (total_turns * 4) * 100, 1)
    }


def _calculate_ai_risk(anti_cheat_history: List[Dict]) -> Dict:
    """
    Calculate overall AI generation risk.
    
    Args:
        anti_cheat_history: List of anti-cheat results
        
    Returns:
        AI risk summary
    """
    if not anti_cheat_history:
        return {
            "overall_risk_score": 0,
            "suspected_ai_generated": False,
            "flagged_turns": 0,
            "total_turns": 0
        }
    
    risk_scores = []
    flagged_count = 0
    
    for result in anti_cheat_history:
        if isinstance(result, dict) and "risk_score" in result:
            risk_scores.append(result["risk_score"])
            if result.get("ai_generated_suspected"):
                flagged_count += 1
    
    avg_risk = sum(risk_scores) / len(risk_scores) if risk_scores else 0
    
    return {
        "overall_risk_score": round(avg_risk, 1),
        "suspected_ai_generated": avg_risk >= 40,
        "flagged_turns": flagged_count,
        "total_turns": len(anti_cheat_history)
    }


def _generate_improvement_plan(state, decision_result: Dict) -> List[str]:
    """
    Generate actionable improvement plan.
    
    Args:
        state: InterviewState object
        decision_result: Decision result dictionary
        
    Returns:
        List of improvement recommendations
    """
    plan = []
    
    # Analyze scores
    avg_scores = state.get_average_scores()
    
    # Weakness-based improvements
    all_weaknesses = state.get_all_weaknesses()
    
    if "shallow_technical_depth" in all_weaknesses:
        plan.append("Deepen technical knowledge: Study fundamental concepts (algorithms, data structures, system design patterns)")
    
    if "no_tradeoffs" in all_weaknesses:
        plan.append("Practice discussing trade-offs: For each solution, prepare analysis of pros/cons and when to use alternative approaches")
    
    if "missing_metrics" in all_weaknesses or "no_concrete_examples" in all_weaknesses:
        plan.append("Prepare specific evidence: Document metrics, latency improvements, scalability gains from past projects")
    
    if "missing_methodology" in all_weaknesses:
        plan.append("Structure answers using frameworks: Use clear step-by-step approach (define problem, design solution, analyze trade-offs)")
    
    if avg_scores.get("clarity", 0) < 3:
        plan.append("Improve communication clarity: Practice explaining complex concepts in simple terms, avoid jargon, structure thoughts logically")
    
    if avg_scores.get("depth", 0) < 3:
        plan.append("Expand technical depth: Review related concepts and dependencies, prepare to discuss constraints and edge cases")
    
    if avg_scores.get("evidence", 0) < 3:
        plan.append("Gather strong evidence: Prepare concrete examples with quantified results (performance improvement %, scale handled, etc.)")
    
    # Decision-based improvements
    score_summary = decision_result.get("score_summary", {})
    
    if score_summary.get("technical_accuracy_avg", 0) < 3:
        plan.append("Review technical accuracy: Study core concepts in your target domain, ensure understanding is correct before interviews")
    
    if decision_result.get("decision") == "Reject":
        plan.append("Schedule skills assessment session: Work with mentor to identify knowledge gaps and create learning plan")
    
    # Limit to 5 recommendations
    return plan[:5] if plan else ["Continue practicing behavioral and technical questions in interview format"]
