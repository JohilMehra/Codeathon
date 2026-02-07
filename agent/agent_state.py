"""
Interview State Management Module
Tracks conversation memory, scores, and interview progress
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional


@dataclass
class InterviewState:
    """
    Stores complete interview state tracking for a candidate.
    
    Attributes:
        candidate_name: Name of the candidate
        role: Target role being interviewed for
        resume_summary: Extracted summary from candidate's resume
        extracted_skills: List of skills identified from resume
        questions_asked: List of questions asked in interview
        answers: Corresponding answers to questions
        topic_history: History of topics covered
        weakness_history: History of detected weaknesses per answer
        missing_dependency_history: History of missing dependencies per answer
        score_history: Historical scores for each answer
        confidence_history: Historical confidence scores
        created_at: Timestamp of interview start
    """
    
    candidate_name: str
    role: str
    resume_summary: str = ""
    extracted_skills: list[str] = field(default_factory=list)
    questions_asked: list[str] = field(default_factory=list)
    answers: list[str] = field(default_factory=list)
    topic_history: list[str] = field(default_factory=list)
    weakness_history: list[list[str]] = field(default_factory=list)
    missing_dependency_history: list[list[str]] = field(default_factory=list)
    score_history: list[dict] = field(default_factory=list)
    confidence_history: list[int] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    
    def add_turn(
        self,
        question: str,
        answer: str,
        topic: str,
        scores: dict,
        weaknesses: list[str],
        missing_dependencies: list[str]
    ) -> None:
        """
        Add a question-answer turn to interview history.
        
        Args:
            question: The question asked
            answer: The candidate's answer
            topic: Interview topic covered
            scores: Score dict with clarity, accuracy, etc.
            weaknesses: Detected weaknesses
            missing_dependencies: Missing dependency concepts
        """
        self.questions_asked.append(question)
        self.answers.append(answer)
        self.topic_history.append(topic)
        self.weakness_history.append(weaknesses)
        self.missing_dependency_history.append(missing_dependencies)
        self.score_history.append(scores)
        
        # Extract confidence from scores if present
        if isinstance(scores, dict) and "confidence" in scores:
            self.confidence_history.append(scores.get("confidence", 0))
    
    def get_last_answer(self) -> str:
        """
        Get the most recent answer provided.
        
        Returns:
            Latest answer or empty string if none exist
        """
        return self.answers[-1] if self.answers else ""
    
    def get_previous_answers_summary(self, max_chars: int = 600) -> str:
        """
        Get concatenated summary of previous answers.
        
        Args:
            max_chars: Maximum characters to include
            
        Returns:
            Truncated summary of previous answers
        """
        if not self.answers:
            return ""
        
        # Join all but the last answer
        summary = " ".join(self.answers[:-1]) if len(self.answers) > 1 else ""
        
        # Truncate if necessary
        if len(summary) > max_chars:
            summary = summary[:max_chars] + "..."
        
        return summary
    
    def get_all_weaknesses(self) -> list[str]:
        """
        Get flattened list of all weaknesses across turns.
        
        Returns:
            List of unique weakness types
        """
        all_weaknesses = []
        for weakness_list in self.weakness_history:
            all_weaknesses.extend(weakness_list)
        return list(set(all_weaknesses))
    
    def get_average_confidence(self) -> float:
        """
        Calculate average confidence score.
        
        Returns:
            Average confidence or 0 if no scores
        """
        if not self.confidence_history:
            return 0.0
        return sum(self.confidence_history) / len(self.confidence_history)
    
    def get_average_scores(self) -> dict:
        """
        Calculate average score across all turns.
        
        Returns:
            Dict with average scores for each metric
        """
        if not self.score_history:
            return {}
        
        metrics = ["clarity", "technical_accuracy", "completeness", "depth", "evidence"]
        averages = {}
        
        for metric in metrics:
            values = []
            for score_dict in self.score_history:
                if metric in score_dict:
                    values.append(score_dict[metric])
            
            if values:
                averages[metric] = sum(values) / len(values)
        
        return averages
    
    def to_json(self) -> dict:
        """
        Convert entire state to JSON-serializable dict.
        
        Returns:
            Dictionary representation of all state
        """
        state_dict = asdict(self)
        state_dict["created_at"] = self.created_at.isoformat()
        state_dict["average_confidence"] = self.get_average_confidence()
        state_dict["average_scores"] = self.get_average_scores()
        state_dict["total_turns"] = len(self.questions_asked)
        return state_dict
