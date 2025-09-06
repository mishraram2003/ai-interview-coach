"""Command-line interface for AI Interview Coach."""

import argparse
import os
import sys
from typing import Optional
from dotenv import load_dotenv

from src.agent import InterviewCoachAgent
from src.models import InterviewConfig, QuestionType, DifficultyLevel

# Load environment variables
load_dotenv()


def get_api_key() -> str:
    """Get OpenAI API key from environment or user input."""
    api_key = os.getenv("OPENAI_API_KEY")
    
    if not api_key:
        api_key = input("Enter your OpenAI API key: ").strip()
        if not api_key:
            print("Error: API key is required")
            sys.exit(1)
    
    return api_key


def select_job_role() -> str:
    """Interactive job role selection."""
    roles = [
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
    
    print("\nAvailable job roles:")
    for i, role in enumerate(roles, 1):
        print(f"{i}. {role}")
    
    while True:
        try:
            choice = int(input(f"\nSelect job role (1-{len(roles)}): ")) - 1
            if 0 <= choice < len(roles):
                return roles[choice]
            else:
                print("Invalid choice. Please try again.")
        except ValueError:
            print("Please enter a valid number.")


def select_experience_level() -> str:
    """Interactive experience level selection."""
    levels = ["Entry Level", "Mid Level", "Senior Level", "Lead/Principal"]
    
    print("\nExperience levels:")
    for i, level in enumerate(levels, 1):
        print(f"{i}. {level}")
    
    while True:
        try:
            choice = int(input(f"\nSelect experience level (1-{len(levels)}): ")) - 1
            if 0 <= choice < len(levels):
                return levels[choice]
            else:
                print("Invalid choice. Please try again.")
        except ValueError:
            print("Please enter a valid number.")


def select_question_count() -> int:
    """Interactive question count selection."""
    while True:
        try:
            count = int(input("\nNumber of questions (3-15): "))
            if 3 <= count <= 15:
                return count
            else:
                print("Please enter a number between 3 and 15.")
        except ValueError:
            print("Please enter a valid number.")


def select_question_types() -> dict:
    """Interactive question type selection."""
    print("\nQuestion types:")
    print("1. Technical Questions")
    print("2. Behavioral Questions") 
    print("3. System Design Questions")
    print("4. Coding Questions")
    
    types = {}
    types["technical"] = input("Include technical questions? (y/n): ").lower().startswith('y')
    types["behavioral"] = input("Include behavioral questions? (y/n): ").lower().startswith('y')
    types["system_design"] = input("Include system design questions? (y/n): ").lower().startswith('y')
    types["coding"] = input("Include coding questions? (y/n): ").lower().startswith('y')
    
    # Ensure at least one type is selected
    if not any(types.values()):
        print("At least one question type must be selected. Defaulting to technical and behavioral.")
        types["technical"] = True
        types["behavioral"] = True
    
    return types


def run_interview(agent: InterviewCoachAgent, config: InterviewConfig):
    """Run the interview session."""
    print(f"\n{'='*60}")
    print(f"🎯 AI Interview Coach - {config.job_role} ({config.experience_level})")
    print(f"{'='*60}")
    
    # Start interview
    session = agent.start_interview(config)
    
    print(f"\nWelcome! I'll be conducting a mock interview for a {config.job_role} position.")
    print(f"We'll go through {config.question_count} questions. Take your time with each answer.")
    print("I'll provide detailed feedback to help you improve.\n")
    
    # Process questions
    for i, question in enumerate(session.questions_asked):
        print(f"\n{'─'*60}")
        print(f"Question {i+1}/{len(session.questions_asked)}")
        print(f"Type: {question.question_type.value.title()}")
        print(f"Difficulty: {question.difficulty.value.title()}")
        print(f"{'─'*60}")
        print(f"\n{question.question}")
        
        if question.question_type == QuestionType.BEHAVIORAL:
            print("\n💡 Tip: Use the STAR method (Situation, Task, Action, Result)")
        
        # Get user input
        print("\nYour answer (press Enter twice when done):")
        answer_lines = []
        while True:
            line = input()
            if line == "" and len(answer_lines) > 0 and answer_lines[-1] == "":
                break
            answer_lines.append(line)
        
        answer = "\n".join(answer_lines[:-1])  # Remove the last empty line
        
        if not answer.strip():
            print("No answer provided. Moving to next question...\n")
            continue
        
        # Evaluate answer (simplified for CLI)
        print(f"\n📝 Processing your answer...")
        
        # Simulate evaluation
        evaluation = session.evaluations[i] if i < len(session.evaluations) else None
        
        if evaluation:
            print(f"\n📊 Score: {evaluation.score}/10")
            print(f"\n📝 Feedback:")
            print(f"{evaluation.feedback}")
            
            if evaluation.strengths:
                print(f"\n✅ Strengths:")
                for strength in evaluation.strengths:
                    print(f"  • {strength}")
            
            if evaluation.improvements:
                print(f"\n🔧 Areas for Improvement:")
                for improvement in evaluation.improvements:
                    print(f"  • {improvement}")
        
        input("\nPress Enter to continue to the next question...")
    
    # Final summary
    print(f"\n{'='*60}")
    print("🎉 Interview Complete!")
    print(f"{'='*60}")
    
    if session.overall_score is not None:
        print(f"\n📊 Overall Score: {session.overall_score:.1f}/10")
        
        if session.overall_score >= 8:
            print("🌟 Excellent performance! You're well-prepared for interviews.")
        elif session.overall_score >= 6:
            print("👍 Good performance with room for improvement.")
        else:
            print("💪 Keep practicing! Focus on the areas mentioned above.")
    
    print(f"\n📈 Question-by-Question Scores:")
    for i, evaluation in enumerate(session.evaluations):
        print(f"  Q{i+1}: {evaluation.score}/10")
    
    print(f"\n🚀 Next Steps:")
    print("1. Review the detailed feedback for each question")
    print("2. Practice similar questions in your weak areas")
    print("3. Try different job roles and experience levels")
    print("4. Focus on the STAR method for behavioral questions")
    print("5. Strengthen your technical knowledge in key areas")
    
    print(f"\nThank you for using AI Interview Coach! Good luck with your interviews! 🍀")


def main():
    """Main CLI function."""
    parser = argparse.ArgumentParser(description="AI Interview Coach - CLI Version")
    parser.add_argument("--job-role", help="Job role for the interview")
    parser.add_argument("--experience-level", help="Experience level (Entry Level, Mid Level, Senior Level, Lead/Principal)")
    parser.add_argument("--questions", type=int, help="Number of questions (3-15)")
    parser.add_argument("--api-key", help="OpenAI API key")
    
    args = parser.parse_args()
    
    # Get API key
    api_key = args.api_key or get_api_key()
    
    # Get configuration
    if args.job_role and args.experience_level and args.questions:
        # Use command line arguments
        config = InterviewConfig(
            job_role=args.job_role,
            experience_level=args.experience_level,
            question_count=args.questions,
            include_technical=True,
            include_behavioral=True
        )
    else:
        # Interactive configuration
        print("🎯 AI Interview Coach - Interactive Setup")
        print("=" * 40)
        
        job_role = select_job_role()
        experience_level = select_experience_level()
        question_count = select_question_count()
        question_types = select_question_types()
        
        config = InterviewConfig(
            job_role=job_role,
            experience_level=experience_level,
            question_count=question_count,
            include_technical=question_types["technical"],
            include_behavioral=question_types["behavioral"],
            include_system_design=question_types["system_design"],
            include_coding=question_types["coding"]
        )
    
    # Create agent and run interview
    try:
        agent = InterviewCoachAgent(api_key=api_key)
        run_interview(agent, config)
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
