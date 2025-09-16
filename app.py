import streamlit as st
import os
from dotenv import load_dotenv
from ai_interviewer.agent import AIExcelInterviewer
from ai_interviewer.speech_handler import SpeechHandler
import time

# Load environment variables
load_dotenv()
# prefer env var, otherwise Streamlit secrets (deployed)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    st.error("API key not found. Add GEMINI_API_KEY to .env (local) or to Streamlit Secrets (deployed).")
# Page config
st.set_page_config(
    page_title="ExcelNinja",
    page_icon="🥷",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Enhanced Custom CSS - Professional AI Agent UI
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    .main {
        padding: 0;
        background: linear-gradient(135deg, #1e1e2e 0%, #2d3748 50%, #1e1e2e 100%);
        min-height: 100vh;
        font-family: 'Inter', sans-serif;
    }
    
    /* Remove all default streamlit styling */
    .block-container {
        padding: 1rem;
        max-width: none;
    }
    
    /* Enhanced Header Section with Ninja */
    .header-container {
        background: linear-gradient(135deg, #FF6B35 0%, #F7931E 50%, #FF6B35 100%);
        padding: 2rem 2rem;
        margin: -1rem -1rem 2rem -1rem;
        border-bottom: 3px solid #FFD700;
        box-shadow: 0 8px 32px rgba(255, 107, 53, 0.4);
        position: relative;
        overflow: hidden;
    }
    
    .header-container::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: linear-gradient(45deg, transparent 30%, rgba(255,255,255,0.1) 50%, transparent 70%);
        animation: shimmer 4s infinite;
    }
    
    .header-title {
        color: #FFFFFF;
        font-size: 3rem;
        font-weight: 700;
        text-align: center;
        margin: 0;
        text-shadow: 3px 3px 6px rgba(0,0,0,0.6);
        letter-spacing: -1px;
        position: relative;
        z-index: 1;
    }
    
    .header-subtitle {
        color: #FFF8DC;
        text-align: center;
        font-size: 1.3rem;
        margin-top: 0.8rem;
        font-weight: 500;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.5);
        position: relative;
        z-index: 1;
    }
    
    @keyframes shimmer {
        0% { transform: translateX(-100%) translateY(-100%) rotate(45deg); }
        100% { transform: translateX(100%) translateY(100%) rotate(45deg); }
    }
    
    /* Chat Container - Clean, No Background Box */
    .chat-container {
        background: transparent;
        max-width: 900px;
        margin: 0 auto;
        padding: 0 1rem;
    }
    
    /* Message Styling - Solid Colors */
    .ai-message {
        background: #4A90E2;
        color: white;
        padding: 1.5rem 2rem;
        border-radius: 25px 25px 25px 8px;
        margin: 1.5rem 0;
        box-shadow: 0 4px 15px rgba(74, 144, 226, 0.3);
        border: 1px solid rgba(255, 215, 0, 0.3);
        position: relative;
        max-width: 85%;
        font-size: 1rem;
        line-height: 1.5;
    }
    
    .ai-message::before {
        content: '🥷';
        position: absolute;
        left: -12px;
        top: -8px;
        background: #FF6B35;
        width: 35px;
        height: 35px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1rem;
        border: 2px solid #FFD700;
    }
    
    .user-message {
        background: #4A90E2;
        color: #FFFFFF;
        padding: 1.5rem 2rem;
        border-radius: 25px 25px 8px 25px;
        margin: 1.5rem 0 1.5rem auto;
        box-shadow: 0 4px 15px rgba(108, 92, 231, 0.3);
        border: 1px solid #FF6B35;
        position: relative;
        max-width: 85%;
        font-size: 1rem;
        line-height: 1.5;
    }
    
    .user-message::before {
        content: '👤';
        position: absolute;
        right: -12px;
        top: -8px;
        background: #FF6B35;
        width: 35px;
        height: 35px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1rem;
        border: 2px solid #FFD700;
    }
    
    /* Typing Indicator */
    .typing-indicator {
        background: rgba(74, 144, 226, 0.2);
        padding: 1rem 1.5rem;
        border-radius: 20px;
        margin: 1rem 0;
        color: #4A90E2;
        font-style: italic;
        border: 1px solid rgba(74, 144, 226, 0.3);
        max-width: 85%;
    }
    
    /* Progress Bar */
    .interview-progress {
        background: linear-gradient(90deg, rgba(255, 107, 53, 0.2) 0%, rgba(255, 215, 0, 0.2) 100%);
        padding: 1.2rem;
        border-radius: 15px;
        margin-bottom: 2rem;
        text-align: center;
        color: #FFD700;
        border: 1px solid rgba(255, 215, 0, 0.4);
        font-weight: 600;
        box-shadow: 0 2px 10px rgba(255, 107, 53, 0.2);
    }
    
    /* Input Section */
    .input-section {
        background: rgba(255, 255, 255, 0.08);
        padding: 1.5rem;
        border-radius: 20px;
        margin-top: 2rem;
        border: 1px solid rgba(255, 107, 53, 0.3);
        backdrop-filter: blur(10px);
    }
    
    /* Enhanced Input Field */
    .stTextInput > div > div > input {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.12) 0%, rgba(255, 107, 53, 0.08) 100%) !important;
        color: #FFFFFF !important;
        border: 2px solid #FF6B35 !important;
        border-radius: 15px !important;
        padding: 15px 20px !important;
        font-size: 1rem !important;
        font-family: 'Inter', sans-serif !important;
        transition: all 0.3s ease !important;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #FFD700 !important;
        box-shadow: 0 0 20px rgba(255, 215, 0, 0.3) !important;
        background: rgba(255, 107, 53, 0.12) !important;
    }
    
    .stTextInput > div > div > label {
        color: #FFD700 !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
    }
    
    /* Mic Button Styling */
    .mic-button {
        background: linear-gradient(135deg, #FF6B35 0%, #F7931E 100%);
        border: 2px solid #FFD700;
        border-radius: 50%;
        width: 50px;
        height: 50px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        cursor: pointer;
        transition: all 0.3s ease;
        font-size: 1.2rem;
        margin-top: 1rem;
        box-shadow: 0 4px 15px rgba(255, 107, 53, 0.4);
    }
    
    .mic-button:hover {
        transform: scale(1.05);
        box-shadow: 0 6px 20px rgba(255, 107, 53, 0.6);
    }
    
    /* Voice Status */
    .voice-status {
        background: rgba(74, 144, 226, 0.15);
        color: #4A90E2;
        padding: 0.8rem 1.2rem;
        border-radius: 10px;
        margin: 1rem 0;
        border: 1px solid rgba(74, 144, 226, 0.3);
        text-align: center;
        font-weight: 500;
    }
    
    .voice-status.recording {
        background: rgba(231, 76, 60, 0.15);
        color: #E74C3C;
        border-color: rgba(231, 76, 60, 0.3);
    }
    
    .voice-status.success {
        background: rgba(46, 204, 113, 0.15);
        color: #2ECC71;
        border-color: rgba(46, 204, 113, 0.3);
    }
    
    .voice-status.error {
        background: rgba(231, 76, 60, 0.15);
        color: #E74C3C;
        border-color: rgba(231, 76, 60, 0.3);
    }
    
    /* Settings Section */
    .settings-section {
        background: rgba(255, 255, 255, 0.05);
        padding: 1rem;
        border-radius: 15px;
        margin-top: 2rem;
        border: 1px solid rgba(255, 107, 53, 0.2);
    }
    
    .stCheckbox > label {
        color: #FFD700 !important;
        font-weight: 500 !important;
    }
    
    /* Button Styling */
    .stButton > button {
        background: linear-gradient(135deg, #FF6B35 0%, #F7931E 100%) !important;
        color: white !important;
        border: 2px solid #FFD700 !important;
        border-radius: 12px !important;
        padding: 0.6rem 1.5rem !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(255, 107, 53, 0.3) !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(255, 107, 53, 0.5) !important;
        border-color: #FFFF00 !important;
    }
    
    /* Success/Error Messages */
    .stAlert {
        background: rgba(74, 144, 226, 0.1) !important;
        color: #4A90E2 !important;
        border: 1px solid rgba(74, 144, 226, 0.3) !important;
        border-radius: 10px !important;
    }
    
    .stSuccess {
        background: rgba(46, 204, 113, 0.1) !important;
        color: #2ECC71 !important;
        border: 1px solid rgba(46, 204, 113, 0.3) !important;
    }
    
    .stError {
        background: rgba(231, 76, 60, 0.1) !important;
        color: #E74C3C !important;
        border: 1px solid rgba(231, 76, 60, 0.3) !important;
    }
    
    .stWarning {
        background: rgba(241, 196, 15, 0.1) !important;
        color: #F39C12 !important;
        border: 1px solid rgba(241, 196, 15, 0.3) !important;
    }
    
    /* Footer */
    .footer {
        margin-top: 3rem;
        padding: 2rem;
        text-align: center;
        color: rgba(255, 255, 255, 0.6);
        border-top: 1px solid rgba(255, 107, 53, 0.2);
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Responsive adjustments */
    @media (max-width: 768px) {
        .header-title {
            font-size: 2rem;
        }
        .ai-message, .user-message {
            max-width: 95%;
        }
        .input-section {
            padding: 1rem;
        }
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize all session state variables"""
    if 'interviewer' not in st.session_state:
        st.session_state.interviewer = None
    if 'speech_handler' not in st.session_state:
        st.session_state.speech_handler = SpeechHandler()
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'interview_state' not in st.session_state:
        st.session_state.interview_state = 'not_started'
    if 'user_input' not in st.session_state:
        st.session_state.user_input = ""
    if 'voice_mode' not in st.session_state:
        st.session_state.voice_mode = False
    if 'message_count' not in st.session_state:
        st.session_state.message_count = 0
    if 'recording_state' not in st.session_state:
        st.session_state.recording_state = 'idle'

def display_header():
    """Display the enhanced header"""
    st.markdown("""
    <div class="header-container">
        <h1 class="header-title">🥷 ExcelNinja</h1>
        <p class="header-subtitle">AI-Powered Excel Mock Interviews</p>
    </div>
    """, unsafe_allow_html=True)

def display_chat_message(message, is_user=False):
    """Display a chat message with proper styling"""
    # Escape any HTML in message to prevent XSS
    message = message.replace('<', '&lt;').replace('>', '&gt;')
    
    if is_user:
        st.markdown(f'<div class="user-message">{message}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="ai-message">{message}</div>', unsafe_allow_html=True)

def display_typing_indicator():
    """Show typing indicator"""
    return st.empty()

def show_typing():
    """Display typing indicator"""
    st.markdown('<div class="typing-indicator">🥷 AI Interviewer is thinking...</div>', unsafe_allow_html=True)

def handle_voice_input():
    """Enhanced voice input handling"""
    col1, col2 = st.columns([1, 6])
    
    with col1:
        if st.button("🎤", key=f"mic_{st.session_state.message_count}", help="Click to record voice input"):
            st.session_state.recording_state = 'recording'
            st.rerun()
    
    if st.session_state.recording_state == 'recording':
        with st.spinner("🎙️ Recording... Speak now!"):
            try:
                # Show recording status
                st.markdown('<div class="voice-status recording">🔴 Recording in progress... Please speak clearly!</div>', unsafe_allow_html=True)
                
                voice_text = st.session_state.speech_handler.get_voice_input(key=f"voice_{st.session_state.message_count}")
                
                if voice_text and voice_text.strip():
                    st.session_state.user_input = voice_text
                    st.session_state.recording_state = 'success'
                    st.markdown(f'<div class="voice-status success">✅ Voice captured: "{voice_text}"</div>', unsafe_allow_html=True)
                    return voice_text
                else:
                    st.session_state.recording_state = 'error'
                    st.markdown('<div class="voice-status error">❌ No voice detected. Please try again or type your response.</div>', unsafe_allow_html=True)
                    
            except Exception as e:
                st.session_state.recording_state = 'error'
                st.markdown(f'<div class="voice-status error">❌ Voice input error: {str(e)}</div>', unsafe_allow_html=True)
    
    return None

def process_user_input(user_input):
    """Process user input and get AI response"""
    if not user_input.strip():
        return
    
    # Add user message to chat
    st.session_state.chat_history.append(("user", user_input))
    st.session_state.message_count += 1
    
    # Show typing indicator
    typing_placeholder = st.empty()
    with typing_placeholder:
        show_typing()
    
    try:
        # Process with AI interviewer
        ai_response = st.session_state.interviewer.process_user_input(user_input)
        
        # Clear typing indicator
        typing_placeholder.empty()
        
        # Add AI response to chat
        st.session_state.chat_history.append(("ai", ai_response))
        
        # Speak AI response if voice mode is enabled
        if st.session_state.voice_mode:
            st.session_state.speech_handler.speak(ai_response)
        
        # Update interview state
        st.session_state.interview_state = st.session_state.interviewer.get_current_state()
        
        # Clear input and reset recording state
        st.session_state.user_input = ""
        st.session_state.recording_state = 'idle'
        
    except Exception as e:
        typing_placeholder.empty()
        st.error(f"Error processing response: {e}")

def main():
    """Main application function"""
    initialize_session_state()
    
    # Display header
    display_header()
    
    # Main chat container
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)
    
    # Initialize interviewer if not done
    if st.session_state.interviewer is None:
        try:
            st.session_state.interviewer = AIExcelInterviewer()
            # Start with greeting
            greeting = st.session_state.interviewer.start_interview()
            st.session_state.chat_history.append(("ai", greeting))
            st.session_state.interview_state = 'collecting_info'
        except Exception as e:
            st.error(f"🚨 Failed to initialize AI interviewer: {e}")
            st.error("Please check your Gemini API key in the .env file")
            return
    
    # Display interview progress if interviewing
    if st.session_state.interview_state in ['interviewing', 'completed']:
        try:
            progress = st.session_state.interviewer.get_progress()
            st.markdown(f"""
            <div class="interview-progress">
                <strong>📊 Interview Progress:</strong> {progress['current']}/{progress['total']} questions completed | 
                <strong>🎯 Current Score:</strong> {progress['avg_score']:.1f}/10
            </div>
            """, unsafe_allow_html=True)
        except:
            pass
    
    # Display chat history
    for sender, message in st.session_state.chat_history:
        display_chat_message(message, is_user=(sender == "user"))
    
    # Input section
    if st.session_state.interview_state != 'completed':
        st.markdown('<div class="input-section">', unsafe_allow_html=True)
        
        # Text input
        user_input = st.text_input(
            "💬 Your response:",
            value=st.session_state.user_input,
            placeholder="Type your answer here and press Enter...",
            key=f"text_input_{st.session_state.message_count}",
            help="Press Enter to send your response or use the microphone button for voice input"
        )
        
        # Voice input section
        voice_text = handle_voice_input()
        
        # Process input when changed
        if user_input and user_input != st.session_state.user_input:
            process_user_input(user_input)
            st.rerun()
        elif voice_text:
            process_user_input(voice_text)
            st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Settings section
    st.markdown('<div class="settings-section">', unsafe_allow_html=True)
    st.session_state.voice_mode = st.checkbox(
        "🔊 Enable AI voice responses", 
        value=st.session_state.voice_mode,
        help="AI will read responses aloud using text-to-speech"
    )
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Interview completion section
    if st.session_state.interview_state == 'completed':
        st.success("🎉 Interview completed! Excellent work!")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📊 View Final Report", type="primary", use_container_width=True):
                try:
                    report = st.session_state.interviewer.generate_final_report()
                    st.markdown("## 📋 Final Interview Report")
                    st.markdown(report)
                except Exception as e:
                    st.error(f"Error generating report: {e}")
        
        with col2:
            if st.button("📥 Download PDF Report", use_container_width=True):
                try:
                    from ai_interviewer.report_generator import InterviewReportGenerator
                    generator = InterviewReportGenerator()
                    candidate_info = st.session_state.interviewer.candidate_info
                    interview_data = st.session_state.interviewer.user_answers
                    scores = st.session_state.interviewer.scores
                    ai_assessment = st.session_state.interviewer._generate_final_assessment(
                        (sum(scores) / (len(scores) * 10) * 100) if scores else 0
                    )
                    pdf_bytes = generator.generate_comprehensive_report(
                        candidate_info, interview_data, scores, ai_assessment
                    )
                    st.download_button(
                        label="📄 Download PDF",
                        data=pdf_bytes,
                        file_name="excel_interview_report.pdf",
                        mime="application/pdf"
                    )
                except Exception as e:
                    st.error(f"Error generating PDF: {e}")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Footer
    st.markdown('<div class="footer">Powered by ExcelNinja</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    main()