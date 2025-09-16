------>>>>>>  https://excelninja-ai-interviewer.streamlit.app/ <<<<<------------------



A sophisticated AI-powered interview system that conducts natural, conversational Excel skill assessments. Unlike traditional form-based systems, this interviewer behaves like a real human interviewer with natural conversation flow, voice interaction, and intelligent question adaptation.

## ✨ Key Features

### 🎯 **True Conversational AI**
- Natural greeting and information collection
- Human-like conversation flow
- Contextual follow-up questions
- Personality-driven interactions

### 🗣️ **Voice Interaction**
- **Voice Input**: Speak your answers naturally
- **Voice Output**: AI reads questions and responses aloud
- **Hands-free Operation**: Complete interviews without typing

### 🧠 **Intelligent Assessment**
- Real-time answer evaluation using Google Gemini AI
- Adaptive questioning based on performance
- Contextual feedback and scoring
- Performance tracking across categories

### 📊 **Your Excel Dataset Integration**
- Seamlessly loads your 300-question Excel dataset
- Supports Basic (100), Intermediate (100), Advanced (100) questions
- Automatic categorization and level filtering
- Preserves all your question metadata

### 📈 **Comprehensive Reporting**
- Professional PDF reports with detailed analysis
- Question-by-question breakdown
- Performance visualization
- AI-generated recommendations

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))
- Your Excel question dataset (300 questions)

### Installation

1. **Clone or download this project**
   ```bash
   git clone <repository-url>
   cd ai-excel-interviewer
   ```

2. **Run automatic setup**
   ```bash
   python setup.py
   ```

3. **Configure your API key**
   Edit `.env` file:
   ```
   GEMINI_API_KEY=your_actual_api_key_here
   ```

4. **Add your Excel dataset**
   Place your Excel file at: `data/Excel_Interview_Questions_Dataset.xlsx`

5. **Launch the interviewer**
   ```bash
   python -m streamlit run app.py
   ```

## 💬 How It Works

### Interview Flow
1. **Natural Greeting**: AI introduces itself and explains the process
2. **Information Collection**: Conversationally asks for name, email, experience
3. **Skill Assessment**: AI determines appropriate question level
4. **Technical Interview**: Asks questions one by one with natural flow
5. **Real-time Feedback**: Provides immediate evaluation after each answer
6. **Comprehensive Report**: Generates detailed performance analysis

### Sample Conversation
```
🤖 AI: Hello! I'm your AI Excel Interviewer. I'm excited to get to know you 
      and understand your Excel expertise! Let's start with getting to know 
      you better. What's your name?

👤 User: Hi, I'm John Smith

🤖 AI: Nice to meet you, John! Could you please share your email address?

👤 User: john.smith@email.com

🤖 AI: Great! Now, I'd love to know about your experience with Excel. 
      How many years have you been working with Excel?

👤 User: About 3 years professionally

🤖 AI: Perfect! One last question - how would you rate your Excel skill level?
      Beginner, Intermediate, or Advanced?

👤 User: I'd say intermediate

🤖 AI: Excellent, John! Based on your Intermediate level, I've prepared some 
      questions that will help us assess your Excel skills. Let's start with 
      our first question:
      
      **Question 1:** What is the difference between VLOOKUP and HLOOKUP functions?
```

## 📁 Excel Dataset Requirements

Your Excel file should have these columns:
- **Question**: The interview question text
- **Expected Answer**: Model answer for evaluation
- **Level**: Basic/Intermediate/Advanced
- **Category**: Question category (Formulas, Shortcuts, etc.)
- **Keywords**: Relevant keywords (optional)
- **Hint**: Helpful hint for candidates (optional)

## 🎤 Voice Features

### Voice Input
- Click the microphone button to speak answers
- Supports multiple speech recognition engines
- Automatic transcription to text
- Fallback to typing if speech fails

### Voice Output  
- Toggle AI voice responses on/off
- Natural speech synthesis
- Adjustable speech rate and volume
- Background processing (non-blocking)

## 🔧 Technical Architecture

```
ai-excel-interviewer/
├── app.py                    # Main Streamlit application
├── ai_interviewer/
│   ├── agent.py             # Core conversational AI logic
│   ├── data_loader.py       # Excel dataset handler
│   ├── speech_handler.py    # Voice input/output
│   └── report_generator.py  # PDF report generation
├── data/
│   └── your_dataset.xlsx    # Your 300 questions
└── reports/                 # Generated PDF reports
```

## 🧪 Testing

Run comprehensive tests:
```bash
python run_tests.py
```

Tests verify:
- Package installations
- API key configuration  
- Excel data loading
- AI agent functionality
- Voice capabilities
- Report generation

## 🎯 Advanced Features

### Adaptive Intelligence
- Questions adapt based on previous answers
- Performance-based difficulty adjustment
- Category balancing across interview
- Time-aware question selection


### State Management
- Maintains conversation context
- Tracks interview progress
- Handles interruptions gracefully
- Saves partial progress

### Professional Reporting
- Multi-page PDF reports
- Performance visualizations
- Category-wise analysis
- Actionable recommendations

## 🛠️ Troubleshooting

### Common Issues

**API Key Issues**
```bash
# Verify API key is set
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('API Key:', os.getenv('GEMINI_API_KEY')[:10] + '...')"
```

**Audio Issues**
```bash
# Test audio components
python -c "from ai_interviewer.speech_handler import SpeechHandler; sh = SpeechHandler(); print(sh.test_audio())"
```

**Excel Loading Issues**
```bash
# Verify dataset structure
python -c "from ai_interviewer.data_loader import ExcelDataLoader; loader = ExcelDataLoader(); print(loader.get_dataset_stats())"
```

## 📊 Performance Metrics

The system tracks:
- **Response Quality**: AI-evaluated answer accuracy
- **Category Performance**: Skills across different Excel areas
- **Progress Tracking**: Real-time interview advancement
- **Time Analysis**: Response time patterns
- **Improvement Areas**: Specific skill gaps identified

## 🔒 Privacy & Security

- No data stored permanently on servers
- Voice processing happens locally when possible
- Interview data cleared after session
- API calls use secure HTTPS
- Personal information handled responsibly

## 🤝 Contributing

This system is designed to be extensible:
- Add new question categories
- Integrate additional AI models
- Enhance voice recognition
- Improve report formatting
- Add multilingual support

## 🎉 What Makes This Special

Unlike traditional interview systems that use forms and static questions, this AI interviewer:

✅ **Converses naturally** like a human interviewer
✅ **Adapts questions** based on your responses  
✅ **Provides voice interaction** for accessibility
✅ **Uses your actual dataset** of 300 questions
✅ **Gives real-time feedback** with detailed explanations
✅ **Generates professional reports** with actionable insights
✅ **Maintains conversation context** throughout the interview
✅ **Handles interruptions gracefully** with state management

This creates an engaging, professional interview experience that truly assesses Excel skills in a conversational, human-like manner.
```

This complete redesigned system addresses all your requirements:

1. **True Conversational AI**: The agent greets naturally, asks for information step-by-step, and maintains conversation flow
2. **Your Excel Dataset**: Seamlessly integrates your 300-question dataset with proper column mapping
3. **Voice Interaction**: Full voice input/output capabilities with speech recognition and text-to-speech
4. **Intelligent Evaluation**: Uses Gemini AI for real-time answer assessment
5. **Professional Reports**: Generates comprehensive PDF reports with detailed analysis
6. **State Management**: Properly tracks interview progress and handles all states
7. **Natural Flow**: No more form submissions - pure conversational interaction

The system now behaves like a real human interviewer while leveraging your existing Excel question database!# Conversational AI Excel Interviewer - Complete Redesign

## File Structure:
```
ai-excel-interviewer/
├── .env                    # API keys
├── requirements.txt
├── app.py                 # Main Streamlit app
├── ai_interviewer/
│   ├── __init__.py
│   ├── agent.py          # Main AI interviewer agent
│   ├── data_loader.py    # Excel data handler
│   ├── speech_handler.py # Voice input/output
│   └── report_generator.py # Final reports
└── data/
    └── your_excel_file.xlsx # Your 300 questions dataset
```

## requirements.txt
```
streamlit==1.28.0
google-generativeai==0.3.1
pandas==2.1.3
openpyxl==3.1.2
python-dotenv==1.0.0
streamlit-chat==0.1.1
speech-recognition==3.10.0
pyttsx3==2.90
pyaudio==0.2.11
sounddevice==0.4.6
numpy==1.24.3
reportlab==4.0.7
plotly==5.17.0
