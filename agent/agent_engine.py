"""
Main Interview Agent Engine
Orchestrates question generation, answer evaluation, and state tracking
"""

from typing import Dict, Optional, List
from .agent_state import InterviewState
from .confidence import compute_confidence
from .star_detector import detect_star, get_star_completeness_score
from .rubric_engine import (
    load_topics,
    load_dependency_map,
    detect_topic_from_answer,
    check_missing_dependencies,
    detect_weaknesses,
    get_topic_by_name,
    get_good_signals
)
from .scoring import score_answer, calculate_aggregate_score
from .anti_cheat import detect_ai_generated
from .decision import compute_final_decision
from .report import generate_final_report


class InterviewAgentEngine:
    """
    Main interview agent orchestrator.
    
    Manages:
    - Question generation
    - Answer evaluation
    - State tracking
    - Adaptive questioning based on weaknesses
    """
    
    def __init__(self, topics_path: str = "rubrics/topics.json", 
                 dependency_path: str = "rubrics/dependency_map.json"):
        """
        Initialize interview agent engine.
        
        Args:
            topics_path: Path to topics.json
            dependency_path: Path to dependency_map.json
        """
        self.topics = load_topics(topics_path)
        self.dependency_map = load_dependency_map(dependency_path)
        self.anti_cheat_history: List[Dict] = []
        
        if not self.topics:
            raise RuntimeError(f"Could not load topics from {topics_path}")
        if not self.dependency_map:
            raise RuntimeError(f"Could not load dependency map from {dependency_path}")
    
    def get_next_question(self, state: InterviewState) -> Dict:
        """
        Generate next interview question based on state.
        
        Logic:
        1. If no previous answers => ask broad resume-based question
        2. Else detect last topic and consider weaknesses
        3. If weakness "too_short" => ask for more details
        4. If missing STAR parts => ask for measurable result
        5. If dependency_gap => ask about missing concept
        
        Args:
            state: Current interview state
            
        Returns:
            Dictionary with question, topic, difficulty, reason
        """
        if not state.questions_asked:
            # First question - broad, resume-based
            return self._generate_first_question(state)
        
        # Subsequent questions - targeted based on last answer
        last_topic = state.topic_history[-1] if state.topic_history else None
        last_weakness = state.weakness_history[-1] if state.weakness_history else []
        missing_deps = state.missing_dependency_history[-1] if state.missing_dependency_history else []
        
        # Check if we should probe for more details
        if "too_short" in last_weakness or "incomplete_answer" in last_weakness:
            return self._generate_probing_question(state, last_topic, last_weakness)
        
        # Check if we should ask for measurable results
        if "missing_metrics" in last_weakness or "no_concrete_examples" in last_weakness:
            return self._generate_evidence_question(state, last_topic)
        
        # Check if we should cover missing dependencies
        if missing_deps:
            return self._generate_dependency_question(state, last_topic, missing_deps)
        
        # Default: move to next topic or dependency
        return self._generate_next_topic_question(state, last_topic)
    
    def evaluate_and_update(self, state: InterviewState, question: str, answer: str) -> Dict:
        """
        Evaluate answer and update state.
        
        Args:
            state: Current interview state
            question: The question that was asked
            answer: The candidate's answer
            
        Returns:
            Evaluation result dictionary
        """
        # Detect topic
        topic = detect_topic_from_answer(answer, self.topics)
        if not topic:
            topic = state.topic_history[-1] if state.topic_history else "General"
        
        # Load topic rubric
        topic_rubric = get_topic_by_name(self.topics, topic)
        if not topic_rubric:
            topic_rubric = {"scoring_rules": {}, "topic": topic}
        
        # Compute confidence
        confidence_result = compute_confidence(answer)
        confidence_score = confidence_result["confidence_score"]
        
        # Detect STAR
        star_result = detect_star(answer)
        
        # Score answer
        scores = score_answer(answer, topic_rubric)
        scores["confidence"] = confidence_score
        
        # Detect weaknesses
        weaknesses = detect_weaknesses(answer, topic_rubric)
        
        # Check missing dependencies
        missing_dependencies = check_missing_dependencies(answer, topic, self.dependency_map)
        
        # Detect AI-generated content
        anti_cheat_result = detect_ai_generated(answer)
        self.anti_cheat_history.append(anti_cheat_result)
        
        # Build evaluation result
        evaluation = {
            "scores": scores,
            "confidence": confidence_result,
            "star": star_result,
            "weaknesses": weaknesses,
            "missing_dependencies": missing_dependencies,
            "topic": topic,
            "aggregate_score": calculate_aggregate_score(scores),
            "good_signals": get_good_signals(answer, topic_rubric),
            "anti_cheat": anti_cheat_result
        }
        
        # Update state
        state.add_turn(
            question=question,
            answer=answer,
            topic=topic,
            scores=scores,
            weaknesses=weaknesses,
            missing_dependencies=missing_dependencies
        )
        
        return evaluation
    
    def _generate_first_question(self, state: InterviewState) -> Dict:
        """
        Generate broad first question.
        
        Args:
            state: Interview state
            
        Returns:
            Question dictionary
        """
        skills = state.extracted_skills if state.extracted_skills else ["backend", "system design"]
        primary_skill = skills[0] if skills else "backend"
        
        topic = "System Design" if "system" in primary_skill.lower() else "DSA"
        topic_obj = get_topic_by_name(self.topics, topic)
        
        if topic_obj:
            difficulty = topic_obj.get("difficulty", "medium")
        else:
            difficulty = "medium"
        
        return {
            "question": f"Tell me about a {primary_skill} project you've built. What was the architecture and what problems did you solve?",
            "topic": topic,
            "difficulty": difficulty,
            "reason": "Opening question to understand candidate's background and experience"
        }
    
    def _generate_probing_question(self, state: InterviewState, topic: Optional[str], 
                                   weaknesses: List[str]) -> Dict:
        """
        Generate probing question to get more details.
        
        Args:
            state: Interview state
            topic: Last topic covered
            weaknesses: Detected weaknesses
            
        Returns:
            Question dictionary
        """
        last_answer = state.get_last_answer()
        
        return {
            "question": f"Can you elaborate on that? What were the specific technical steps you took?",
            "topic": topic or "General",
            "difficulty": "medium",
            "reason": "Answer was too short or incomplete - requesting elaboration"
        }
    
    def _generate_evidence_question(self, state: InterviewState, topic: Optional[str]) -> Dict:
        """
        Generate question asking for metrics/evidence.
        
        Args:
            state: Interview state
            topic: Last topic covered
            
        Returns:
            Question dictionary
        """
        return {
            "question": "What was the measurable impact or outcome? Include specific metrics if possible.",
            "topic": topic or "General",
            "difficulty": "medium",
            "reason": "Answer lacks concrete metrics - requesting evidence of impact"
        }
    
    def _generate_dependency_question(self, state: InterviewState, topic: Optional[str],
                                     missing_deps: List[str]) -> Dict:
        """
        Generate question about missing dependencies.
        
        Args:
            state: Interview state
            topic: Last topic covered
            missing_deps: Missing dependency concepts
            
        Returns:
            Question dictionary
        """
        if missing_deps:
            concept = missing_deps[0]
        else:
            concept = "related concepts"
        
        return {
            "question": f"How does {concept} relate to what you just described?",
            "topic": topic or "General",
            "difficulty": "hard",
            "reason": f"Answer missing important dependency concept: {concept}"
        }
    
    def _generate_next_topic_question(self, state: InterviewState, last_topic: Optional[str]) -> Dict:
        """
        Generate question about next topic.
        
        Args:
            state: Interview state
            last_topic: Previously covered topic
            
        Returns:
            Question dictionary
        """
        # Find next topic that hasn't been covered
        covered_topics = set(state.topic_history)
        available_topics = [t for t in self.topics if t.get("topic") not in covered_topics]
        
        if available_topics:
            next_topic = available_topics[0]
            topic_name = next_topic.get("topic", "General")
            difficulty = next_topic.get("difficulty", "medium")
            
            question = f"Let's dive into {topic_name}. Can you explain the key concepts?"
        else:
            # All topics covered, pick a hard one for depth
            hard_topics = [t for t in self.topics if t.get("difficulty") == "hard"]
            if hard_topics:
                next_topic = hard_topics[0]
                topic_name = next_topic.get("topic", "General")
                difficulty = "hard"
                question = f"Let's discuss some advanced concepts in {topic_name}."
            else:
                topic_name = "System Design"
                difficulty = "medium"
                question = "Let's explore system design principles."
        
        return {
            "question": question,
            "topic": topic_name,
            "difficulty": difficulty,
            "reason": "Progressing to next topic area"
        }
    
    def get_final_decision(self, state: InterviewState) -> Dict:
        """
        Compute final hiring decision.
        
        Args:
            state: Final interview state
            
        Returns:
            Decision dictionary from compute_final_decision()
        """
        return compute_final_decision(
            score_history=state.score_history,
            weakness_history=state.weakness_history,
            confidence_history=state.confidence_history
        )
    
    def get_final_report(self, state: InterviewState) -> Dict:
        """
        Generate comprehensive final interview report.
        
        Args:
            state: Final interview state
            
        Returns:
            Complete report dictionary
        """
        decision = self.get_final_decision(state)
        
        return generate_final_report(
            state=state,
            decision_result=decision,
            anti_cheat_history=self.anti_cheat_history
        )
    
    def get_interview_summary(self, state: InterviewState) -> Dict:
        """
        Generate summary of interview performance.
        
        Args:
            state: Final interview state
            
        Returns:
            Summary dictionary with statistics
        """
        avg_scores = state.get_average_scores()
        all_weaknesses = state.get_all_weaknesses()
        
        # Calculate recommendation
        if not avg_scores:
            recommendation = "Insufficient data"
        elif avg_scores.get("technical_accuracy", 0) < 3:
            recommendation = "Reject"
        elif state.get_average_confidence() < 2 and avg_scores.get("evidence", 0) < 2:
            recommendation = "Hold"
        elif avg_scores.get("technical_accuracy", 0) >= 4.0 and state.get_average_confidence() >= 4:
            recommendation = "Hire"
        else:
            recommendation = "Hold"
        
        return {
            "total_turns": len(state.questions_asked),
            "average_scores": avg_scores,
            "average_confidence": state.get_average_confidence(),
            "topics_covered": list(set(state.topic_history)),
            "common_weaknesses": sorted(set(all_weaknesses)),
            "recommendation": recommendation,
            "interview_state": state.to_json()
        }
