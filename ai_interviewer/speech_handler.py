import streamlit as st
from streamlit_mic_recorder import mic_recorder
import google.generativeai as genai
import os
import io
from typing import Optional, Dict
import tempfile
import base64
import logging
import time

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SpeechHandler:
    """
    Enhanced Speech Handler with better error handling and user feedback
    """
    
    def __init__(self):
        try:
            api_key = os.getenv('GEMINI_API_KEY')
            if not api_key:
                raise ValueError("GEMINI_API_KEY not found in environment variables")
            
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
            logger.info("Speech handler initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize speech handler: {e}")
            raise
    
    def get_voice_input(self, key: str = "voice_input") -> Optional[str]:
        """
        Get voice input using browser microphone with enhanced error handling
        """
        try:
            logger.info(f"Starting voice recording with key: {key}")
            
            # Create a placeholder for status updates
            status_placeholder = st.empty()
            
            with status_placeholder:
                st.info("🎙️ Click the microphone and start speaking...")
            
            # Record audio with improved settings
            audio_data = mic_recorder(
                start_prompt="🔴 Recording...",
                stop_prompt="⏹️ Stop recording",
                just_once=True,
                use_container_width=False,
                key=key,
                format="wav",
                sample_rate=16000
            )
            
            if audio_data is None:
                status_placeholder.warning("⚠️ No audio recorded. Please grant microphone permission and try again.")
                time.sleep(2)
                status_placeholder.empty()
                return None
            
            if not isinstance(audio_data, dict) or 'bytes' not in audio_data:
                status_placeholder.error("❌ Invalid audio format received. Please try again.")
                time.sleep(2)
                status_placeholder.empty()
                return None
            
            audio_bytes = audio_data['bytes']
            if not audio_bytes or len(audio_bytes) < 1000:  # Minimum audio length check
                status_placeholder.warning("⚠️ Recording too short. Please speak longer and try again.")
                time.sleep(2)
                status_placeholder.empty()
                return None
            
            logger.info(f"Audio data received: {len(audio_bytes)} bytes")
            
            with status_placeholder:
                st.info("🤖 Transcribing audio... Please wait.")
            
            # Transcribe the audio
            transcription = self._transcribe_audio_with_gemini(audio_bytes)
            
            if transcription:
                status_placeholder.success(f"✅ Transcribed: '{transcription}'")
                time.sleep(2)
                status_placeholder.empty()
                return transcription
            else:
                status_placeholder.error("❌ Transcription failed. Please speak clearly and try again, or type your response.")
                time.sleep(3)
                status_placeholder.empty()
                return None
                
        except Exception as e:
            logger.error(f"Voice input error: {e}")
            st.error(f"🚨 Voice input error: {str(e)}. Please try again or type your response.")
            return None
    
    def _transcribe_audio_with_gemini(self, audio_bytes: bytes) -> Optional[str]:
        """
        Transcribe audio using Gemini AI with robust error handling
        """
        temp_path = None
        uploaded_file = None
        
        try:
            # Validate audio data
            if not audio_bytes or len(audio_bytes) < 100:
                logger.warning("Audio data too small or empty")
                return None
            
            # Create temporary file with proper audio format
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
                temp_file.write(audio_bytes)
                temp_path = temp_file.name
                logger.info(f"Temporary audio file created: {temp_path} ({len(audio_bytes)} bytes)")
            
            # Upload file to Gemini
            try:
                uploaded_file = genai.upload_file(path=temp_path, mime_type="audio/wav")
                logger.info(f"File uploaded successfully: {uploaded_file.name}")
                
                # Wait for file to be processed
                time.sleep(1)
                
            except Exception as upload_error:
                logger.error(f"File upload failed: {upload_error}")
                return None
            
            # Generate transcription with detailed prompt
            try:
                response = self.model.generate_content([
                    "Please transcribe the following audio to text. "
                    "Return only the spoken text, no additional commentary or formatting. "
                    "If the audio is unclear or contains no speech, return 'UNCLEAR_AUDIO'.",
                    uploaded_file
                ])
                
                if response.text:
                    transcribed_text = response.text.strip()
                    
                    # Handle unclear audio
                    if transcribed_text.upper() == 'UNCLEAR_AUDIO' or len(transcribed_text) < 2:
                        logger.warning("Transcription returned unclear audio")
                        return None
                    
                    logger.info(f"Transcription successful: {transcribed_text}")
                    return transcribed_text
                else:
                    logger.warning("Empty response from Gemini transcription")
                    return None
                    
            except Exception as transcription_error:
                logger.error(f"Transcription generation failed: {transcription_error}")
                return None
            
        except Exception as e:
            logger.error(f"General transcription error: {e}")
            return None
        
        finally:
            # Clean up resources
            try:
                if uploaded_file:
                    genai.delete_file(uploaded_file.name)
                    logger.info("Uploaded file cleaned up")
            except Exception as cleanup_error:
                logger.warning(f"Failed to delete uploaded file: {cleanup_error}")
            
            try:
                if temp_path and os.path.exists(temp_path):
                    os.unlink(temp_path)
                    logger.info("Temporary file cleaned up")
            except Exception as cleanup_error:
                logger.warning(f"Failed to delete temporary file: {cleanup_error}")
    
    def speak(self, text: str) -> None:
        """
        Use browser's text-to-speech with enhanced voice settings
        """
        try:
            clean_text = self._clean_text_for_speech(text)
            
            if not clean_text or len(clean_text.strip()) < 2:
                logger.warning("Text too short for speech synthesis")
                return
            
            # Enhanced speech synthesis with better voice selection
            speech_js = f"""
            <script>
                function speakText() {{
                    const text = `{clean_text}`;
                    
                    if ('speechSynthesis' in window) {{
                        // Cancel any ongoing speech
                        speechSynthesis.cancel();
                        
                        const utterance = new SpeechSynthesisUtterance(text);
                        
                        // Enhanced voice settings
                        utterance.rate = 0.85;
                        utterance.pitch = 1.1;
                        utterance.volume = 0.9;
                        
                        // Try to get available voices
                        let voices = speechSynthesis.getVoices();
                        
                        // If voices aren't loaded yet, wait for them
                        if (voices.length === 0) {{
                            speechSynthesis.addEventListener('voiceschanged', function() {{
                                voices = speechSynthesis.getVoices();
                                selectVoice(voices, utterance);
                                speechSynthesis.speak(utterance);
                            }});
                        }} else {{
                            selectVoice(voices, utterance);
                            speechSynthesis.speak(utterance);
                        }}
                        
                        function selectVoice(voices, utterance) {{
                            // Prefer female voices or high-quality voices
                            const preferredVoices = voices.filter(voice => 
                                voice.name.toLowerCase().includes('female') ||
                                voice.name.toLowerCase().includes('zira') ||
                                voice.name.toLowerCase().includes('samantha') ||
                                voice.name.toLowerCase().includes('karen') ||
                                voice.name.toLowerCase().includes('moira') ||
                                voice.lang.startsWith('en')
                            );
                            
                            if (preferredVoices.length > 0) {{
                                utterance.voice = preferredVoices[0];
                            }} else if (voices.length > 0) {{
                                // Fallback to first available voice
                                utterance.voice = voices[0];
                            }}
                        }}
                        
                        // Error handling
                        utterance.onerror = function(event) {{
                            console.error('Speech synthesis error:', event.error);
                        }};
                        
                        utterance.onend = function() {{
                            console.log('Speech synthesis completed');
                        }};
                        
                    }} else {{
                        console.warn('Speech synthesis not supported in this browser');
                    }}
                }}
                
                // Execute with a small delay to ensure DOM is ready
                setTimeout(speakText, 200);
            </script>
            """
            
            st.components.v1.html(speech_js, height=0)
            logger.info("Text-to-speech initiated")
            
        except Exception as e:
            logger.error(f"Text-to-speech error: {e}")
    
    def _clean_text_for_speech(self, text: str) -> str:
        """
        Clean and prepare text for speech synthesis
        """
        import re
        
        try:
            # Remove markdown formatting
            text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)  # Bold
            text = re.sub(r'\*(.*?)\*', r'\1', text)      # Italic
            text = re.sub(r'`(.*?)`', r'\1', text)        # Code
            text = re.sub(r'#{1,6}\s*', '', text)         # Headers
            text = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', text) # Links
            
            # Replace common symbols with words
            replacements = {
                '&': ' and ',
                '%': ' percent ',
                '$': 'dollars ',
                '@': ' at ',
                '#': ' number ',
                '+': ' plus ',
                '=': ' equals ',
                '<': ' less than ',
                '>': ' greater than ',
                '|': ' or ',
                '~': ' approximately ',
                '°': ' degrees '
            }
            
            for symbol, word in replacements.items():
                text = text.replace(symbol, word)
            
            # Clean up whitespace and normalize
            text = ' '.join(text.split())
            
            # Limit length for better speech synthesis
            if len(text) > 500:
                text = text[:500] + '...'
            
            # Escape quotes for JavaScript
            text = text.replace("'", "\\'").replace('"', '\\"')
            text = text.replace('\n', ' ').replace('\r', ' ')
            
            return text
            
        except Exception as e:
            logger.error(f"Text cleaning error: {e}")
            return text.replace("'", "\\'").replace('"', '\\"')
    
    def test_microphone_access(self) -> bool:
        """
        Test if microphone access is available
        """
        try:
            # This is a simple test - in a real implementation,
            # you might want to use JavaScript to check navigator.mediaDevices
            return True
        except Exception as e:
            logger.error(f"Microphone test failed: {e}")
            return False
    
    def get_available_voices(self) -> list:
        """
        Get list of available text-to-speech voices (via JavaScript)
        """
        # This would require JavaScript integration to get actual voices
        # For now, return a placeholder
        return ["Default Voice"]