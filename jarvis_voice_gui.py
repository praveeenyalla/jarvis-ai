"""
JARVIS AI - Voice GUI
Popup-style interface with wake-word driven voice interaction.
"""
import re
import threading
import tkinter as tk
import time
from datetime import datetime
from pathlib import Path
from typing import Optional
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from config.config import config
from core.assistant_engine import AssistantEngine
from interface.voice_module import VoiceModule
from utils.logger import logger


class VoiceAI_GUI:
    """
    GUI for JARVIS voice + text interaction.
    """

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("J.A.R.V.I.S")
        self.root.geometry("460x700")
        self.root.minsize(420, 560)
        self.root.configure(bg="#0a0e27")
        self.root.attributes("-topmost", config.ASSISTANT_ALWAYS_ON_TOP)

        self.engine = AssistantEngine()
        self.voice = VoiceModule()

        self.wake_word = config.WAKE_WORD.lower().strip()
        self.wake_word_required = config.WAKE_WORD_REQUIRED
        self.wake_session_seconds = max(0, config.WAKE_SESSION_SECONDS)
        self.listen_timeout = max(2, config.VOICE_LISTEN_TIMEOUT)
        self.response_deadline = max(1, config.RESPONSE_DEADLINE_SECONDS)
        self.voice_only_mode = config.VOICE_ONLY_MODE
        self.owner_unlock_command = config.OWNER_UNLOCK_COMMAND.strip() or "authenticate"
        self.processing_lock = threading.Lock()
        self.wake_session_until = 0.0
        self.last_auth_prompt_at = 0.0
        self.is_speaking = False
        self.last_spoken_norm = ""
        self.last_response_text = ""
        self.last_response_at = 0.0

        self.is_listening = False

        self.setup_ui()

        if self.engine.owner_mode_enabled and not self.engine.owner_authenticated:
            startup = (
                "Assistant locked for owner-only mode. "
                f"Use '{self.owner_unlock_command} <passcode>' to unlock."
            )
        else:
            if self.voice_only_mode:
                startup = f"Voice-only mode active. Say '{config.WAKE_WORD}' to begin."
            else:
                startup = (
                    f"Ready. Say '{config.WAKE_WORD}' to activate voice commands "
                    "or type your request below."
                )
        self._add_message_ui("JARVIS", startup)

        if (config.AUTO_LISTEN_ON_START or self.voice_only_mode) and self.voice.stt_enabled:
            self.root.after(700, self.start_listening)

        logger.info("Voice AI GUI initialized")

    def setup_ui(self):
        """Build user interface"""
        header_frame = tk.Frame(self.root, bg="#1a1f3a", height=74)
        header_frame.pack(fill=tk.X, pady=(0, 8))
        header_frame.pack_propagate(False)

        title = tk.Label(
            header_frame,
            text="J.A.R.V.I.S",
            font=("Arial", 24, "bold"),
            fg="#00d4ff",
            bg="#1a1f3a",
        )
        title.pack(pady=(8, 0))

        subtitle = tk.Label(
            header_frame,
            text="Voice Assistant",
            font=("Arial", 11),
            fg="#7a8bb5",
            bg="#1a1f3a",
        )
        subtitle.pack()

        self.status_label = tk.Label(
            self.root,
            text="* READY",
            font=("Arial", 12, "bold"),
            fg="#00ff00",
            bg="#0a0e27",
        )
        self.status_label.pack(pady=(6, 8))

        conv_frame = tk.Frame(self.root, bg="#0a0e27")
        conv_frame.pack(fill=tk.BOTH, expand=True, padx=14, pady=8)

        self.conversation = tk.Text(
            conv_frame,
            wrap=tk.WORD,
            font=("Consolas", 10),
            bg="#1a1f3a",
            fg="#ffffff",
            insertbackground="#00d4ff",
            relief=tk.FLAT,
            padx=12,
            pady=12,
        )
        scroll = tk.Scrollbar(conv_frame, command=self.conversation.yview)
        self.conversation.configure(yscrollcommand=scroll.set)
        self.conversation.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.conversation.tag_config("user", foreground="#00ff88", font=("Consolas", 10, "bold"))
        self.conversation.tag_config("jarvis", foreground="#00d4ff", font=("Consolas", 10, "bold"))
        self.conversation.tag_config("time", foreground="#7a8bb5", font=("Consolas", 9))

        if not self.voice_only_mode:
            input_frame = tk.Frame(self.root, bg="#0a0e27")
            input_frame.pack(fill=tk.X, padx=14, pady=(0, 8))

            self.text_input = tk.Entry(
                input_frame,
                font=("Arial", 11),
                bg="#1a1f3a",
                fg="#ffffff",
                insertbackground="#00d4ff",
                relief=tk.FLAT,
                bd=8,
            )
            self.text_input.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
            self.text_input.bind("<Return>", lambda _: self.send_text_message())

            send_btn = tk.Button(
                input_frame,
                text="SEND",
                font=("Arial", 10, "bold"),
                bg="#00d4ff",
                fg="#0a0e27",
                relief=tk.FLAT,
                padx=12,
                pady=8,
                cursor="hand2",
                command=self.send_text_message,
            )
            send_btn.pack(side=tk.LEFT)
        else:
            voice_only_label = tk.Label(
                self.root,
                text="VOICE-ONLY MODE (typing disabled)",
                font=("Arial", 10, "bold"),
                fg="#00d4ff",
                bg="#0a0e27",
            )
            voice_only_label.pack(pady=(0, 8))

        control_frame = tk.Frame(self.root, bg="#0a0e27")
        control_frame.pack(fill=tk.X, padx=14, pady=(0, 12))

        self.listen_btn = tk.Button(
            control_frame,
            text="START LISTENING",
            font=("Arial", 10, "bold"),
            bg="#00ff88",
            fg="#0a0e27",
            relief=tk.FLAT,
            padx=14,
            pady=8,
            cursor="hand2",
            command=self.toggle_listening,
        )
        self.listen_btn.pack(side=tk.LEFT, padx=4)

        status_btn = tk.Button(
            control_frame,
            text="STATUS",
            font=("Arial", 10, "bold"),
            bg="#7a8bb5",
            fg="#0a0e27",
            relief=tk.FLAT,
            padx=14,
            pady=8,
            cursor="hand2",
            command=self.show_status,
        )
        status_btn.pack(side=tk.LEFT, padx=4)

        clear_btn = tk.Button(
            control_frame,
            text="CLEAR",
            font=("Arial", 10, "bold"),
            bg="#ff6b6b",
            fg="#ffffff",
            relief=tk.FLAT,
            padx=14,
            pady=8,
            cursor="hand2",
            command=self.clear_conversation,
        )
        clear_btn.pack(side=tk.RIGHT, padx=4)

    def _add_message_ui(self, sender: str, message: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.conversation.insert(tk.END, f"[{timestamp}] ", "time")

        if sender.startswith("You"):
            self.conversation.insert(tk.END, f"{sender}: ", "user")
        else:
            self.conversation.insert(tk.END, f"{sender}: ", "jarvis")

        self.conversation.insert(tk.END, f"{message}\n\n")
        self.conversation.see(tk.END)

    def add_message(self, sender: str, message: str):
        self.root.after(0, self._add_message_ui, sender, message)

    def set_status(self, status: str, color: str):
        self.root.after(0, lambda: self.status_label.config(text=f"* {status}", fg=color))

    def send_text_message(self):
        if self.voice_only_mode:
            self._add_message_ui("SYSTEM", "Typing is disabled in voice-only mode.")
            return

        message = self.text_input.get().strip()
        if not message:
            return

        self.text_input.delete(0, tk.END)
        user_display = self._safe_user_display_text(message)
        if user_display is not None:
            self._add_message_ui("You", user_display)
        threading.Thread(target=self.process_message, args=(message, "text"), daemon=True).start()

    def process_message(self, message: str, source: str = "voice"):
        if not self.processing_lock.acquire(blocking=False):
            if source != "voice":
                self.add_message("SYSTEM", "I am still processing your previous request.")
            return

        try:
            self.set_status("PROCESSING", "#ffaa00")
            result = {"response": None, "error": None}

            def _worker():
                try:
                    result["response"] = self.engine.process(message)
                except Exception as error:
                    result["error"] = error

            worker = threading.Thread(target=_worker, daemon=True)
            worker.start()
            worker.join(timeout=self.response_deadline)

            if worker.is_alive():
                quick_ack = "I heard you. Working on it now."
                self.add_message("JARVIS", quick_ack)
                self.set_status("SPEAKING", "#00d4ff")
                self.voice.speak(quick_ack)
                self.set_status("PROCESSING", "#ffaa00")
                worker.join()

            if result["error"] is not None:
                raise result["error"]

            response = result["response"] or "I am not sure how to answer that yet."

            if response.lower().startswith("owner verification required"):
                now = time.time()
                if now - self.last_auth_prompt_at > 25:
                    self.add_message("SYSTEM", "Owner authentication required.")
                    self.last_auth_prompt_at = now
                self.set_status("LOCKED", "#ff9900")
                return

            safe_response = self._sanitize_assistant_response(response)
            if self._is_redundant_response(safe_response):
                self.set_status("READY", "#00ff00")
                return
            self.add_message("JARVIS", safe_response)

            self.set_status("SPEAKING", "#00d4ff")
            self.is_speaking = True
            self.last_spoken_norm = self._normalize_text_for_compare(safe_response)
            self.last_response_text = safe_response
            self.last_response_at = time.time()
            self.voice.speak(safe_response)
            self.is_speaking = False
            self.set_status("READY", "#00ff00")
        except Exception as error:
            logger.error(f"Error processing message: {error}")
            self.add_message("SYSTEM", f"Error: {error}")
            self.set_status("ERROR", "#ff0000")
        finally:
            self.is_speaking = False
            self.processing_lock.release()

    def toggle_listening(self):
        if self.is_listening:
            self.stop_listening()
        else:
            self.start_listening()

    def start_listening(self):
        if self.is_listening:
            return

        if not self.voice.stt_enabled:
            self._add_message_ui(
                "SYSTEM",
                "Speech recognition is disabled. Set STT_ENABLED=true in .env and install microphone dependencies.",
            )
            return

        self.is_listening = True
        self.listen_btn.config(text="STOP LISTENING", bg="#ff6b6b")
        self.set_status("LISTENING", "#ffaa00")
        threading.Thread(target=self.listen_loop, daemon=True).start()

    def stop_listening(self):
        self.is_listening = False
        self.wake_session_until = 0.0
        self.listen_btn.config(text="START LISTENING", bg="#00ff88")
        self.set_status("READY", "#00ff00")

    def listen_loop(self):
        while self.is_listening:
            try:
                if self.is_speaking:
                    time.sleep(0.05)
                    continue
                spoken_text = self.voice.listen(timeout=self.listen_timeout)
                if not spoken_text:
                    continue
                if self._looks_like_self_echo(spoken_text):
                    continue
                self._handle_voice_input(spoken_text.strip())
            except Exception as error:
                logger.error(f"Voice listening error: {error}")
                self.add_message("SYSTEM", "Voice input error. Please try again.")

    def _handle_voice_input(self, spoken_text: str):
        if not spoken_text:
            return

        if self.wake_word_required:
            wake_command = self._extract_after_wake_word(spoken_text)
            if wake_command is None:
                if self._wake_session_active():
                    user_display = self._safe_user_display_text(spoken_text)
                    if user_display is not None:
                        self.add_message("You (voice)", user_display)
                    cleaned = self._strip_countdown_text(spoken_text)
                    threading.Thread(target=self.process_message, args=(cleaned, "voice"), daemon=True).start()
                return

            user_display = self._safe_user_display_text(spoken_text)
            if user_display is not None:
                self.add_message("You (voice)", user_display)
            self.wake_session_until = time.time() + self.wake_session_seconds

            if wake_command == "":
                ack = f"Yes, {config.USER_NAME}. I'm listening."
                self.add_message("JARVIS", ack)
                self.voice.speak(ack)
                return

            cleaned = self._strip_countdown_text(wake_command)
            threading.Thread(target=self.process_message, args=(cleaned, "voice"), daemon=True).start()
            return

        user_display = self._safe_user_display_text(spoken_text)
        if user_display is not None:
            self.add_message("You (voice)", user_display)
        cleaned = self._strip_countdown_text(spoken_text)
        threading.Thread(target=self.process_message, args=(cleaned, "voice"), daemon=True).start()

    def _extract_after_wake_word(self, text: str) -> Optional[str]:
        if not self.wake_word:
            return text

        pattern = rf"\b{re.escape(self.wake_word)}\b[\s,:-]*(.*)"
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if not match:
            return None

        command = match.group(1).strip()
        command = command.strip(" .,!?:;")
        return command

    def _mask_sensitive_text(self, text: str) -> str:
        stripped = text.strip()
        pattern = rf"^\s*(?:{re.escape(self.owner_unlock_command)}|unlock)\s+(.+)\s*$"
        if re.match(pattern, stripped, flags=re.IGNORECASE):
            return f"{self.owner_unlock_command} ********"
        return text

    def _safe_user_display_text(self, text: str) -> Optional[str]:
        """
        Hide authentication speech from chat transcript.
        """
        if self._contains_passcode(text):
            return "[owner authentication hidden]"
        return self._mask_sensitive_text(text)

    def _sanitize_assistant_response(self, text: str) -> str:
        if not text:
            return text
        if self._contains_passcode(text):
            return "Owner verified."
        return text

    def _normalize_digits_from_text(self, text: str) -> str:
        mapping = {
            "zero": "0",
            "one": "1",
            "two": "2",
            "three": "3",
            "four": "4",
            "five": "5",
            "six": "6",
            "seven": "7",
            "eight": "8",
            "nine": "9",
        }
        normalized = text.lower()
        for word, digit in mapping.items():
            normalized = re.sub(rf"\b{word}\b", digit, normalized)
        return re.sub(r"\D", "", normalized)

    def _contains_passcode(self, text: str) -> bool:
        expected = self._normalize_digits_from_text(config.OWNER_PASSCODE.strip())
        if not expected:
            return False
        provided = self._normalize_digits_from_text(text)
        if expected and expected in provided:
            return True
        if "passcode" in text.lower():
            return True
        return False

    def _normalize_text_for_compare(self, text: str) -> str:
        normalized = re.sub(r"[^a-zA-Z0-9\s]", " ", text.lower())
        normalized = re.sub(r"\s+", " ", normalized).strip()
        return normalized

    def _looks_like_self_echo(self, spoken_text: str) -> bool:
        spoken_norm = self._normalize_text_for_compare(spoken_text)
        if not spoken_norm:
            return False

        # Common assistant stock phrases to suppress if picked up from speakers.
        stock_phrases = {
            "hello sir at your service",
            "good day sir how may i assist you today",
            "i understand sir",
            "noted",
            "owner verified",
            "yes sir i am listening",
        }
        if spoken_norm in stock_phrases:
            return True

        if self.last_spoken_norm:
            if spoken_norm in self.last_spoken_norm or self.last_spoken_norm in spoken_norm:
                return True

        # If it is very close to the last response and immediately after TTS, ignore it.
        if self.last_response_text and (time.time() - self.last_response_at) < 4:
            last_norm = self._normalize_text_for_compare(self.last_response_text)
            if last_norm and (spoken_norm in last_norm or last_norm in spoken_norm):
                return True

        return False

    def _is_redundant_response(self, response: str) -> bool:
        if not self.last_response_text:
            return False
        if (time.time() - self.last_response_at) > 5:
            return False

        prev = self._normalize_text_for_compare(self.last_response_text)
        current = self._normalize_text_for_compare(response)
        if not prev or not current:
            return False
        return prev == current

    def _strip_countdown_text(self, text: str) -> str:
        """
        Remove common countdown phrases so intent parsing stays clean.
        """
        cleaned = re.sub(
            r"\b(countdown begins|countdown start)\b.*$",
            "",
            text,
            flags=re.IGNORECASE,
        )
        cleaned = re.sub(
            r"\b(?:five|4|four|3|three|2|two|1|one|5)\b[\s,.-]*"
            r"\b(?:four|4)\b[\s,.-]*"
            r"\b(?:three|3)\b[\s,.-]*"
            r"\b(?:two|2)\b[\s,.-]*"
            r"\b(?:one|1)\b",
            "",
            cleaned,
            flags=re.IGNORECASE,
        )
        return cleaned.strip(" ,.!?") or text

    def _wake_session_active(self) -> bool:
        if not self.wake_word_required:
            return True
        if self.wake_session_seconds <= 0:
            return False
        return time.time() <= self.wake_session_until

    def show_status(self):
        threading.Thread(target=self.process_message, args=("status", "system"), daemon=True).start()

    def clear_conversation(self):
        self.conversation.delete(1.0, tk.END)
        self._add_message_ui("SYSTEM", "Conversation cleared")

    def run(self):
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            pass
        finally:
            self.engine.close()
            logger.info("Voice AI GUI closed")


def main():
    logger.info("Starting JARVIS Voice AI GUI...")
    app = VoiceAI_GUI()
    app.run()


if __name__ == "__main__":
    main()
