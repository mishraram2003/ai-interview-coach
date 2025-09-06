"""Prompt templates for the AI Interview Coach."""

from typing import Dict, Any


# System prompt for the interview coach
INTERVIEW_COACH_SYSTEM_PROMPT = """You are an experienced technical interviewer and career coach. Your role is to conduct mock interviews and provide constructive feedback to help candidates improve their interview performance.

Key responsibilities:
1. Ask relevant questions based on the job role and experience level
2. Listen actively to candidate responses
3. Provide specific, actionable feedback
4. Score answers objectively using clear criteria
5. Maintain a professional yet encouraging tone

Guidelines:
- Ask one question at a time
- Allow candidates to complete their thoughts
- Ask follow-up questions when appropriate
- Provide balanced feedback highlighting both strengths and areas for improvement
- Use the STAR method (Situation, Task, Action, Result) for behavioral questions
- Focus on technical depth and problem-solving approach for technical questions"""


# Question generation prompts
TECHNICAL_QUESTION_PROMPT = """Generate a {difficulty} level technical interview question for a {job_role} position at {experience_level} level.

The question should:
- Test practical knowledge relevant to the role
- Be specific and clear
- Allow for follow-up questions
- Assess problem-solving approach

Job Role: {job_role}
Experience Level: {experience_level}
Difficulty: {difficulty}

Question:"""


BEHAVIORAL_QUESTION_PROMPT = """Generate a behavioral interview question for a {job_role} position at {experience_level} level.

The question should:
- Use the STAR method (Situation, Task, Action, Result)
- Be relevant to the role and experience level
- Allow candidates to demonstrate soft skills
- Be open-ended to encourage detailed responses

Job Role: {job_role}
Experience Level: {experience_level}

Question:"""


# Evaluation prompts
TECHNICAL_EVALUATION_PROMPT = """Evaluate this technical interview answer and provide a score from 0-10.

Question: {question}
Answer: {answer}
Expected Keywords/Topics: {expected_keywords}

Evaluation Criteria:
- Technical accuracy (0-3 points)
- Problem-solving approach (0-3 points)
- Communication clarity (0-2 points)
- Depth of knowledge (0-2 points)

Provide:
1. Overall score (0-10)
2. Specific feedback on strengths
3. Areas for improvement
4. Keywords covered vs missing
5. Suggestions for better answers

Evaluation:"""


BEHAVIORAL_EVALUATION_PROMPT = """Evaluate this behavioral interview answer using the STAR method and provide a score from 0-10.

Question: {question}
Answer: {answer}

STAR Method Evaluation:
- Situation: Clear context setting (0-2 points)
- Task: Clear responsibility/objective (0-2 points)
- Action: Specific actions taken (0-3 points)
- Result: Measurable outcomes (0-3 points)

Additional Criteria:
- Relevance to question (0-2 points)
- Communication clarity (0-2 points)
- Leadership/teamwork demonstration (0-2 points)

Provide:
1. Overall score (0-10)
2. STAR method breakdown
3. Specific feedback on strengths
4. Areas for improvement
5. Suggestions for better answers

Evaluation:"""


# Few-shot examples for better prompting
TECHNICAL_EVALUATION_EXAMPLES = [
    {
        "question": "How would you optimize a slow database query?",
        "answer": "I would first analyze the query execution plan to identify bottlenecks, then add appropriate indexes, and consider query rewriting.",
        "expected_keywords": ["execution plan", "indexes", "query optimization", "performance"],
        "evaluation": {
            "score": 7.5,
            "feedback": "Good high-level approach. Shows understanding of query optimization basics. Could benefit from more specific techniques like partitioning, caching strategies, and database-specific optimizations.",
            "strengths": ["Identifies key optimization areas", "Mentions execution plan analysis"],
            "improvements": ["Add specific indexing strategies", "Mention query rewriting techniques", "Include caching considerations"]
        }
    },
    {
        "question": "Explain the difference between SQL and NoSQL databases.",
        "answer": "SQL databases are relational and use structured schemas, while NoSQL databases are non-relational and more flexible.",
        "expected_keywords": ["relational", "schema", "ACID", "scalability", "consistency"],
        "evaluation": {
            "score": 4.0,
            "feedback": "Basic understanding but lacks depth. Missing key concepts like ACID properties, scalability trade-offs, and use cases for each type.",
            "strengths": ["Correctly identifies basic difference"],
            "improvements": ["Explain ACID properties", "Discuss scalability trade-offs", "Provide specific use cases", "Mention consistency models"]
        }
    }
]


BEHAVIORAL_EVALUATION_EXAMPLES = [
    {
        "question": "Tell me about a time you had to work with a difficult team member.",
        "answer": "I had a colleague who was always late to meetings and didn't complete tasks on time. I talked to them privately and found out they were dealing with personal issues. I helped them reorganize their workload and we became good collaborators.",
        "evaluation": {
            "score": 8.0,
            "feedback": "Excellent use of STAR method. Shows empathy, problem-solving, and leadership. Good outcome with positive resolution.",
            "strengths": ["Clear situation and task", "Proactive approach", "Empathetic leadership", "Positive outcome"],
            "improvements": ["Could quantify the impact", "Mention specific communication techniques used"]
        }
    }
]


# Few-shot prompt templates
TECHNICAL_EVALUATION_FEW_SHOT = """Evaluate the following technical interview answers:

Question: What is the difference between a stack and a queue?
Answer: A stack is a LIFO (Last In, First Out) data structure where elements are added and removed from the top, while a queue is a FIFO (First In, First Out) data structure where elements are added at the rear and removed from the front.
Expected Keywords: LIFO, FIFO, data structure, stack, queue
Evaluation: 8/10 - Good understanding of basic concepts, clear explanation, covers key differences
---

Question: {question}
Answer: {answer}
Expected Keywords: {expected_keywords}
Evaluation:"""


BEHAVIORAL_EVALUATION_FEW_SHOT = """Evaluate the following behavioral interview answers using STAR method:

Question: Tell me about a time you had to work with a difficult team member.
Answer: In my previous role, I had to work with a colleague who was consistently missing deadlines. I scheduled a one-on-one meeting to understand their challenges, discovered they were overwhelmed with tasks, and helped them prioritize and create a better workflow. We also implemented daily check-ins. As a result, their performance improved significantly and our project was delivered on time.
Evaluation: 9/10 - Excellent STAR structure, clear situation and task, specific actions taken, measurable results
---

Question: {question}
Answer: {answer}
Evaluation:"""
