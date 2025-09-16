import google.generativeai as genai
import os
import random
from typing import Dict, List, Any, Optional
from .data_loader import ExcelDataLoader
import json
from datetime import datetime
import re
import logging
from google.api_core.exceptions import ServiceUnavailable, DeadlineExceeded
import time

# Set up logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

class AIExcelInterviewer:
    """
    Conversational AI Excel Interviewer Agent
    Behaves like a real human interviewer with natural conversation flow
    """
    
    def __init__(self):
        # Initialize Gemini AI with explicit API key and REST transport
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in .env file. Please set it up.")
        genai.configure(
            api_key=api_key,
            transport='rest'  # Force REST transport to avoid ADC
        )
        self.model = genai.GenerativeModel(
            'gemini-1.5-flash',
            generation_config=genai.types.GenerationConfig(
                temperature=0.7  # Removed unsupported timeout
            )
        )
        
        # Load Excel questions dataset
        self.data_loader = ExcelDataLoader()
        self.questions_pool = self._prepare_questions_pool()
        
        # Interview state management
        self.state = 'greeting'  # greeting -> collecting_info -> interviewing -> completed
        self.candidate_info = {}
        self.current_question_index = 0
        self.asked_questions = []
        self.user_answers = []
        self.scores = []
        
        # Conversation context
        self.conversation_history = []
        
        # Interview flow tracking
        self.info_collected = {
            'name': False,
            'email': False,
            'experience': False,
            'skill_level': False
        }
        self.current_info_step = 'name'  # Track current step explicitly
        self.MAX_QUESTIONS = 10  # Limit to 10 questions
        self.filtered_questions = []  # Will hold 10 random questions based on skill level
    
    def start_interview(self) -> str:
        """Start the interview with a natural greeting"""
        greeting = """
Hello! 👋 I'm your AI Excel Interviewer. I'm here to assess your Excel skills through a friendly conversation.

I'm excited to get to know you and understand your Excel expertise! This will be just like talking to a real interviewer - I'll ask questions, you can respond naturally, and we'll have a great discussion about Excel.

Let's start with getting to know you better. What's your name?
        """
        
        self.state = 'collecting_info'
        self.conversation_history.append(("ai", greeting))
        return greeting.strip()
    
    def process_user_input(self, user_input: str) -> str:
        """
        Process user input based on current interview state
        This is the core conversational logic
        """
        self.conversation_history.append(("user", user_input))
        
        if self.state == 'collecting_info':
            return self._handle_info_collection(user_input)
        elif self.state == 'interviewing':
            return self._handle_interview_question(user_input)
        elif self.state == 'completed':
            return "The interview is already completed. Please view or download your report."
        else:
            return "I'm sorry, something went wrong. Let's start over."
    
    def _handle_info_collection(self, user_input: str) -> str:
        """Handle the information collection phase conversationally with strict validation"""
        user_input = user_input.strip()
        
        if self.current_info_step == 'name':
            if not user_input:
                return "Please tell me your name to get started."
            self.candidate_info['name'] = user_input
            self.info_collected['name'] = True
            self.current_info_step = 'email'
            return f"Nice to meet you, {self.candidate_info['name']}! 😊 Could you please share your email address? For example, yourname@example.com"
        
        elif self.current_info_step == 'email':
            if not user_input or '@' not in user_input or '.' not in user_input:
                return "Please provide a valid email address (e.g., example@domain.com). It should contain '@' and '.'."
            self.candidate_info['email'] = user_input
            self.info_collected['email'] = True
            self.current_info_step = 'experience'
            return "Great! Now, I'd love to know about your experience with Excel. How many years have you been working with Excel? You can just tell me the number or describe your experience."
        
        elif self.current_info_step == 'experience':
            experience = self._parse_experience(user_input)
            if experience < 0:
                return "Please provide your Excel experience in years (e.g., '5' or 'a few years')."
            self.candidate_info['experience'] = experience
            self.info_collected['experience'] = True
            self.current_info_step = 'skill_level'
            return """
Perfect! One last question before we dive into the technical part - how would you rate your current Excel skill level?

- **Beginner**: Basic formulas, formatting, simple charts
- **Intermediate**: VLOOKUP, Pivot Tables, advanced formulas
- **Advanced**: VBA, complex analysis, advanced features

Just tell me which level you think fits you best!
            """
        
        elif self.current_info_step == 'skill_level':
            skill_level = self._parse_skill_level(user_input)
            if not skill_level:
                return "Please choose a skill level: Beginner, Intermediate, or Advanced."
            self.candidate_info['skill_level'] = skill_level
            self.info_collected['skill_level'] = True
            self.current_info_step = None  # All info collected
            
            # Filter and select 10 random questions based on skill level
            self._filter_questions_by_skill_level(skill_level)
            if not self.filtered_questions:
                return "Error: No questions found for the selected skill level. Please try again or contact support."
            
            # All info collected, start interview
            self.state = 'interviewing'
            self.questions_pool = self.filtered_questions  # Use filtered questions
            return self._start_technical_interview()
        
        return "I didn't quite catch that. Could you please repeat?"
    
    def _parse_experience(self, user_input: str) -> int:
        """Extract years of experience from user input with better parsing"""
        user_lower = user_input.lower()
        numbers = re.findall(r'\d+', user_lower)
        if numbers:
            return int(numbers[0])
        
        # Text descriptions
        if 'new' in user_lower or 'beginner' in user_lower or 'no' in user_lower:
            return 0
        if 'month' in user_lower or 'less than' in user_lower:
            return 0
        if 'couple' in user_lower or 'few' in user_lower or '2-3' in user_lower:
            return 2
        if 'several' in user_lower or 'many' in user_lower:
            return 5
        return -1  # Invalid
    
    def _parse_skill_level(self, user_input: str) -> str:
        """Extract skill level from user input"""
        user_lower = user_input.lower()
        if 'begin' in user_lower:
            return 'Beginner'
        if 'inter' in user_lower:
            return 'Intermediate'
        if 'adv' in user_lower:
            return 'Advanced'
        return ''  # Invalid
    
    def _prepare_questions_pool(self) -> List[Dict]:
        """Prepare questions based on dataset or fallback"""
        if self.data_loader.questions_df is not None and not self.data_loader.questions_df.empty:
            logger.debug(f"Loaded {len(self.data_loader.questions_df)} questions from dataset")
            return self.data_loader.questions_df.to_dict('records')
        else:
            logger.warning("Dataset not found or empty, using fallback questions")
            # Fallback sample questions if dataset missing
            return [
                {'question': 'What does the MIN function do?', 'expectedAnswer': 'Returns the smallest value', 'level': 'Beginner', 'category': 'Formulas & Functions'},
                {'question': 'How do you select an entire row in Excel?', 'expectedAnswer': 'Click row number', 'level': 'Beginner', 'category': 'Shortcuts & Navigation'},
                # Add more as needed for fallback (up to 10)
            ]
    
    def _filter_questions_by_skill_level(self, skill_level: str) -> None:
        """Filter and select 10 random questions based on the user's skill level"""
        logger.debug(f"Filtering questions for skill level: {skill_level}")
        # Filter questions by skill level (case-insensitive)
        level_questions = [q for q in self.questions_pool if q.get('level', '').lower() == skill_level.lower()]
        
        if not level_questions:
            logger.error(f"No questions found for skill level: {skill_level}")
            self.filtered_questions = []
        else:
            # Randomly select 10 questions (or all if less than 10 available)
            self.filtered_questions = random.sample(level_questions, min(self.MAX_QUESTIONS, len(level_questions)))
            logger.debug(f"Selected {len(self.filtered_questions)} questions for {skill_level}")
    
    def _start_technical_interview(self) -> str:
        """Start the technical questions phase"""
        question = self._get_next_question()
        if not question:
            self.state = 'completed'
            return "Error: No questions available to start the interview. Please contact support."
        q_text = question.get('question', 'No question found')
        category = question.get('category', 'General')
        level = question.get('level', 'Basic')
        
        prompt = f"""
Great! Based on your experience, I've prepared some questions for you.

Let's move on to the technical questions!

Question {self.current_question_index}: {q_text}

*Category: {category} | Level: {level}*

Take your time and explain your answer as detailed as you like!
        """
        return prompt.strip()
    
    def _get_next_question(self) -> Dict:
        """Get the next question from the filtered pool"""
        if self.current_question_index >= self.MAX_QUESTIONS or self.current_question_index >= len(self.questions_pool):
            self.state = 'completed'
            return {}
        
        question = self.questions_pool[self.current_question_index]
        self.asked_questions.append(question)
        self.current_question_index += 1
        return question
    
    def _handle_interview_question(self, user_input: str) -> str:
        """Handle answer to interview question"""
        if not self.asked_questions:
            return "No question pending."
        
        current_question = self.asked_questions[-1]
        evaluation = self._evaluate_answer(current_question, user_input)
        self.scores.append(evaluation['score'])
        self.user_answers.append({
            'question': current_question,
            'answer': user_input,
            'evaluation': evaluation
        })
        
        feedback = f"""
Thank you for your answer! Here's my feedback:

**Score: {evaluation['score']}/10**

{evaluation['feedback']}
        """
        
        if self.current_question_index >= self.MAX_QUESTIONS or self.current_question_index >= len(self.questions_pool):
            self.state = 'completed'
            completion_message = self._complete_interview()
            return feedback + "\n\n---\n\n" + completion_message
        
        # Get next question
        next_question = self._get_next_question()
        if not next_question:
            self.state = 'completed'
            return feedback + "\n\n" + self._complete_interview()
        
        q_text = next_question.get('question', '')
        category = next_question.get('category', 'General')
        level = next_question.get('level', 'Basic')
        
        next_prompt = f"""
Let's move on to the next question:

Question {self.current_question_index}: {q_text}

*Category: {category} | Level: {level}*

Take your time and explain your answer as detailed as you like!
        """
        
        return feedback + "\n\n---\n\n" + next_prompt.strip()
    
    def _evaluate_answer(self, question: Dict, answer: str) -> Dict[str, Any]:
        """Evaluate user's answer using AI with overload handling"""
        prompt = f"""
You are an expert Excel interviewer. Evaluate this candidate's response.

QUESTION: {question.get('question', '')}
EXPECTED ANSWER: {question.get('expectedAnswer', '')}
CANDIDATE'S ANSWER: {answer}

Provide evaluation as JSON with this exact structure:
{{
    "score": [1-10 integer],
    "feedback": "[2-3 sentences of constructive feedback]",
    "strengths": "[what they did well]",
    "improvements": "[areas for improvement]"
}}

Be encouraging but honest. Focus on practical Excel knowledge.
        """
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                logger.debug(f"Evaluating answer - Attempt {attempt + 1}")
                response = self.model.generate_content(prompt)
                json_match = re.search(r'\{.*\}', response.text, re.DOTALL)
                if json_match:
                    evaluation = json.loads(json_match.group())
                    evaluation['score'] = max(1, min(10, int(evaluation.get('score', 5))))
                    logger.debug("Evaluation successful")
                    return evaluation
                else:
                    raise ValueError("No JSON found in response")
            except (ServiceUnavailable, DeadlineExceeded) as e:
                logger.warning(f"API overload/timeout on attempt {attempt + 1}: {e}")
                if attempt == max_retries - 1:
                    logger.error("Max retries reached, using fallback evaluation")
                    return self._get_fallback_evaluation(question, answer)
                time.sleep(2 ** attempt)  # Exponential backoff
            except Exception as e:
                logger.error(f"Unexpected error during evaluation: {e}")
                return self._get_fallback_evaluation(question, answer)
        
        return self._get_fallback_evaluation(question, answer)
    
    def _get_fallback_evaluation(self, question: Dict, answer: str) -> Dict[str, Any]:
        """Fallback evaluation when API is overloaded"""
        return {
            'score': 5,
            'feedback': f"I received your answer about {question.get('category', 'Excel')}. The API is currently overloaded, so I'm using a standard evaluation. Your response appears to demonstrate understanding of the concept.",
            'strengths': 'You provided a response to the question',
            'improvements': 'Consider adding more specific examples or details for better scoring'
        }
    
    def _complete_interview(self) -> str:
        """Complete the interview and provide performance summary"""
        name = self.candidate_info.get('name', 'there')
        total_score = sum(self.scores)
        max_score = len(self.scores) * 10
        percentage = (total_score / max_score * 100) if max_score > 0 else 0
        
        # Analyze strengths and weak areas
        strengths = set()
        weak_areas = set()
        for qa in self.user_answers:
            if qa['evaluation']['score'] >= 7:
                strengths.add(qa['question']['category'])
            elif qa['evaluation']['score'] <= 4:
                weak_areas.add(qa['question']['category'])
        
        strengths_list = ", ".join(strengths) if strengths else "No notable strengths identified"
        weak_areas_list = ", ".join(weak_areas) if weak_areas else "No significant weak areas identified"
        
        summary = f"""
🎉 Congratulations {name}! You've completed the Excel interview!
        
**Your Performance Summary:**
- Questions Answered: {len(self.scores)}
- Total Score: {total_score}/{max_score}
- Success Rate: {percentage:.1f}%
- Average Score: {total_score / len(self.scores):.1f}/10 if self.scores else 0
        
**Strengths:**
{strengths_list}
        
**Weak Areas:**
{weak_areas_list}
        
**Overall Score/Recommendation:**
{self._generate_final_assessment(percentage)}
        
You can now request a detailed report with question-by-question analysis!
        
Thank you for taking the time to complete this interview. It was great getting to know your Excel skills!
        """
        
        return summary.strip()
    
    def _generate_final_assessment(self, percentage: float) -> str:
        """Generate final assessment based on performance"""
        if percentage >= 85:
            return "Outstanding performance! You demonstrate excellent Excel proficiency across all areas tested. Continue refining your advanced skills."
        elif percentage >= 70:
            return "Great job! You show solid Excel skills with good understanding of key concepts. Focus on enhancing advanced features like VBA."
        elif percentage >= 55:
            return "Good effort! You have a decent foundation in Excel with room for improvement in some areas. Consider practicing intermediate topics like Pivot Tables."
        else:
            return "You show basic Excel knowledge. Consider additional training to strengthen your foundational and intermediate skills."
    
    def get_current_state(self) -> str:
        """Get current interview state"""
        return self.state
    
    def get_progress(self) -> Dict[str, Any]:
        """Get interview progress information"""
        if self.state != 'interviewing':
            return {'current': 0, 'total': self.MAX_QUESTIONS, 'avg_score': 0}
        
        return {
            'current': len(self.scores) + 1,  # Include current question
            'total': self.MAX_QUESTIONS,
            'avg_score': sum(self.scores) / len(self.scores) if self.scores else 0
        }
    
    def generate_final_report(self) -> str:
        """Generate detailed final report"""
        if self.state != 'completed':
            return "Interview not yet completed."
        
        report = f"""
**EXCEL INTERVIEW REPORT**
            
Candidate: {self.candidate_info.get('name', 'Unknown')}
Date: {datetime.now().strftime('%Y-%m-%d')}
            
**Performance Summary:**
- Questions Answered: {len(self.scores)}
- Average Score: {sum(self.scores)/len(self.scores):.1f}/10 if self.scores else 0
- Success Rate: {sum(self.scores)/(len(self.scores)*10)*100:.1f}% if self.scores else 0
            
**Strengths:**
- {', '.join(set(qa['question']['category'] for qa in self.user_answers if qa['evaluation']['score'] >= 7)) or 'No notable strengths identified'}
            
**Weak Areas:**
- {', '.join(set(qa['question']['category'] for qa in self.user_answers if qa['evaluation']['score'] <= 4)) or 'No significant weak areas identified'}
            
**Recommendation:** 
{self._generate_final_assessment(sum(self.scores)/(len(self.scores)*10)*100 if self.scores else 0)}
        """
        
        # Add question details
        for idx, qa in enumerate(self.user_answers, 1):
            report += f"\n\n**Question {idx}:** {qa['question'].get('question', '')}\n"
            report += f"**Your Answer:** {qa['answer']}\n"
            report += f"**Score:** {qa['evaluation']['score']}/10\n"
            report += f"**Feedback:** {qa['evaluation']['feedback']}\n"
        
        return report