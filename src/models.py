"""Data models for the AI Interview Coach."""

from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field
from enum import Enum


class QuestionType(str, Enum):
    """Types of interview questions."""
    TECHNICAL = "technical"
    BEHAVIORAL = "behavioral"
    SYSTEM_DESIGN = "system_design"
    CODING = "coding"


class DifficultyLevel(str, Enum):
    """Difficulty levels for questions."""
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class InterviewQuestion(BaseModel):
    """Represents an interview question."""
    question: str
    question_type: QuestionType
    difficulty: DifficultyLevel
    expected_keywords: List[str] = Field(default_factory=list)
    follow_up_questions: List[str] = Field(default_factory=list)


class AnswerEvaluation(BaseModel):
    """Evaluation of a candidate's answer."""
    score: float = Field(ge=0, le=10)  # Score from 0-10
    feedback: str
    strengths: List[str] = Field(default_factory=list)
    improvements: List[str] = Field(default_factory=list)
    keywords_covered: List[str] = Field(default_factory=list)
    keywords_missing: List[str] = Field(default_factory=list)


class InterviewSession(BaseModel):
    """Represents an interview session."""
    session_id: str
    job_role: str
    experience_level: str
    questions_asked: List[InterviewQuestion] = Field(default_factory=list)
    answers_given: List[str] = Field(default_factory=list)
    evaluations: List[AnswerEvaluation] = Field(default_factory=list)
    overall_score: Optional[float] = None
    session_notes: str = ""


class InterviewConfig(BaseModel):
    """Configuration for interview sessions."""
    job_role: str
    experience_level: str
    question_count: int = Field(default=5, ge=1, le=15)
    include_technical: bool = True
    include_behavioral: bool = True
    include_system_design: bool = False
    include_coding: bool = False
    difficulty_distribution: Dict[str, float] = Field(
        default_factory=lambda: {"easy": 0.2, "medium": 0.6, "hard": 0.2}
    )
