# 🎯 AI Interview Coach

An AI-powered interview coaching application that helps you practice for technical and behavioral interviews with personalized feedback and scoring.

## ✨ Features

- **Multiple Interfaces**: Web UI (Streamlit) and Command Line Interface
- **Customizable Interviews**: Choose job roles, experience levels, and question types
- **Smart Question Generation**: AI-generated questions tailored to your role and level
- **Real-time Feedback**: Detailed scoring and feedback for each answer
- **Multiple Question Types**: Technical, Behavioral, System Design, and Coding questions
- **Difficulty Distribution**: Customizable difficulty levels (Easy, Medium, Hard)
- **STAR Method Support**: Built-in guidance for behavioral questions
- **Session Management**: Track your progress and performance over time

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- OpenAI API key

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd ai_interview_coach
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp env_example.txt .env
# Edit .env and add your OpenAI API key
```

### Usage

#### Web Interface (Recommended)

Launch the Streamlit web app:
```bash
streamlit run app.py
```

Then open your browser to `http://localhost:8501`

#### Command Line Interface

Run the CLI version:
```bash
python cli.py
```

Or with specific parameters:
```bash
python cli.py --job-role "Software Engineer" --experience-level "Mid Level" --questions 5
```

## 🎮 How to Use

### Web Interface

1. **Configure Interview**: Use the sidebar to select:
   - Job role (Software Engineer, Data Scientist, etc.)
   - Experience level (Entry, Mid, Senior, Lead/Principal)
   - Number of questions (3-15)
   - Question types (Technical, Behavioral, System Design, Coding)
   - Difficulty distribution

2. **Start Interview**: Click "Start Interview" to begin

3. **Answer Questions**: Type your answers in the text area and submit

4. **Review Feedback**: Get detailed feedback, scores, and improvement suggestions

5. **View Summary**: See your overall performance and recommendations

### CLI Interface

1. Run the CLI tool
2. Follow the interactive prompts to configure your interview
3. Answer questions as they appear
4. Review feedback after each answer
5. Get a comprehensive summary at the end

## 🏗️ Project Structure

```
ai_interview_coach/
├── app.py                 # Streamlit web interface
├── cli.py                 # Command line interface
├── requirements.txt       # Python dependencies
├── env_example.txt        # Environment variables template
├── README.md             # This file
└── src/
    ├── __init__.py
    ├── agent.py          # Core AI agent using LangGraph
    ├── models.py         # Data models and schemas
    └── prompts.py        # AI prompts for question generation
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file with:
```
OPENAI_API_KEY=your_api_key_here
```

### Interview Configuration

- **Job Roles**: Software Engineer, Data Scientist, DevOps Engineer, Product Manager, Data Engineer, Machine Learning Engineer, Full Stack Developer, Backend Developer, Frontend Developer
- **Experience Levels**: Entry Level, Mid Level, Senior Level, Lead/Principal
- **Question Types**: Technical, Behavioral, System Design, Coding
- **Difficulty Levels**: Easy (20%), Medium (60%), Hard (20%) - customizable

## 🧠 How It Works

1. **Question Generation**: Uses OpenAI's GPT models to generate contextually relevant questions based on job role and experience level
2. **Answer Evaluation**: AI evaluates answers using structured prompts and provides detailed feedback
3. **Scoring System**: 0-10 scale with specific criteria for different question types
4. **Feedback Generation**: Provides strengths, improvements, and keyword coverage analysis
5. **Session Management**: Tracks progress and provides overall performance metrics

## 📊 Question Types

### Technical Questions
- Algorithm and data structure problems
- System architecture concepts
- Technology-specific knowledge
- Problem-solving scenarios

### Behavioral Questions
- STAR method (Situation, Task, Action, Result)
- Leadership and teamwork examples
- Conflict resolution scenarios
- Career growth and motivation

### System Design Questions
- Scalability and performance
- Database design
- API architecture
- Microservices and distributed systems

### Coding Questions
- Algorithm implementation
- Code optimization
- Debugging scenarios
- Best practices and patterns

## 🎯 Tips for Best Results

1. **Be Specific**: Use concrete examples and metrics in your answers
2. **STAR Method**: For behavioral questions, structure your answers with Situation, Task, Action, Result
3. **Practice Regularly**: Try different job roles and experience levels
4. **Review Feedback**: Pay attention to the detailed feedback and improvement suggestions
5. **Time Management**: Practice answering questions within reasonable time limits

## 🛠️ Development

### Dependencies

- `langchain`: AI framework for building applications
- `langchain-openai`: OpenAI integration
- `langgraph`: Workflow management
- `streamlit`: Web interface
- `pydantic`: Data validation
- `python-dotenv`: Environment variable management

### Architecture

The application uses LangGraph for workflow management, with separate nodes for:
- Greeting and setup
- Question generation
- Answer evaluation
- Feedback provision
- Interview conclusion

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

If you encounter any issues or have questions:
1. Check the existing issues on GitHub
2. Create a new issue with detailed information
3. Include error messages and steps to reproduce

## 🎉 Acknowledgments

- Built with OpenAI's GPT models
- Uses LangChain and LangGraph frameworks
- Streamlit for the web interface
- Pydantic for data validation

---

**Good luck with your interviews! 🍀**
