"""
JARVIS AI - Enhanced Voice Module
Better TTS with multiple engine options
"""
import asyncio
from pathlib import Path
import tempfile

import pyttsx3
from config.config import config
from utils.logger import logger

class VoiceModule:
    """
    Enhanced voice module with multiple TTS options
    """
    
    def __init__(self):
        """Initialize voice module"""
        self.tts_enabled = config.TTS_ENABLED
        self.stt_enabled = config.STT_ENABLED
        self.edge_voice = config.EDGE_TTS_VOICE
        self._ambient_calibrated = False
        
        # Try to use edge-tts for better quality
        self.use_edge_tts = True
        try:
            import edge_tts
            self.edge_tts = edge_tts
            logger.info("Using Edge TTS (high quality)")
        except ImportError:
            self.use_edge_tts = False
            logger.info("Edge TTS not available, using pyttsx3")
        
        # Initialize pyttsx3 as fallback
        if not self.use_edge_tts:
            self.engine = pyttsx3.init()
            self._configure_pyttsx3()
        
        # Speech recognition
        if self.stt_enabled:
            self._init_speech_recognition()
        
        logger.info("Voice Module initialized")
    
    def _configure_pyttsx3(self):
        """Configure pyttsx3 for better voice"""
        # Get available voices
        voices = self.engine.getProperty('voices')
        
        # Try to find a better voice (prefer Zira, David, or Mark)
        preferred_voices = ['zira', 'david', 'mark', 'hazel']
        
        for pref in preferred_voices:
            for voice in voices:
                if pref in voice.name.lower():
                    self.engine.setProperty('voice', voice.id)
                    logger.info(f"Using voice: {voice.name}")
                    break
        
        # Configure speech rate (slower = more natural)
        self.engine.setProperty('rate', config.VOICE_RATE)
        
        # Configure volume
        self.engine.setProperty('volume', 1.0)
    
    def _init_speech_recognition(self):
        """Initialize speech recognition"""
        try:
            import speech_recognition as sr
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            self.recognizer.pause_threshold = config.VOICE_END_SILENCE_SECONDS
            self.recognizer.non_speaking_duration = min(1.0, config.VOICE_END_SILENCE_SECONDS / 2)
            self.recognizer.dynamic_energy_threshold = True
            self.recognizer.operation_timeout = max(3, config.VOICE_LISTEN_TIMEOUT + config.VOICE_PHRASE_TIME_LIMIT)
            logger.info("Speech recognition initialized")
        except Exception as e:
            logger.error(f"Failed to initialize speech recognition: {e}")
            self.stt_enabled = False
    
    def speak(self, text: str):
        """
        Speak text using best available TTS
        
        Args:
            text: Text to speak
        """
        if not self.tts_enabled:
            return
        
        try:
            if self.use_edge_tts:
                self._speak_edge_tts(text)
            else:
                self._speak_pyttsx3(text)
        except Exception as e:
            logger.error(f"Speech error: {e}")
            # Fallback to pyttsx3
            if self.use_edge_tts:
                self._speak_pyttsx3(text)
    
    def _speak_edge_tts(self, text: str):
        """Speak using Edge TTS (high quality)"""
        async def _async_speak():
            # Create communicate object
            communicate = self.edge_tts.Communicate(text, self.edge_voice)
            
            # Save to temp file and play
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
                temp_file = fp.name
            
            await communicate.save(temp_file)
            
            return temp_file
        
        # Run async function
        temp_file = None
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            temp_file = loop.run_until_complete(_async_speak())
            loop.close()
            
            # Play the audio (this will wait until playback completes)
            self._play_audio(temp_file)
            
            # Small delay before cleanup
            import time
            time.sleep(0.3)
            
        except Exception as e:
            logger.error(f"Edge TTS error: {e}")
            raise
        finally:
            # Cleanup temp file
            if temp_file:
                try:
                    Path(temp_file).unlink(missing_ok=True)
                except Exception as e:
                    logger.debug(f"Could not delete temp file: {e}")
    
    def _play_audio(self, file_path: str):
        """Play audio file using pygame or system player"""
        # Try pygame first if available
        try:
            import pygame
            import time
            
            # Initialize pygame mixer if not already
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            
            # Stop any currently playing audio
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.stop()
            
            # Load and play audio
            pygame.mixer.music.load(file_path)
            pygame.mixer.music.play()
            
            # Wait for audio to finish
            while pygame.mixer.music.get_busy():
                time.sleep(0.1)
            
            # Small delay to ensure playback completes
            time.sleep(0.2)
            
        except ImportError:
            logger.debug("Pygame not available, using system player")
            # Fallback to system player if pygame not installed
            self._play_audio_system(file_path)
        except Exception as e:
            logger.error(f"Pygame audio error: {e}")
            # Fallback to system player if pygame fails
            self._play_audio_system(file_path)
    
    def _play_audio_system(self, file_path: str):
        """Fallback: Play audio using system player"""
        import platform
        import os
        import time
        
        system = platform.system()
        
        try:
            if system == "Windows":
                # Use winsound or Windows Media Player for MP3 playback
                import subprocess
                
                # Convert forward slashes to backslashes for Windows
                win_path = file_path.replace('/', '\\')
                
                # Use Windows Media Player command line
                subprocess.run([
                    'powershell', '-c',
                    f'Add-Type -AssemblyName presentationCore; ' +
                    f'$player = New-Object System.Windows.Media.MediaPlayer; ' +
                    f'$player.open([uri]"{win_path}"); ' +
                    f'$player.Play(); ' +
                    f'Start-Sleep -Seconds 1; ' +
                    f'while ($player.NaturalDuration.TimeSpan.TotalSeconds -eq 0) {{ Start-Sleep -Milliseconds 100 }}; ' +
                    f'Start-Sleep -Seconds $player.NaturalDuration.TimeSpan.TotalSeconds'
                ], check=True, capture_output=True, timeout=30)
                
            elif system == "Darwin":  # macOS
                os.system(f'afplay "{file_path}"')
            else:  # Linux
                os.system(f'mpg123 "{file_path}"')
                
            # Small delay after playback
            time.sleep(0.2)
            
        except Exception as e:
            logger.error(f"System audio playback failed: {e}")
    
    def _speak_pyttsx3(self, text: str):
        """Speak using pyttsx3"""
        self.engine.say(text)
        self.engine.runAndWait()
    
    def listen(self, timeout: int = 5) -> str:
        """
        Listen for voice input
        
        Args:
            timeout: Listening timeout in seconds
            
        Returns:
            Recognized text or None
        """
        if not self.stt_enabled:
            logger.warning("Speech recognition not enabled")
            return None
        
        try:
            import speech_recognition as sr
            
            # Create a fresh microphone instance for each listen call
            # This prevents "already inside context manager" errors
            with sr.Microphone() as source:
                logger.info("Listening...")
                # Calibrate once to reduce repeated latency.
                if not self._ambient_calibrated:
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.2)
                    self._ambient_calibrated = True
                
                # Listen
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=config.VOICE_PHRASE_TIME_LIMIT,
                )
            
            # Recognize
            logger.info("Recognizing...")
            text = self.recognizer.recognize_google(audio)
            logger.info(f"Recognized: {text}")
            
            return text
            
        except sr.WaitTimeoutError:
            logger.debug("Listening timeout")
            return None
        except sr.UnknownValueError:
            logger.debug("Could not understand audio")
            return None
        except Exception as e:
            logger.error(f"Listen error: {e}")
            return None
    
    def listen_for_wake_word(self) -> bool:
        """
        Listen for wake word
        
        Returns:
            True if wake word detected
        """
        text = self.listen(timeout=3)
        
        if text and config.WAKE_WORD.lower() in text.lower():
            logger.info("Wake word detected!")
            return True
        
        return False
