"""
Session Manager Module
Manages interview sessions with in-memory storage
"""

import uuid
from typing import Dict, Optional
from .agent_state import InterviewState


class SessionManager:
    """
    Manages interview sessions.
    
    Provides methods for creating, retrieving, and updating interview states.
    Uses UUID for session IDs.
    """
    
    def __init__(self):
        """Initialize session manager with empty session store."""
        self._sessions: Dict[str, InterviewState] = {}
        self._metadata: Dict[str, Dict] = {}
    
    def create_session(
        self, 
        name: str, 
        role: str, 
        resume_summary: str = "",
        extracted_skills: list = None,
        max_questions: int = 0
    ) -> str:
        """
        Create new interview session.
        
        Args:
            name: Candidate name
            role: Target role
            resume_summary: Resume summary text
            extracted_skills: List of extracted skills
            
        Returns:
            Session ID (UUID string)
        """
        session_id = str(uuid.uuid4())
        
        state = InterviewState(
            candidate_name=name,
            role=role,
            resume_summary=resume_summary,
            extracted_skills=extracted_skills or []
        )
        
        self._sessions[session_id] = state
        self._metadata[session_id] = {
            "created_at": state.created_at.isoformat(),
            "last_updated": state.created_at.isoformat(),
            "num_turns": 0,
            "max_questions": int(max_questions) if max_questions else 0
        }
        
        return session_id
    
    def get_state(self, session_id: str) -> Optional[InterviewState]:
        """
        Retrieve interview state by session ID.
        
        Args:
            session_id: Session ID to retrieve
            
        Returns:
            InterviewState if found, None otherwise
        """
        return self._sessions.get(session_id)
    
    def update_state(self, session_id: str, state: InterviewState) -> bool:
        """
        Update interview state.
        
        Args:
            session_id: Session ID to update
            state: New InterviewState object
            
        Returns:
            True if successful, False if session not found
        """
        if session_id not in self._sessions:
            return False
        
        self._sessions[session_id] = state
        
        if session_id in self._metadata:
            self._metadata[session_id]["last_updated"] = state.created_at.isoformat()
            self._metadata[session_id]["num_turns"] = len(state.questions_asked)
        
        return True
    
    def delete_session(self, session_id: str) -> bool:
        """
        Delete interview session.
        
        Args:
            session_id: Session ID to delete
            
        Returns:
            True if successful, False if session not found
        """
        if session_id not in self._sessions:
            return False
        
        del self._sessions[session_id]
        if session_id in self._metadata:
            del self._metadata[session_id]
        
        return True
    
    def list_sessions(self) -> Dict[str, Dict]:
        """
        List all active sessions with metadata.
        
        Returns:
            Dictionary mapping session IDs to metadata
        """
        return {
            sid: {
                "candidate": self._sessions[sid].candidate_name,
                "role": self._sessions[sid].role,
                **self._metadata[sid]
            }
            for sid in self._sessions
        }
    
    def get_session_count(self) -> int:
        """
        Get total number of active sessions.
        
        Returns:
            Count of sessions
        """
        return len(self._sessions)
    
    def clear_all_sessions(self) -> int:
        """
        Clear all sessions.
        
        Returns:
            Number of sessions cleared
        """
        count = len(self._sessions)
        self._sessions.clear()
        self._metadata.clear()
        return count
    
    def export_session(self, session_id: str) -> Optional[Dict]:
        """
        Export session as JSON-serializable dictionary.
        
        Args:
            session_id: Session ID to export
            
        Returns:
            State as dict if found, None otherwise
        """
        state = self._sessions.get(session_id)
        if not state:
            return None
        
        return {
            "session_id": session_id,
            "state": state.to_json(),
            "metadata": self._metadata.get(session_id, {})
        }
    
    def import_session(self, session_data: Dict, session_id: str = None) -> str:
        """
        Import session from exported data.
        
        Args:
            session_data: Exported session data
            session_id: Optional session ID (generates new if not provided)
            
        Returns:
            Session ID
        """
        if not session_id:
            session_id = str(uuid.uuid4())
        
        # Create state from data (simplified import)
        state = InterviewState(
            candidate_name=session_data.get("state", {}).get("candidate_name", "Unknown"),
            role=session_data.get("state", {}).get("role", "Unknown"),
            resume_summary=session_data.get("state", {}).get("resume_summary", "")
        )
        
        self._sessions[session_id] = state
        self._metadata[session_id] = session_data.get("metadata", {})
        
        return session_id
