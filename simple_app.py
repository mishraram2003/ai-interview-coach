#!/usr/bin/env python3
"""
Simple AI Interview Coach - Streamlit App
A simplified version that works without complex dependencies.
"""

import streamlit as st
import os
import json
import random
from typing import List, Dict, Any
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure Streamlit page
st.set_page_config(
    page_title="AI Interview Coach",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

class SimpleInterviewCoach:
    """Simple interview coach without complex dependencies."""
    
    def __init__(self, api_key: str):
        self.client = OpenAI(api_key=api_key)
        self.questions = []
        self.current_question = 0
        self.answers = []
        self.scores = []
    
    def generate_questions(self, job_role: str, experience_level: str, num_questions: int, 
                          question_types: List[str], difficulty_distribution: Dict[str, int]) -> List[Dict]:
        """Generate interview questions based on parameters."""
        
        # Create difficulty distribution
        difficulties = []
        for difficulty, count in difficulty_distribution.items():
            difficulties.extend([difficulty] * count)
        
        # Ensure we have enough difficulties
        while len(difficulties) < num_questions:
            difficulties.append("Medium")
        
        # Shuffle and take the required number
        difficulties = difficulties[:num_questions]
        random.shuffle(difficulties)
        
        # Generate questions
        questions = []
        for i in range(num_questions):
            difficulty = difficulties[i]
            question_type = random.choice(question_types)
            
            prompt = f"""
            Generate a {difficulty.lower()} difficulty {question_type.lower()} interview question for a {experience_level.lower()} {job_role}.
            
            The question should be:
            - Specific to the role and experience level
            - Appropriate difficulty level
            - Clear and actionable
            - Professional and realistic
            
            Return only the question text, no additional formatting.
            """
            
            try:
                response = self.client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=200,
                    temperature=0.7
                )
                
                question_text = response.choices[0].message.content.strip()
                
                questions.append({
                    "id": i + 1,
                    "text": question_text,
                    "type": question_type,
                    "difficulty": difficulty,
                    "answer": ""
                })
                
            except Exception as e:
                st.error(f"Error generating question {i+1}: {str(e)}")
                questions.append({
                    "id": i + 1,
                    "text": f"Sample {question_type} question for {job_role}",
                    "type": question_type,
                    "difficulty": difficulty,
                    "answer": ""
                })
        
        return questions
    
    def evaluate_answer(self, question: Dict, answer: str) -> Dict[str, Any]:
        """Evaluate a single answer."""
        
        prompt = f"""
        You are an expert interview coach. Evaluate this interview answer:
        
        Question: {question['text']}
        Question Type: {question['type']}
        Difficulty: {question['difficulty']}
        
        Answer: {answer}
        
        Provide evaluation in this JSON format:
        {{
            "score": 85,
            "feedback": "Your answer shows good understanding but could be more specific...",
            "strengths": ["Clear communication", "Relevant experience"],
            "improvements": ["Add more specific examples", "Quantify your achievements"],
            "suggestions": "Consider using the STAR method for behavioral questions"
        }}
        
        Score should be 0-100. Be constructive and helpful.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500,
                temperature=0.3
            )
            
            evaluation_text = response.choices[0].message.content.strip()
            
            # Try to parse JSON, fallback to simple format if it fails
            try:
                evaluation = json.loads(evaluation_text)
            except:
                evaluation = {
                    "score": 75,
                    "feedback": evaluation_text,
                    "strengths": ["Good attempt"],
                    "improvements": ["Could be more detailed"],
                    "suggestions": "Keep practicing!"
                }
            
            return evaluation
            
        except Exception as e:
            return {
                "score": 50,
                "feedback": f"Error evaluating answer: {str(e)}",
                "strengths": [],
                "improvements": ["Try again"],
                "suggestions": "Make sure your answer is clear and relevant"
            }

def main():
    """Main Streamlit app."""
    
    # Header
    st.title("🎯 AI Interview Coach")
    st.markdown("Practice for your next interview with AI-powered questions and feedback!")
    
    # Sidebar configuration
    with st.sidebar:
        st.header("⚙️ Interview Configuration")
        
        # API Key input
        api_key = st.text_input(
            "OpenAI API Key",
            type="password",
            value=os.getenv("OPENAI_API_KEY", ""),
            help="Enter your OpenAI API key"
        )
        
        if not api_key:
            st.warning("Please enter your OpenAI API key to start!")
            st.stop()
        
        # Job role selection
        job_roles = [
            "Software Engineer", "Data Scientist", "Product Manager",
            "DevOps Engineer", "Frontend Developer", "Backend Developer",
            "Full Stack Developer", "Machine Learning Engineer",
            "Data Analyst", "UX Designer", "UI Designer", "QA Engineer"
        ]
        job_role = st.selectbox("Job Role", job_roles)
        
        # Experience level
        experience_levels = ["Entry Level", "Mid Level", "Senior Level", "Lead/Principal"]
        experience_level = st.selectbox("Experience Level", experience_levels)
        
        # Number of questions
        num_questions = st.slider("Number of Questions", 3, 15, 5)
        
        # Question types
        question_types = st.multiselect(
            "Question Types",
            ["Technical", "Behavioral", "System Design", "Coding", "Problem Solving"],
            default=["Technical", "Behavioral"]
        )
        
        # Difficulty distribution
        st.subheader("Difficulty Distribution")
        easy_pct = st.slider("Easy (%)", 0, 100, 20)
        medium_pct = st.slider("Medium (%)", 0, 100, 60)
        hard_pct = 100 - easy_pct - medium_pct
        
        if hard_pct < 0:
            st.error("Total percentage cannot exceed 100%")
            st.stop()
        
        st.write(f"Hard: {hard_pct}%")
        
        # Calculate actual counts
        easy_count = max(1, int(num_questions * easy_pct / 100))
        medium_count = max(1, int(num_questions * medium_pct / 100))
        hard_count = num_questions - easy_count - medium_count
        
        difficulty_distribution = {
            "Easy": easy_count,
            "Medium": medium_count,
            "Hard": hard_count
        }
    
    # Initialize session state
    if 'coach' not in st.session_state:
        st.session_state.coach = None
    if 'questions' not in st.session_state:
        st.session_state.questions = []
    if 'current_question' not in st.session_state:
        st.session_state.current_question = 0
    if 'answers' not in st.session_state:
        st.session_state.answers = []
    if 'evaluations' not in st.session_state:
        st.session_state.evaluations = []
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if st.button("🚀 Start New Interview", type="primary"):
            # Initialize coach
            st.session_state.coach = SimpleInterviewCoach(api_key)
            
            # Generate questions
            with st.spinner("Generating interview questions..."):
                st.session_state.questions = st.session_state.coach.generate_questions(
                    job_role, experience_level, num_questions, 
                    question_types, difficulty_distribution
                )
            
            st.session_state.current_question = 0
            st.session_state.answers = [""] * num_questions
            st.session_state.evaluations = []
            
            st.success(f"Generated {len(st.session_state.questions)} questions!")
            st.rerun()
        
        # Display current question
        if st.session_state.questions:
            current_q = st.session_state.current_question
            question = st.session_state.questions[current_q]
            
            st.subheader(f"Question {current_q + 1} of {len(st.session_state.questions)}")
            
            # Question info
            col_type, col_diff = st.columns(2)
            with col_type:
                st.info(f"**Type:** {question['type']}")
            with col_diff:
                st.info(f"**Difficulty:** {question['difficulty']}")
            
            # Question text
            st.markdown(f"### {question['text']}")
            
            # Answer input
            answer = st.text_area(
                "Your Answer:",
                value=st.session_state.answers[current_q],
                height=200,
                placeholder="Type your answer here..."
            )
            
            # Update answer in session state
            st.session_state.answers[current_q] = answer
            
            # Navigation buttons
            col_prev, col_next, col_eval = st.columns(3)
            
            with col_prev:
                if st.button("⬅️ Previous", disabled=current_q == 0):
                    st.session_state.current_question = current_q - 1
                    st.rerun()
            
            with col_next:
                if st.button("Next ➡️", disabled=current_q == len(st.session_state.questions) - 1):
                    st.session_state.current_question = current_q + 1
                    st.rerun()
            
            with col_eval:
                if st.button("📊 Evaluate Answer", type="secondary"):
                    if answer.strip():
                        with st.spinner("Evaluating your answer..."):
                            evaluation = st.session_state.coach.evaluate_answer(question, answer)
                            st.session_state.evaluations.append({
                                "question_id": current_q,
                                "evaluation": evaluation
                            })
                        
                        st.success("Answer evaluated!")
                        st.rerun()
                    else:
                        st.warning("Please provide an answer before evaluating.")
    
    with col2:
        # Progress and results
        if st.session_state.questions:
            st.subheader("📊 Progress")
            
            total_questions = len(st.session_state.questions)
            answered_questions = sum(1 for ans in st.session_state.answers if ans.strip())
            
            st.progress(answered_questions / total_questions)
            st.write(f"Answered: {answered_questions}/{total_questions}")
            
            # Show evaluations
            if st.session_state.evaluations:
                st.subheader("📈 Recent Evaluations")
                
                for eval_data in st.session_state.evaluations[-3:]:  # Show last 3
                    q_id = eval_data["question_id"]
                    eval_result = eval_data["evaluation"]
                    
                    with st.expander(f"Question {q_id + 1} - Score: {eval_result['score']}/100"):
                        st.write(f"**Feedback:** {eval_result['feedback']}")
                        
                        if eval_result.get('strengths'):
                            st.write("**Strengths:**")
                            for strength in eval_result['strengths']:
                                st.write(f"✅ {strength}")
                        
                        if eval_result.get('improvements'):
                            st.write("**Areas for Improvement:**")
                            for improvement in eval_result['improvements']:
                                st.write(f"🔧 {improvement}")
                        
                        if eval_result.get('suggestions'):
                            st.write(f"**💡 Suggestion:** {eval_result['suggestions']}")
            
            # Final results button
            if answered_questions == total_questions:
                if st.button("🏆 View Final Results", type="primary"):
                    st.balloons()
                    st.success("Congratulations! You've completed the interview!")

if __name__ == "__main__":
    main()
