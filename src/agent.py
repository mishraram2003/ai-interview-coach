"""AI Interview Coach Agent using LangGraph."""

import json
import random
from typing import Dict, Any, List, Optional
from openai import OpenAI

from .models import (
    InterviewSession, InterviewConfig, InterviewQuestion, 
    AnswerEvaluation, QuestionType, DifficultyLevel
)
from .prompts import (
    INTERVIEW_COACH_SYSTEM_PROMPT,
    TECHNICAL_QUESTION_PROMPT,
    BEHAVIORAL_QUESTION_PROMPT,
    TECHNICAL_EVALUATION_PROMPT,
    BEHAVIORAL_EVALUATION_PROMPT,
    TECHNICAL_EVALUATION_FEW_SHOT,
    BEHAVIORAL_EVALUATION_FEW_SHOT
)


# Simple workflow implementation to replace LangGraph
class SimpleWorkflow:
    """Simple workflow implementation to replace LangGraph functionality."""
    
    def __init__(self):
        self.nodes = {}
        self.edges = {}
        self.entry_point = None
    
    def add_node(self, name: str, func):
        """Add a node to the workflow."""
        self.nodes[name] = func
    
    def add_edge(self, from_node: str, to_node: str):
        """Add an edge between nodes."""
        if from_node not in self.edges:
            self.edges[from_node] = []
        self.edges[from_node].append(to_node)
    
    def add_conditional_edges(self, from_node: str, condition_func, mapping: Dict[str, str]):
        """Add conditional edges."""
        if from_node not in self.edges:
            self.edges[from_node] = []
        self.edges[from_node].append((condition_func, mapping))
    
    def set_entry_point(self, node: str):
        """Set the entry point of the workflow."""
        self.entry_point = node
    
    def invoke(self, initial_state: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the workflow."""
        current_node = self.entry_point
        state = initial_state.copy()
        
        while current_node and current_node in self.nodes:
            # Execute current node
            state = self.nodes[current_node](state)
            
            # Determine next node
            if current_node in self.edges:
                edges = self.edges[current_node]
                if edges and len(edges) == 1 and isinstance(edges[0], str):
                    # Simple edge
                    current_node = edges[0]
                elif edges and len(edges) == 1 and isinstance(edges[0], tuple):
                    # Conditional edge
                    condition_func, mapping = edges[0]
                    decision = condition_func(state)
                    current_node = mapping.get(decision, None)
                else:
                    # Multiple edges - take first simple one
                    current_node = next((edge for edge in edges if isinstance(edge, str)), None)
            else:
                current_node = None
        
        return state

# Removed TypedDict to avoid compatibility issues
# Using simple dictionary approach instead


class InterviewCoachAgent:
    """AI Interview Coach Agent using LangGraph."""
    
    def __init__(self, api_key: str, model_name: str = "gpt-3.5-turbo"):
        """Initialize the interview coach agent."""
        self.client = OpenAI(api_key=api_key)
        self.model_name = model_name
        self.temperature = 0.7
        # Memory removed due to compatibility issues
        # self.memory = ConversationBufferWindowMemory(
        #     k=10,  # Keep last 10 exchanges
        #     return_messages=True
        # )
        self.workflow = self._build_graph()
    
    def _build_graph(self) -> SimpleWorkflow:
        """Build the workflow using our simple implementation."""
        workflow = SimpleWorkflow()
        
        # Add nodes
        workflow.add_node("greet", self._greet_candidate)
        workflow.add_node("generate_question", self._generate_question)
        workflow.add_node("ask_question", self._ask_question)
        workflow.add_node("evaluate_answer", self._evaluate_answer)
        workflow.add_node("provide_feedback", self._provide_feedback)
        workflow.add_node("conclude_interview", self._conclude_interview)
        
        # Add edges
        workflow.set_entry_point("greet")
        workflow.add_edge("greet", "generate_question")
        workflow.add_edge("generate_question", "ask_question")
        workflow.add_edge("ask_question", "evaluate_answer")
        workflow.add_edge("evaluate_answer", "provide_feedback")
        workflow.add_conditional_edges(
            "provide_feedback",
            self._should_continue,
            {
                "continue": "generate_question",
                "conclude": "conclude_interview"
            }
        )
        # End the workflow
        workflow.add_edge("conclude_interview", None)
        
        return workflow
    
    def _greet_candidate(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Greet the candidate and set up the interview."""
        greeting = f"""Welcome! I'm your AI Interview Coach. I'll be conducting a mock interview for a {state['config'].job_role} position at {state['config'].experience_level} level.

We'll go through {state['config'].question_count} questions covering both technical and behavioral aspects. Take your time with each answer, and I'll provide detailed feedback to help you improve.

Let's begin!"""
        
        state['messages'].append({
            "role": "assistant",
            "content": greeting
        })
        
        state['current_question_index'] = 0
        state['is_interview_complete'] = False
        
        return state
    
    def _generate_question(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Generate the next interview question."""
        config = state['config']
        question_index = state['current_question_index']
        
        # Determine question type based on configuration
        question_types = []
        if config.include_technical:
            question_types.append(QuestionType.TECHNICAL)
        if config.include_behavioral:
            question_types.append(QuestionType.BEHAVIORAL)
        if config.include_system_design:
            question_types.append(QuestionType.SYSTEM_DESIGN)
        if config.include_coding:
            question_types.append(QuestionType.CODING)
        
        # Select question type (alternate between types)
        question_type = question_types[question_index % len(question_types)]
        
        # Select difficulty based on distribution
        difficulty = self._select_difficulty(config.difficulty_distribution)
        
        # Generate question based on type
        if question_type == QuestionType.TECHNICAL:
            question = self._generate_technical_question(config, difficulty)
        elif question_type == QuestionType.BEHAVIORAL:
            question = self._generate_behavioral_question(config)
        else:
            # For now, treat system design and coding as technical
            question = self._generate_technical_question(config, difficulty)
        
        state['current_question'] = question
        return state
    
    def _generate_technical_question(self, config: InterviewConfig, difficulty: DifficultyLevel) -> InterviewQuestion:
        """Generate a technical question."""
        prompt = TECHNICAL_QUESTION_PROMPT.format(
            job_role=config.job_role,
            experience_level=config.experience_level,
            difficulty=difficulty.value
        )
        
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
            temperature=self.temperature
        )
        question_text = response.choices[0].message.content.strip()
        
        # Extract expected keywords (simplified)
        expected_keywords = self._extract_expected_keywords(question_text, config.job_role)
        
        return InterviewQuestion(
            question=question_text,
            question_type=QuestionType.TECHNICAL,
            difficulty=difficulty,
            expected_keywords=expected_keywords
        )
    
    def _generate_behavioral_question(self, config: InterviewConfig) -> InterviewQuestion:
        """Generate a behavioral question."""
        prompt = BEHAVIORAL_QUESTION_PROMPT.format(
            job_role=config.job_role,
            experience_level=config.experience_level
        )
        
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
            temperature=self.temperature
        )
        question_text = response.choices[0].message.content.strip()
        
        return InterviewQuestion(
            question=question_text,
            question_type=QuestionType.BEHAVIORAL,
            difficulty=DifficultyLevel.MEDIUM,
            expected_keywords=[]
        )
    
    def _extract_expected_keywords(self, question: str, job_role: str) -> List[str]:
        """Extract expected keywords from a question (simplified implementation)."""
        # This is a simplified implementation
        # In a real system, you'd use more sophisticated NLP techniques
        tech_keywords = {
            "software engineer": ["algorithms", "data structures", "OOP", "testing", "debugging"],
            "data scientist": ["machine learning", "statistics", "python", "SQL", "visualization"],
            "devops engineer": ["CI/CD", "containers", "kubernetes", "monitoring", "infrastructure"],
            "product manager": ["strategy", "roadmap", "stakeholders", "metrics", "user research"]
        }
        
        return tech_keywords.get(job_role.lower(), ["problem solving", "technical skills"])
    
    def _select_difficulty(self, distribution: Dict[str, float]) -> DifficultyLevel:
        """Select difficulty level based on distribution."""
        rand = random.random()
        cumulative = 0.0
        
        for difficulty, prob in distribution.items():
            cumulative += prob
            if rand <= cumulative:
                return DifficultyLevel(difficulty)
        
        return DifficultyLevel.MEDIUM
    
    def _ask_question(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Ask the current question to the candidate."""
        question = state['current_question']
        
        message = f"Question {state['current_question_index'] + 1}/{state['config'].question_count}:\n\n{question.question}"
        
        if question.question_type == QuestionType.BEHAVIORAL:
            message += "\n\nPlease use the STAR method (Situation, Task, Action, Result) in your response."
        
        state['messages'].append({
            "role": "assistant",
            "content": message
        })
        
        return state
    
    def _evaluate_answer(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate the candidate's answer."""
        # This would typically wait for user input
        # For now, we'll simulate an answer
        question = state['current_question']
        
        # In a real implementation, this would come from user input
        # For demo purposes, we'll use a placeholder
        answer = "This is a placeholder answer that would come from user input."
        
        if question.question_type == QuestionType.TECHNICAL:
            evaluation = self._evaluate_technical_answer(question, answer)
        else:
            evaluation = self._evaluate_behavioral_answer(question, answer)
        
        # Store the answer and evaluation
        state['session'].answers_given.append(answer)
        state['session'].evaluations.append(evaluation)
        state['session'].questions_asked.append(question)
        
        return state
    
    def _evaluate_technical_answer(self, question: InterviewQuestion, answer: str) -> AnswerEvaluation:
        """Evaluate a technical answer."""
        prompt = TECHNICAL_EVALUATION_PROMPT.format(
            question=question.question,
            answer=answer,
            expected_keywords=", ".join(question.expected_keywords)
        )
        
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500,
            temperature=0.3
        )
        evaluation_text = response.choices[0].message.content.strip()
        
        # Parse the evaluation (simplified)
        return self._parse_evaluation(evaluation_text, question.expected_keywords)
    
    def _evaluate_behavioral_answer(self, question: InterviewQuestion, answer: str) -> AnswerEvaluation:
        """Evaluate a behavioral answer."""
        prompt = BEHAVIORAL_EVALUATION_PROMPT.format(
            question=question.question,
            answer=answer
        )
        
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500,
            temperature=0.3
        )
        evaluation_text = response.choices[0].message.content.strip()
        
        # Parse the evaluation (simplified)
        return self._parse_evaluation(evaluation_text, [])
    
    def _parse_evaluation(self, evaluation_text: str, expected_keywords: List[str]) -> AnswerEvaluation:
        """Parse evaluation text into structured format (simplified)."""
        # This is a simplified parser
        # In a real system, you'd use more sophisticated parsing
        
        # Extract score (look for number between 0-10)
        import re
        score_match = re.search(r'(\d+(?:\.\d+)?)/10', evaluation_text)
        score = float(score_match.group(1)) if score_match else 5.0
        
        # For demo purposes, create a basic evaluation
        return AnswerEvaluation(
            score=score,
            feedback=evaluation_text,
            strengths=["Good structure", "Clear communication"],
            improvements=["Add more specific examples", "Include metrics"],
            keywords_covered=expected_keywords[:2] if expected_keywords else [],
            keywords_missing=expected_keywords[2:] if len(expected_keywords) > 2 else []
        )
    
    def _provide_feedback(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Provide feedback on the candidate's answer."""
        evaluation = state['session'].evaluations[-1]
        
        feedback_message = f"""**Score: {evaluation.score}/10**

**Feedback:**
{evaluation.feedback}

**Strengths:**
{chr(10).join(f"• {strength}" for strength in evaluation.strengths)}

**Areas for Improvement:**
{chr(10).join(f"• {improvement}" for improvement in evaluation.improvements)}"""
        
        if evaluation.keywords_covered:
            feedback_message += f"\n\n**Keywords Covered:** {', '.join(evaluation.keywords_covered)}"
        
        if evaluation.keywords_missing:
            feedback_message += f"\n\n**Keywords to Include:** {', '.join(evaluation.keywords_missing)}"
        
        state['messages'].append({
            "role": "assistant",
            "content": feedback_message
        })
        
        return state
    
    def _should_continue(self, state: Dict[str, Any]) -> str:
        """Determine whether to continue with more questions or conclude."""
        if state['current_question_index'] + 1 >= state['config'].question_count:
            return "conclude"
        else:
            state['current_question_index'] += 1
            return "continue"
    
    def _conclude_interview(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Conclude the interview and provide overall feedback."""
        session = state['session']
        
        # Calculate overall score
        if session.evaluations:
            session.overall_score = sum(eval.score for eval in session.evaluations) / len(session.evaluations)
        
        # Generate overall feedback
        overall_feedback = f"""## Interview Complete! 🎉

**Overall Score: {session.overall_score:.1f}/10**

**Summary:**
You've completed all {len(session.questions_asked)} questions. Here's your performance breakdown:

**Question-by-Question Scores:**
{chr(10).join(f"Q{i+1}: {eval.score}/10" for i, eval in enumerate(session.evaluations))}

**Key Strengths:**
• Consistent communication throughout
• Good problem-solving approach
• Professional demeanor

**Areas for Continued Growth:**
• Practice with more specific examples
• Include quantifiable results where possible
• Deepen technical knowledge in key areas

**Next Steps:**
1. Review the detailed feedback for each question
2. Practice similar questions in your weak areas
3. Consider mock interviews with different question types
4. Focus on the STAR method for behavioral questions

Great job on completing this mock interview! Keep practicing and you'll be ready for the real thing. 💪"""
        
        state['messages'].append({
            "role": "assistant",
            "content": overall_feedback
        })
        
        state['is_interview_complete'] = True
        return state
    
    def start_interview(self, config: InterviewConfig) -> InterviewSession:
        """Start a new interview session."""
        session = InterviewSession(
            session_id=f"session_{random.randint(1000, 9999)}",
            job_role=config.job_role,
            experience_level=config.experience_level
        )
        
        initial_state = {
            "messages": [],
            "session": session,
            "config": config,
            "current_question": None,
            "current_question_index": 0,
            "is_interview_complete": False,
            "llm": self.client
        }
        
        # Run the interview workflow
        result = self.workflow.invoke(initial_state)
        
        return result['session']
    
    def get_messages(self, state: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Get conversation messages."""
        return state['messages']
