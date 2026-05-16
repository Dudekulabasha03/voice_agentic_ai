"""
Voice Module for JARVIS — Windows Compatible (Robust Version)
Uses pyttsx3 (SAPI5) for Text-to-Speech and SpeechRecognition for Speech-to-Text.
Improved threading support for pyttsx3.
"""

import os
import sys
import pyttsx3
import speech_recognition as sr
import threading

# ═══════════════════════════════════════════════════════════════
# Speaking Flag — prevents listening while speaking
# ═══════════════════════════════════════════════════════════════

is_speaking = False

# ═══════════════════════════════════════════════════════════════
# Text-to-Speech
# ═══════════════════════════════════════════════════════════════

def _speak_thread(text):
    """Internal thread function to handle pyttsx3 speech."""
    global is_speaking
    try:
        # Initialize a new engine instance for every speech call
        # This is more robust in threaded environments like PyQt
        temp_engine = pyttsx3.init()
        
        # Configure voice
        voices = temp_engine.getProperty('voices')
        for voice in voices:
            if "david" in voice.name.lower():
                temp_engine.setProperty('voice', voice.id)
                break
        temp_engine.setProperty('rate', 180)
        
        temp_engine.say(text)
        temp_engine.runAndWait()
        temp_engine.stop()
    except Exception as e:
        print(f"TTS Thread Error: {e}")
    finally:
        is_speaking = False

def speak(text):
    """Convert text to speech using pyttsx3."""
    global is_speaking

    # If text looks like raw JSON, simplify it
    if "{" in text and "}" in text and ("status" in text or "type" in text):
        text = "Task completed."

    print(f"JARVIS: {text}")

    is_speaking = True
    # Run TTS in a separate thread to avoid blocking the main loop
    # but we wait for it to finish if we want to ensure reply is heard
    t = threading.Thread(target=_speak_thread, args=(text,))
    t.start()
    t.join() # We join here because we want to block the loop until JARVIS finishes speaking

# ═══════════════════════════════════════════════════════════════
# Microphone Setup
# ═══════════════════════════════════════════════════════════════

def _get_microphone():
    """Get a microphone source."""
    try:
        import pyaudio  # noqa: F401
        return sr.Microphone()
    except (ImportError, OSError):
        try:
            import sounddevice  # noqa: F401
            import queue

            class SoundDeviceMic(sr.AudioSource):
                """Fallback microphone using sounddevice library."""
                def __init__(self, sample_rate=16000, chunk_size=1024):
                    self.SAMPLE_WIDTH = 2
                    self.SAMPLE_RATE = sample_rate
                    self.CHUNK = chunk_size
                    self.stream = None

                def __enter__(self):
                    self._q = queue.Queue()
                    def callback(indata, frames, time_info, status):
                        self._q.put(bytes(indata))
                    self._sd_stream = sounddevice.RawInputStream(
                        samplerate=self.SAMPLE_RATE,
                        blocksize=self.CHUNK,
                        device=None,
                        channels=1,
                        dtype='int16',
                        callback=callback
                    )
                    self._sd_stream.start()

                    class _MockStream:
                        def __init__(self, q):
                            self.q = q
                        def read(self, size):
                            return self.q.get()

                    self.stream = _MockStream(self._q)
                    return self

                def __exit__(self, exc_type, exc_val, exc_tb):
                    self._sd_stream.stop()
                    self._sd_stream.close()
                    self.stream = None

            return SoundDeviceMic()
        except ImportError:
            return None

# ═══════════════════════════════════════════════════════════════
# Speech-to-Text
# ═══════════════════════════════════════════════════════════════

def listen():
    """Listen for voice input and convert to text."""
    global is_speaking

    if is_speaking:
        return "none"

    recognizer = sr.Recognizer()
    try:
        mic = _get_microphone()
        if mic is None:
            return "none"

        with mic as source:
            print("Listening...")
            # More robust thresholds
            recognizer.pause_threshold = 1.0  # Allow longer pauses
            recognizer.non_speaking_duration = 0.5
            recognizer.phrase_threshold = 0.3
            
            # Dynamic energy thresholding for noisy environments
            recognizer.energy_threshold = 300 
            recognizer.dynamic_energy_threshold = True
            recognizer.adjust_for_ambient_noise(source, duration=0.8)
            
            try:
                # Increased timeout for slower speech
                audio = recognizer.listen(source, timeout=6, phrase_time_limit=12)
                print("Recognizing...")
                query = recognizer.recognize_google(audio)
                print(f"Heard: {query}")
                return query.lower()

            except sr.WaitTimeoutError:
                return "none"
            except sr.UnknownValueError:
                return "none"
            except sr.RequestError:
                return "none"
    except Exception as e:
        print(f"Microphone Error: {e}")
        return "none"
