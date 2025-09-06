"""Streamlit UI for AI Interview Coach."""

import streamlit as st
import os
from typing import Optional
from dotenv import load_dotenv

from src.agent import InterviewCoachAgent
from src.models import InterviewConfig, InterviewSession, QuestionType, DifficultyLevel

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="AI Interview Coach",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        margin-bottom: 2rem;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .score-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 1rem 0;
    }
    .question-card {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #667eea;
        margin: 1rem 0;
    }
    .feedback-card {
        background: #e8f5e8;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #28a745;
        margin: 1rem 0;
    }
    .improvement-card {
        background: #fff3cd;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #ffc107;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables."""
    if 'agent' not in st.session_state:
        st.session_state.agent = None
    if 'session' not in st.session_state:
        st.session_state.session = None
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    if 'current_question_index' not in st.session_state:
        st.session_state.current_question_index = 0
    if 'is_interview_active' not in st.session_state:
        st.session_state.is_interview_active = False
    if 'is_interview_complete' not in st.session_state:
        st.session_state.is_interview_complete = False

def create_agent(api_key: str) -> InterviewCoachAgent:
    """Create and return an InterviewCoachAgent instance."""
    return InterviewCoachAgent(api_key=api_key)

def render_header():
    """Render the main header."""
    st.markdown('<h1 class="main-header">🎯 AI Interview Coach</h1>', unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align: center; margin-bottom: 2rem;">
        <p style="font-size: 1.2rem; color: #666;">
            Practice your interview skills with AI-powered feedback and scoring
        </p>
    </div>
    """, unsafe_allow_html=True)

def render_sidebar():
    """Render the sidebar configuration."""
    st.sidebar.header("🔧 Interview Configuration")
    
    # API Key input
    api_key = st.sidebar.text_input(
        "OpenAI API Key",
        type="password",
        help="Enter your OpenAI API key to start the interview"
    )
    
    if not api_key:
        st.sidebar.warning("Please enter your OpenAI API key to continue")
        return None
    
    # Job role selection
    job_roles = [
        "Software Engineer",
        "Data Scientist", 
        "DevOps Engineer",
        "Product Manager",
        "Data Engineer",
        "Machine Learning Engineer",
        "Full Stack Developer",
        "Backend Developer",
        "Frontend Developer"
    ]
    
    job_role = st.sidebar.selectbox("Job Role", job_roles)
    
    # Experience level
    experience_levels = ["Entry Level", "Mid Level", "Senior Level", "Lead/Principal"]
    experience_level = st.sidebar.selectbox("Experience Level", experience_levels)
    
    # Question count
    question_count = st.sidebar.slider("Number of Questions", 3, 15, 5)
    
    # Question types
    st.sidebar.subheader("Question Types")
    include_technical = st.sidebar.checkbox("Technical Questions", value=True)
    include_behavioral = st.sidebar.checkbox("Behavioral Questions", value=True)
    include_system_design = st.sidebar.checkbox("System Design", value=False)
    include_coding = st.sidebar.checkbox("Coding Questions", value=False)
    
    # Difficulty distribution
    st.sidebar.subheader("Difficulty Distribution")
    easy_pct = st.sidebar.slider("Easy (%)", 0, 100, 20) / 100
    medium_pct = st.sidebar.slider("Medium (%)", 0, 100, 60) / 100
    hard_pct = 1.0 - easy_pct - medium_pct
    
    if hard_pct < 0:
        st.sidebar.error("Total percentage cannot exceed 100%")
        return None
    
    st.sidebar.metric("Hard (%)", f"{hard_pct*100:.0f}%")
    
    # Create config
    config = InterviewConfig(
        job_role=job_role,
        experience_level=experience_level,
        question_count=question_count,
        include_technical=include_technical,
        include_behavioral=include_behavioral,
        include_system_design=include_system_design,
        include_coding=include_coding,
        difficulty_distribution={
            "easy": easy_pct,
            "medium": medium_pct,
            "hard": hard_pct
        }
    )
    
    return config, api_key

def render_interview_controls(config, api_key):
    """Render interview start/stop controls."""
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        if not st.session_state.is_interview_active and not st.session_state.is_interview_complete:
            if st.button("🚀 Start Interview", type="primary", use_container_width=True):
                try:
                    # Create agent
                    st.session_state.agent = create_agent(api_key)
                    
                    # Start interview
                    with st.spinner("Setting up your interview..."):
                        st.session_state.session = st.session_state.agent.start_interview(config)
                    
                    st.session_state.is_interview_active = True
                    st.session_state.current_question_index = 0
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"Error starting interview: {str(e)}")
        
        elif st.session_state.is_interview_active:
            if st.button("⏹️ End Interview", type="secondary", use_container_width=True):
                st.session_state.is_interview_active = False
                st.session_state.is_interview_complete = True
                st.rerun()
        
        elif st.session_state.is_interview_complete:
            if st.button("🔄 New Interview", type="primary", use_container_width=True):
                # Reset session state
                st.session_state.session = None
                st.session_state.messages = []
                st.session_state.current_question_index = 0
                st.session_state.is_interview_active = False
                st.session_state.is_interview_complete = False
                st.rerun()

def render_interview_interface():
    """Render the main interview interface."""
    if not st.session_state.is_interview_active and not st.session_state.is_interview_complete:
        st.info("👆 Configure your interview settings in the sidebar and click 'Start Interview' to begin!")
        return
    
    if st.session_state.is_interview_complete:
        render_interview_summary()
        return
    
    # Display current question
    if st.session_state.session and st.session_state.session.questions_asked:
        current_question = st.session_state.session.questions_asked[st.session_state.current_question_index]
        
        st.markdown(f"""
        <div class="question-card">
            <h3>Question {st.session_state.current_question_index + 1}/{len(st.session_state.session.questions_asked)}</h3>
            <p><strong>Type:</strong> {current_question.question_type.value.title()}</p>
            <p><strong>Difficulty:</strong> {current_question.difficulty.value.title()}</p>
            <hr>
            <p>{current_question.question}</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Answer input
        answer = st.text_area(
            "Your Answer:",
            height=200,
            placeholder="Type your answer here...",
            key=f"answer_{st.session_state.current_question_index}"
        )
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            if st.button("📝 Submit Answer", type="primary", use_container_width=True):
                if answer.strip():
                    # Process answer (simplified for demo)
                    st.success("Answer submitted! Processing feedback...")
                    st.session_state.current_question_index += 1
                    
                    if st.session_state.current_question_index >= len(st.session_state.session.questions_asked):
                        st.session_state.is_interview_active = False
                        st.session_state.is_interview_complete = True
                    
                    st.rerun()
                else:
                    st.warning("Please provide an answer before submitting.")
        
        with col2:
            if st.button("⏭️ Skip Question", type="secondary", use_container_width=True):
                st.session_state.current_question_index += 1
                
                if st.session_state.current_question_index >= len(st.session_state.session.questions_asked):
                    st.session_state.is_interview_active = False
                    st.session_state.is_interview_complete = True
                
                st.rerun()

def render_interview_summary():
    """Render the interview summary and results."""
    if not st.session_state.session:
        return
    
    session = st.session_state.session
    
    # Overall score
    if session.overall_score is not None:
        st.markdown(f"""
        <div class="score-card">
            <h2>Interview Complete! 🎉</h2>
            <h1>Overall Score: {session.overall_score:.1f}/10</h1>
        </div>
        """, unsafe_allow_html=True)
    
    # Question-by-question breakdown
    st.subheader("📊 Question-by-Question Breakdown")
    
    for i, (question, evaluation) in enumerate(zip(session.questions_asked, session.evaluations)):
        with st.expander(f"Question {i+1}: {question.question[:50]}..."):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.write(f"**Question:** {question.question}")
                st.write(f"**Type:** {question.question_type.value.title()}")
                st.write(f"**Difficulty:** {question.difficulty.value.title()}")
            
            with col2:
                st.metric("Score", f"{evaluation.score:.1f}/10")
            
            # Feedback
            st.markdown(f"""
            <div class="feedback-card">
                <h4>📝 Feedback</h4>
                <p>{evaluation.feedback}</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Strengths and improvements
            col1, col2 = st.columns(2)
            
            with col1:
                if evaluation.strengths:
                    st.markdown("**✅ Strengths:**")
                    for strength in evaluation.strengths:
                        st.write(f"• {strength}")
            
            with col2:
                if evaluation.improvements:
                    st.markdown("**🔧 Areas for Improvement:**")
                    for improvement in evaluation.improvements:
                        st.write(f"• {improvement}")
    
    # Recommendations
    st.subheader("💡 Recommendations")
    
    if session.overall_score is not None:
        if session.overall_score >= 8:
            st.success("Excellent performance! You're well-prepared for interviews.")
        elif session.overall_score >= 6:
            st.info("Good performance with room for improvement. Focus on the areas mentioned above.")
        else:
            st.warning("Consider more practice in the areas highlighted above before your next interview.")
    
    # Next steps
    st.subheader("🚀 Next Steps")
    st.markdown("""
    1. **Review Feedback**: Go through each question's detailed feedback
    2. **Practice Weak Areas**: Focus on questions where you scored lower
    3. **Mock Interviews**: Try different job roles and experience levels
    4. **STAR Method**: Practice the STAR method for behavioral questions
    5. **Technical Deep Dive**: Strengthen your knowledge in technical areas
    """)

def main():
    """Main application function."""
    initialize_session_state()
    
    # Render header
    render_header()
    
    # Render sidebar and get config
    sidebar_result = render_sidebar()
    if sidebar_result is None:
        return
    
    config, api_key = sidebar_result
    
    # Render interview controls
    render_interview_controls(config, api_key)
    
    # Render main interface
    render_interview_interface()

if __name__ == "__main__":
    main()
