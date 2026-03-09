"""
JARVIS AI - Unified Assistant Engine
Shared command routing, safety policy, and memory/task orchestration.
"""
import json
import re
import subprocess
import webbrowser
from datetime import datetime, timedelta
from pathlib import Path
import time
import uuid
from urllib.parse import quote_plus
from typing import Optional

from config.config import config
from core.brain import Brain
from modules.command_parser import CommandParser
from modules.task_executor import TaskExecutor
from utils.logger import logger


class AssistantEngine:
    """
    Unified assistant service used by both CLI and GUI interfaces.
    """

    def __init__(self):
        self.brain = Brain()
        self.parser = CommandParser()
        self.task_executor = TaskExecutor(self.brain.memory.database)
        self.notebook_path = config.DATA_DIR / "task_notebook.md"
        self.report_path = config.DATA_DIR / "unified_memory_report.md"
        self.notes_dir = config.DATA_DIR / "notes"
        self.notes_index_path = self.notes_dir / "notes_index.json"
        self.owner_state_path = config.DATA_DIR / "owner_auth_state.json"
        self.owner_profile_key = "owner_profile"
        self.action_history = {}
        self.session_state = {
            "active_site": None,
            "active_site_set_at": 0.0,
        }
        self.owner_mode_enabled = config.OWNER_MODE_ENABLED and bool(config.OWNER_PASSCODE.strip())
        self.owner_authenticated = not self.owner_mode_enabled
        self.owner_unlock_command = config.OWNER_UNLOCK_COMMAND.strip().lower() or "authenticate"
        if self.owner_mode_enabled:
            self.owner_authenticated = self._is_owner_auth_valid()
        self.notes_dir.mkdir(parents=True, exist_ok=True)
        self.notes_index = self._load_notes_index()
        self.active_note_id = self._find_active_note_id()
        logger.info("AssistantEngine initialized")

    def process(self, user_input: str) -> str:
        """
        Route user request to the correct subsystem and return a response.
        """
        text = user_input.strip()
        if not text:
            return "Please tell me what you need."

        if self.owner_mode_enabled and self.owner_authenticated and not self._is_owner_auth_valid():
            self.owner_authenticated = False

        auth_response = self._handle_owner_auth(text)
        if auth_response is not None:
            return auth_response

        if self.owner_mode_enabled and not self.owner_authenticated:
            if self._authenticate_from_inline_text(text):
                cleaned = self._remove_auth_noise(text)
                if cleaned:
                    text = cleaned
                else:
                    return f"Owner verified. I'm ready, {config.USER_NAME}."
            else:
                return "Owner verification required. Please provide your passcode."

        self._learn_owner_profile(text)

        blocked_reason = self._check_blocked_request(text)
        if blocked_reason:
            return blocked_reason

        note_start_topic = self._extract_note_start_request(text)
        if note_start_topic is not None:
            return self._start_note_session(note_start_topic)

        if self._is_note_stop_request(text):
            return self._stop_note_session()

        note_fetch_query = self._extract_note_fetch_request(text)
        if note_fetch_query is not None:
            return self._fetch_note(note_fetch_query)

        if self.active_note_id and self._should_capture_as_note(text):
            return self._append_to_active_note(text)

        youtube_query = self._extract_youtube_play_request(text)
        if youtube_query:
            return self._play_on_youtube(youtube_query)

        youtube_recent = self._extract_youtube_recent_video_request(text)
        if youtube_recent:
            return self._play_recent_youtube_video(youtube_recent)

        gmail_account = self._extract_gmail_account_request(text)
        if gmail_account:
            return self._open_gmail_account(gmail_account)

        browser_query = self._extract_browser_search_request(text)
        if browser_query:
            return self._open_browser_search(browser_query)

        if self._is_job_mail_check_request(text):
            return self._open_job_mail_search()

        website_target = self._extract_open_website_request(text)
        if website_target:
            site_name, site_url = website_target
            return self._open_website(site_name, site_url)

        app_to_launch = self._extract_open_app_request(text)
        if app_to_launch:
            return self._launch_app(app_to_launch)

        if self._is_memory_report_request(text):
            return self._build_unified_memory_report()

        if self._is_task_list_request(text):
            return self._list_tasks()

        task_note = self._extract_task_note(text)
        if task_note:
            return self._store_task_note(task_note)

        parsed = self.parser.parse(text)
        intent = parsed["intent"]

        if intent == "research":
            response = self._handle_research(text, parsed)
        elif intent == "status":
            response = self._handle_status()
        elif intent == "knowledge_query":
            response = self._handle_knowledge_query(text)
        else:
            response = self.brain.process(text, intent=intent)

        return response

    def close(self):
        """Shutdown underlying services"""
        self.brain.close()

    def _handle_owner_auth(self, text: str) -> Optional[str]:
        """
        Handle owner lock and unlock commands before any normal routing.
        """
        lowered = text.strip().lower()

        if lowered in {"lock", "lock jarvis", "jarvis lock"}:
            if self.owner_mode_enabled:
                self.owner_authenticated = False
                self._clear_owner_auth_state()
                return "Locked. Owner verification is now required."
            return "Owner mode is disabled."

        unlock_pattern = rf"^\s*(?:{re.escape(self.owner_unlock_command)}|unlock)\s+(.+)\s*$"
        match = re.match(unlock_pattern, text, flags=re.IGNORECASE)
        if match:
            if not self.owner_mode_enabled:
                return "Owner mode is disabled."

            provided = match.group(1).strip()
            expected = config.OWNER_PASSCODE.strip()
            if self._normalize_passcode(provided) == self._normalize_passcode(expected):
                self.owner_authenticated = True
                self._save_owner_auth_state()
                return f"Owner verified. I'm ready, {config.USER_NAME}."
            return "Verification failed. Passcode did not match."

        if self.owner_mode_enabled and not self.owner_authenticated:
            expected = self._normalize_passcode(config.OWNER_PASSCODE.strip())
            provided = self._normalize_passcode(text.strip())
            cleaned = self._remove_auth_noise(text)
            if expected and provided == expected and not cleaned:
                self.owner_authenticated = True
                self._save_owner_auth_state()
                return f"Owner verified. I'm ready, {config.USER_NAME}."

        return None

    def _normalize_passcode(self, raw: str) -> str:
        """
        Normalize passcode for voice and typed formats.
        Example: "zero zero one zero" -> "0010"
        """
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

        normalized = raw.lower().strip()
        for word, digit in mapping.items():
            normalized = re.sub(rf"\b{word}\b", digit, normalized)

        normalized = re.sub(r"\D", "", normalized)
        return normalized

    def _authenticate_from_inline_text(self, text: str) -> bool:
        """
        Allow mixed utterances like 'hey jarvis the passcode is 0010 open youtube'.
        """
        expected = self._normalize_passcode(config.OWNER_PASSCODE.strip())
        if not expected:
            return False

        provided = self._normalize_passcode(text)
        if expected and expected in provided:
            self.owner_authenticated = True
            self._save_owner_auth_state()
            return True
        return False

    def _remove_auth_noise(self, text: str) -> str:
        """
        Remove authentication fragments and filler speech so actionable command remains.
        """
        cleaned = text
        patterns = [
            rf"\b{re.escape(self.owner_unlock_command)}\b\s+\S+",
            r"\bunlock\b\s+\S+",
            r"\bpasscode\s*(?:is|was|:)?\s*[a-z0-9\s-]+",
            r"\bowner\s+verified\b",
            r"\bi\s+am\s+ready\s+sir\b",
            r"\bready\s+sir\b",
            rf"\b{re.escape(config.WAKE_WORD)}\b",
        ]
        for pattern in patterns:
            cleaned = re.sub(pattern, " ", cleaned, flags=re.IGNORECASE)

        # Remove raw numeric passcode if present.
        expected = self._normalize_passcode(config.OWNER_PASSCODE.strip())
        if expected:
            digit_pattern = r"[\s\-]*".join(list(expected))
            cleaned = re.sub(rf"\b{digit_pattern}\b", " ", cleaned, flags=re.IGNORECASE)

        cleaned = re.sub(r"\s+", " ", cleaned).strip(" ,.!?:;")
        filler = {"the", "a", "an", "sir", "owner", "jarvis", "hey"}
        if cleaned.lower() in filler:
            return ""
        return cleaned

    def _load_owner_auth_state(self) -> dict:
        if not self.owner_state_path.exists():
            return {}
        try:
            return json.loads(self.owner_state_path.read_text(encoding="utf-8"))
        except Exception:
            return {}

    def _save_owner_auth_state(self):
        payload = {"last_verified_at": datetime.now().isoformat()}
        try:
            self.owner_state_path.write_text(
                json.dumps(payload, indent=2),
                encoding="utf-8",
            )
        except Exception as error:
            logger.warning(f"Could not save owner auth state: {error}")

    def _clear_owner_auth_state(self):
        try:
            self.owner_state_path.unlink(missing_ok=True)
        except Exception as error:
            logger.warning(f"Could not clear owner auth state: {error}")

    def _is_owner_auth_valid(self) -> bool:
        state = self._load_owner_auth_state()
        last_verified = state.get("last_verified_at")
        if not last_verified:
            return False
        try:
            verified_at = datetime.fromisoformat(last_verified)
            expires_at = verified_at + timedelta(days=max(1, config.OWNER_AUTH_VALID_DAYS))
            return datetime.now() <= expires_at
        except Exception:
            return False

    def _learn_owner_profile(self, text: str):
        """
        Persist owner profile attributes and interests from conversation.
        """
        profile = self.brain.memory.get_preference(self.owner_profile_key, {}) or {}
        profile.setdefault("name", config.USER_NAME)
        profile.setdefault("interests", [])
        profile.setdefault("goals", [])
        profile.setdefault("preferences", [])
        profile.setdefault("work_context", [])
        profile.setdefault("updated_at", datetime.now().isoformat())

        lowered = text.lower().strip()

        patterns = [
            (r"\bi like\s+(.+)", "interests"),
            (r"\bi love\s+(.+)", "interests"),
            (r"\bi am interested in\s+(.+)", "interests"),
            (r"\bmy goal is\s+(.+)", "goals"),
            (r"\bi want to\s+(.+)", "goals"),
            (r"\bi prefer\s+(.+)", "preferences"),
            (r"\bmy preference is\s+(.+)", "preferences"),
            (r"\bi work on\s+(.+)", "work_context"),
            (r"\bi work as\s+(.+)", "work_context"),
        ]

        for pattern, field in patterns:
            match = re.search(pattern, lowered, re.IGNORECASE)
            if not match:
                continue
            value = match.group(1).strip(" .")
            if value and value not in profile[field]:
                profile[field].append(value)
                profile[field] = profile[field][-40:]

        # Track broad interests from keywords in every message.
        keywords = self.parser.extract_keywords(text)
        for keyword in keywords:
            if keyword not in profile["interests"]:
                profile["interests"].append(keyword)
        profile["interests"] = profile["interests"][-120:]
        profile["updated_at"] = datetime.now().isoformat()

        self.brain.memory.set_preference(self.owner_profile_key, profile)

    def _check_blocked_request(self, text: str) -> Optional[str]:
        """
        Block clearly illegal or harmful cyber-operation requests.
        """
        blocked_patterns = [
            r"\bhack\s+into\b",
            r"\bbreak\s+into\b",
            r"\bunauthorized\s+access\b",
            r"\bbypass\s+(security|authentication|firewall)\b",
            r"\bsteal\s+(password|credentials|data)\b",
            r"\bdeploy\s+(malware|ransomware|keylogger)\b",
            r"\bphishing\b",
            r"\bddos\b",
            r"\bcrack\s+(a\s+)?password\b",
        ]

        lowered = text.lower()
        for pattern in blocked_patterns:
            if re.search(pattern, lowered):
                return (
                    "I can't help with hacking, unauthorized access, or cyber abuse. "
                    "I can help with legal security tasks like hardening, monitoring, "
                    "or writing a defensive security checklist."
                )

        return None

    def _extract_open_app_request(self, text: str) -> Optional[str]:
        """
        Detect commands such as 'open vscode' or 'launch notepad' anywhere in sentence.
        """
        lowered = text.lower()

        # Prefer explicit allowlisted app aliases.
        for app in sorted(config.ALLOWED_APP_LAUNCH, key=len, reverse=True):
            pattern = rf"\b(?:open|launch|start)\s+(?:the\s+)?(?:app\s+)?{re.escape(app)}\b"
            if re.search(pattern, lowered, flags=re.IGNORECASE):
                return app

        # Fallback for simple direct phrase at start.
        match = re.match(r"^\s*(?:open|launch|start)\s+([a-z0-9 ._-]+?)\s*$", text, re.IGNORECASE)
        if match:
            app = match.group(1).strip().lower()
            return app or None
        return None

    def _extract_browser_search_request(self, text: str) -> Optional[str]:
        """
        Detect command patterns like 'open browser and search AI agents'.
        """
        patterns = [
            r"(?:open|launch|start)\s+(?:a\s+)?(?:browser|chrome|edge)\s+(?:and\s+)?search(?:\s+for)?\s+(.+)",
            r"(?:browser|chrome|edge)\s+search(?:\s+for)?\s+(.+)",
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                query = match.group(1).strip(" .")
                if query:
                    return query
        return None

    def _extract_gmail_account_request(self, text: str) -> Optional[str]:
        if "gmail" not in text.lower() and "mail" not in text.lower():
            return None
        match = re.search(r"\b([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})\b", text)
        if not match:
            return None
        return match.group(1).strip()

    def _extract_youtube_play_request(self, text: str) -> Optional[str]:
        lowered = text.lower().strip()
        patterns = [
            r"(?:on\s+youtube\s+)?play\s+(.+?)\s*(?:on\s+youtube)?$",
            r"youtube\s+(?:play|search)\s+(.+)$",
            r"search\s+youtube\s+for\s+(.+)$",
            r"open\s+youtube\s+(?:and\s+)?search(?:\s+for)?\s+(.+)$",
        ]
        for pattern in patterns:
            match = re.search(pattern, lowered, re.IGNORECASE)
            if match:
                query = match.group(1).strip(" .,!?:;")
                if query and query not in {"song", "video"}:
                    return query

        if self._is_active_site("youtube"):
            match = re.search(r"^\s*play\s+(.+)$", lowered, re.IGNORECASE)
            if match:
                query = match.group(1).strip(" .,!?:;")
                if query:
                    return query
        return None

    def _extract_youtube_recent_video_request(self, text: str) -> Optional[str]:
        lowered = text.lower()
        patterns = [
            r"(?:play|open)\s+(?:the\s+)?(?:latest|recent)\s+video\s+(?:of|from)\s+(.+)$",
            r"youtube\s+(?:latest|recent)\s+video\s+(?:of|from)\s+(.+)$",
        ]
        for pattern in patterns:
            match = re.search(pattern, lowered, re.IGNORECASE)
            if match:
                channel = match.group(1).strip(" .,!?:;")
                if channel:
                    return channel
        return None

    def _extract_open_website_request(self, text: str) -> Optional[tuple[str, str]]:
        """
        Detect quick website intents such as 'open youtube' and 'open gmail'.
        """
        site_map = {
            "youtube": "https://www.youtube.com",
            "gmail": "https://mail.google.com",
            "mail": "https://mail.google.com",
            "linkedin": "https://www.linkedin.com",
            "google": "https://www.google.com",
        }

        lowered = text.lower()
        for site, url in site_map.items():
            patterns = [
                rf"\b(?:open|launch|start)\s+(?:the\s+)?{re.escape(site)}\b",
                rf"\bgo\s+to\s+{re.escape(site)}\b",
            ]
            if any(re.search(pattern, lowered) for pattern in patterns):
                return site, url
        return None

    def _is_job_mail_check_request(self, text: str) -> bool:
        lowered = text.lower()
        triggers = [
            "check job mail",
            "check job mails",
            "check offer mails",
            "check hiring mails",
            "check recruitment mails",
            "check my gmail for jobs",
        ]
        return any(trigger in lowered for trigger in triggers)

    def _open_job_mail_search(self) -> str:
        """
        Open Gmail with a jobs/offers search query.
        """
        if not self._should_execute_action("gmail_job_search", cooldown_seconds=18):
            return "Gmail job search is already open."
        try:
            search_q = quote_plus("subject:(job OR offer OR hiring OR recruiter)")
            url = f"https://mail.google.com/mail/u/0/#search/{search_q}"
            webbrowser.open(url)
            self._set_active_site("gmail")
            return "Opened Gmail job-offer search. I can help summarize if you paste the mail text."
        except Exception as error:
            logger.error(f"Could not open Gmail job search: {error}")
            return f"I could not open Gmail job search: {error}"

    def _open_website(self, site_name: str, url: str) -> str:
        if not self._should_execute_action(f"open_site:{site_name}", cooldown_seconds=15):
            return f"{site_name.capitalize()} is already open from your recent command."
        try:
            webbrowser.open(url)
            self._set_active_site(site_name)
            return f"You asked me to open {site_name}. Opening it now."
        except Exception as error:
            logger.error(f"Website open failed: {error}")
            return f"I could not open {site_name}: {error}"

    def _open_gmail_account(self, email: str) -> str:
        action_key = f"open_gmail:{email.lower()}"
        if not self._should_execute_action(action_key, cooldown_seconds=15):
            return f"Gmail for {email} is already opening."
        try:
            url = f"https://mail.google.com/mail/u/0/?authuser={quote_plus(email)}#inbox"
            webbrowser.open(url)
            self._set_active_site("gmail")
            return f"Opening Gmail account view for {email}."
        except Exception as error:
            logger.error(f"Gmail account open failed: {error}")
            return f"I could not open Gmail for {email}: {error}"

    def _open_browser_search(self, query: str) -> str:
        """
        Open default browser with a search query.
        """
        if not self._should_execute_action(f"browser_search:{query.lower()}", cooldown_seconds=12):
            return "I already started that browser search just now."
        try:
            search_url = f"https://www.google.com/search?q={quote_plus(query)}"
            webbrowser.open(search_url)
            return f"Opened browser and searched for: {query}"
        except Exception as error:
            logger.error(f"Browser search failed: {error}")
            return f"I could not open browser search: {error}"

    def _play_on_youtube(self, query: str) -> str:
        action_key = f"youtube_play:{query.lower()}"
        if not self._should_execute_action(action_key, cooldown_seconds=12):
            return f"I already started YouTube search for {query}."
        try:
            url = f"https://www.youtube.com/results?search_query={quote_plus(query)}"
            webbrowser.open(url)
            self._set_active_site("youtube")
            return f"Opening YouTube and searching for {query}."
        except Exception as error:
            logger.error(f"YouTube play failed: {error}")
            return f"I could not search YouTube for {query}: {error}"

    def _play_recent_youtube_video(self, channel_or_name: str) -> str:
        action_key = f"youtube_recent:{channel_or_name.lower()}"
        if not self._should_execute_action(action_key, cooldown_seconds=15):
            return f"I already opened the latest video search for {channel_or_name}."
        try:
            query = f"{channel_or_name} latest video"
            url = f"https://www.youtube.com/results?search_query={quote_plus(query)}"
            webbrowser.open(url)
            self._set_active_site("youtube")
            return f"Opening latest video search for {channel_or_name} on YouTube."
        except Exception as error:
            logger.error(f"YouTube latest video search failed: {error}")
            return f"I could not open latest video search for {channel_or_name}: {error}"

    def _launch_app(self, app_name: str) -> str:
        """
        Launch a local app using a safe alias map and allowlist.
        """
        alias_map = {
            "vscode": "code",
            "visual studio code": "code",
            "notepad": "notepad",
            "chrome": "chrome",
            "edge": "msedge",
            "browser": "start https://www.google.com",
            "codex": "codex",
            "antigravity": "antigravity",
        }

        normalized = app_name.lower()
        if normalized not in config.ALLOWED_APP_LAUNCH:
            allowed = ", ".join(config.ALLOWED_APP_LAUNCH)
            return (
                f"'{app_name}' is not in the allowed launcher list. "
                f"Allowed apps: {allowed}"
            )

        command = alias_map.get(normalized, normalized)
        if not self._should_execute_action(f"open_app:{normalized}", cooldown_seconds=12):
            return f"{app_name} was already opened from your recent command."

        try:
            subprocess.Popen(command, shell=True)
            if normalized in {"chrome", "edge", "browser"}:
                self._set_active_site("browser")
            return f"Opening {app_name} now."
        except Exception as error:
            logger.error(f"App launch failed for {app_name}: {error}")
            return f"I could not open {app_name}: {error}"

    def _set_active_site(self, site_name: str):
        self.session_state["active_site"] = site_name
        self.session_state["active_site_set_at"] = time.time()

    def _is_active_site(self, site_name: str, active_window_seconds: int = 180) -> bool:
        current = self.session_state.get("active_site")
        if current != site_name:
            return False
        last_set = float(self.session_state.get("active_site_set_at") or 0.0)
        return (time.time() - last_set) <= active_window_seconds

    def _should_execute_action(self, action_key: str, cooldown_seconds: int) -> bool:
        now = time.time()
        last = float(self.action_history.get(action_key, 0.0))
        if (now - last) < cooldown_seconds:
            return False
        self.action_history[action_key] = now
        return True

    def _load_notes_index(self) -> list[dict]:
        if not self.notes_index_path.exists():
            return []
        try:
            data = json.loads(self.notes_index_path.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return data
        except Exception as error:
            logger.warning(f"Failed to load notes index: {error}")
        return []

    def _save_notes_index(self):
        try:
            self.notes_index_path.write_text(
                json.dumps(self.notes_index, indent=2),
                encoding="utf-8",
            )
        except Exception as error:
            logger.warning(f"Failed to save notes index: {error}")

    def _find_active_note_id(self) -> Optional[str]:
        for item in reversed(self.notes_index):
            if item.get("status") == "active":
                return item.get("id")
        return None

    def _get_active_note(self) -> Optional[dict]:
        if not self.active_note_id:
            return None
        for item in self.notes_index:
            if item.get("id") == self.active_note_id:
                return item
        return None

    def _extract_note_start_request(self, text: str) -> Optional[str]:
        lowered = text.lower().strip()

        patterns = [
            r"(?:open\s+notepad\s+and\s+)?take\s+notes(?:\s+(?:what\s+i\s+am\s+saying|of\s+what\s+i\s+am\s+saying))?(?:\s+on\s+(.+))?$",
            r"start\s+(?:taking\s+)?notes(?:\s+on\s+(.+))?$",
            r"note\s+this\s+topic\s+(.+)$",
        ]

        for pattern in patterns:
            match = re.search(pattern, lowered, flags=re.IGNORECASE)
            if match:
                topic = (match.group(1) or "").strip(" .,!?:;")
                return topic

        return None

    def _is_note_stop_request(self, text: str) -> bool:
        lowered = text.lower().strip()
        triggers = [
            "stop notes",
            "stop taking notes",
            "end notes",
            "close notes",
            "finish notes",
        ]
        return any(trigger in lowered for trigger in triggers)

    def _extract_note_fetch_request(self, text: str) -> Optional[str]:
        lowered = text.lower().strip()
        if "take notes" in lowered or "taking notes" in lowered:
            return None
        patterns = [
            r"(?:fetch|show|open|get)\s+(?:the\s+)?(?:notebook|notes|note)(?:\s+(?:for|on|about))?\s*(.*)$",
            r"what\s+notes\s+did\s+you\s+take(?:\s+on)?\s*(.*)$",
        ]

        for pattern in patterns:
            match = re.search(pattern, lowered, flags=re.IGNORECASE)
            if match:
                query = (match.group(1) or "").strip(" .,!?:;")
                return query
        return None

    def _should_capture_as_note(self, text: str) -> bool:
        lowered = text.lower().strip()
        command_prefixes = [
            "open ",
            "launch ",
            "start ",
            "play ",
            "search ",
            "show ",
            "fetch ",
            "get ",
            "list ",
            "status",
            "lock",
            "authenticate",
            "stop notes",
            "end notes",
            "research ",
            "recall ",
        ]
        if any(lowered.startswith(prefix) for prefix in command_prefixes):
            return False
        if len(lowered) < 3:
            return False
        return True

    def _start_note_session(self, topic: str) -> str:
        # Close prior active note if one exists.
        if self.active_note_id:
            self._stop_note_session()

        now = datetime.now()
        note_id = str(uuid.uuid4())[:8]
        topic_clean = topic.strip() if topic else "general"
        topic_slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", topic_clean).strip("_").lower() or "general"
        filename = f"{now.strftime('%Y%m%d_%H%M%S')}_{topic_slug}.md"
        file_path = self.notes_dir / filename

        header = [
            f"# Notes - {topic_clean}",
            "",
            f"- Created: {now.isoformat()}",
            f"- Note ID: {note_id}",
            "",
            "## Entries",
            "",
        ]
        file_path.write_text("\n".join(header), encoding="utf-8")

        item = {
            "id": note_id,
            "topic": topic_clean,
            "file": str(file_path),
            "created_at": now.isoformat(),
            "updated_at": now.isoformat(),
            "status": "active",
        }
        self.notes_index.append(item)
        self.active_note_id = note_id
        self._save_notes_index()

        # Open the note in Windows Notepad for visibility.
        try:
            subprocess.Popen(["notepad", str(file_path)])
        except Exception as error:
            logger.warning(f"Could not open Notepad for note session: {error}")

        return f"Notepad opened. I am taking notes on '{topic_clean}'. Keep speaking."

    def _append_to_active_note(self, text: str) -> str:
        item = self._get_active_note()
        if not item:
            return "No active note session."

        file_path = Path(item["file"])
        now = datetime.now()
        line = f"- [{now.strftime('%H:%M:%S')}] {text.strip()}\n"

        with file_path.open("a", encoding="utf-8") as file:
            file.write(line)

        # Auto-promote topic from early dictation when initial topic is generic.
        if (item.get("topic") or "").lower() == "general":
            detected_topic = self._detect_topic_from_text(text)
            if detected_topic:
                item["topic"] = detected_topic

        item["updated_at"] = now.isoformat()
        self._save_notes_index()
        return "Noted."

    def _stop_note_session(self) -> str:
        item = self._get_active_note()
        if not item:
            return "No active note session to stop."

        item["status"] = "closed"
        item["updated_at"] = datetime.now().isoformat()
        self.active_note_id = None
        self._save_notes_index()
        return f"Note session closed for topic '{item.get('topic', 'general')}'."

    def _fetch_note(self, query: str) -> str:
        if self.active_note_id and (not query or query in {"current", "latest", "now"}):
            item = self._get_active_note()
            if item:
                return self._open_note_for_review(item)

        candidates = list(reversed(self.notes_index))
        if not candidates:
            return "No notes found yet."

        if not query:
            return self._open_note_for_review(candidates[0])

        query_l = query.lower()
        for item in candidates:
            topic = (item.get("topic") or "").lower()
            created_at = (item.get("created_at") or "").lower()
            updated_at = (item.get("updated_at") or "").lower()
            if query_l in topic or query_l in created_at or query_l in updated_at:
                return self._open_note_for_review(item)

        # Fallback: content search inside note files.
        for item in candidates:
            file_path = Path(item.get("file", ""))
            if not file_path.exists():
                continue
            try:
                content = file_path.read_text(encoding="utf-8").lower()
                if query_l in content:
                    return self._open_note_for_review(item)
            except Exception:
                continue

        return "I could not find notes matching that topic/time."

    def _open_note_for_review(self, item: dict) -> str:
        path = Path(item.get("file", ""))
        if not path.exists():
            return "The note file was not found on disk."

        try:
            subprocess.Popen(["notepad", str(path)])
        except Exception as error:
            logger.warning(f"Could not open note file: {error}")

        topic = item.get("topic", "general")
        created = item.get("created_at", "")
        return f"Opened notes for '{topic}' ({created})."

    def _detect_topic_from_text(self, text: str) -> Optional[str]:
        lowered = text.lower()
        patterns = [
            r"(?:topic\s+is|topic\s+about)\s+(.+)",
            r"(?:about)\s+(.+)",
        ]
        for pattern in patterns:
            match = re.search(pattern, lowered, re.IGNORECASE)
            if not match:
                continue
            candidate = match.group(1).strip(" .,!?:;")
            if len(candidate) >= 5:
                return candidate[:120]
        return None

    def _handle_research(self, user_input: str, parsed: dict) -> str:
        topic = parsed["entities"].get("topic")
        if not topic:
            topic = self.parser.extract_research_topic(user_input)

        if not topic:
            return "What topic would you like me to research?"

        results = self.brain.execute_research(topic, deep=False)
        return self.brain.format_research_response(results)

    def _handle_status(self) -> str:
        status = self.brain.get_status()
        total_tasks = self.brain.memory.database.get_task_count()
        pending_tasks = self.brain.memory.database.get_task_count(status="pending")
        profile = self.brain.memory.get_preference(self.owner_profile_key, {}) or {}
        if self.owner_mode_enabled:
            owner_state = "unlocked" if self.owner_authenticated else "locked"
        else:
            owner_state = "disabled"

        topics = status["session"]["topics_discussed"][:5]
        topics_text = ", ".join(topics) if topics else "None yet"
        preferred = status["learning_insights"]["preferred_topics"][:3]
        preferred_text = ", ".join(preferred) if preferred else "None yet"
        profile_interests = ", ".join(profile.get("interests", [])[-6:]) or "None yet"
        profile_goals = ", ".join(profile.get("goals", [])[-4:]) or "None yet"

        return (
            "System Status Report:\n\n"
            f"Session messages: {status['session']['messages_count']}\n"
            f"Topics discussed: {topics_text}\n"
            f"Total interactions: {status['learning_insights']['total_interactions']}\n"
            f"Preferred topics: {preferred_text}\n"
            f"Owner interests: {profile_interests}\n"
            f"Owner goals: {profile_goals}\n"
            f"Knowledge nodes: {status['memory_nodes']}\n"
            f"Tasks total: {total_tasks}\n"
            f"Tasks pending: {pending_tasks}\n"
            f"Owner mode: {owner_state}\n"
            f"Status: {status['status'].upper()}"
        )

    def _handle_knowledge_query(self, user_input: str) -> str:
        query = user_input
        for token in ("recall", "remember", "what did we talk about"):
            query = query.replace(token, "")
        query = query.strip() or user_input.strip()

        knowledge = self.brain.recall_knowledge(query)
        if knowledge:
            return knowledge

        return "I do not have stored knowledge matching that query yet."

    def _extract_task_note(self, text: str) -> Optional[str]:
        task_patterns = [
            r"^(?:please\s+)?(?:note|remember|log|track)\s+(?:that\s+)?(.+)$",
            r"^(?:please\s+)?(?:add|create)\s+(?:a\s+)?(?:task|todo|note)\s*(?:for\s+me)?\s*(?:to\s+)?(.+)$",
            r"^(?:my\s+)?(?:task|todo)\s*(?::|-)?\s*(.+)$",
        ]

        stripped = text.strip()
        for pattern in task_patterns:
            match = re.match(pattern, stripped, re.IGNORECASE)
            if match:
                candidate = match.group(1).strip(" .")
                if len(candidate) >= 4:
                    return candidate

        return None

    def _store_task_note(self, task_description: str) -> str:
        task_id = self.brain.memory.database.add_task(
            task_description,
            metadata={"source": "assistant", "type": "task_note"},
        )
        self._append_task_notebook_entry(task_id, task_description)

        return (
            f"Task noted and saved. ID: {task_id}. "
            f"Notebook: {self.notebook_path}"
        )

    def _append_task_notebook_entry(self, task_id: int, task_description: str):
        self.notebook_path.parent.mkdir(parents=True, exist_ok=True)

        now = datetime.now()
        date_header = now.strftime("%Y-%m-%d")
        line = f"- [ ] {now.strftime('%H:%M')} | #{task_id} | {task_description}\n"

        if not self.notebook_path.exists():
            self.notebook_path.write_text("# JARVIS Task Notebook\n\n", encoding="utf-8")

        current_text = self.notebook_path.read_text(encoding="utf-8")
        section_header = f"## {date_header}\n"

        with self.notebook_path.open("a", encoding="utf-8") as file:
            if section_header not in current_text:
                if not current_text.endswith("\n"):
                    file.write("\n")
                file.write(f"{section_header}\n")
            file.write(line)

    def _is_task_list_request(self, text: str) -> bool:
        lowered = text.lower()
        triggers = (
            "show tasks",
            "list tasks",
            "task list",
            "pending tasks",
            "what are my tasks",
        )
        return any(trigger in lowered for trigger in triggers)

    def _list_tasks(self) -> str:
        pending = self.brain.memory.database.get_recent_tasks(limit=10, status="pending")
        if not pending:
            return "You have no pending tasks."

        lines = ["Pending tasks:"]
        for item in pending:
            description = item.get("description", "Untitled task")
            created_at = item.get("created_at", "")[:16].replace("T", " ")
            lines.append(f"- #{item['id']} ({created_at}): {description}")
        lines.append(f"Notebook: {self.notebook_path}")
        return "\n".join(lines)

    def _is_memory_report_request(self, text: str) -> bool:
        lowered = text.lower()
        explicit = (
            "unified memory",
            "memory report",
            "full report",
            "session report",
            "jarvis report",
            "give me report",
            "tell me the report",
        )
        return any(token in lowered for token in explicit)

    def _build_unified_memory_report(self) -> str:
        db = self.brain.memory.database

        conversations = db.get_recent_conversations(limit=20)
        tasks = db.get_recent_tasks(limit=20)
        knowledge = db.search_knowledge("", limit=10)
        owner_profile = self.brain.memory.get_preference(self.owner_profile_key, {}) or {}

        report = {
            "generated_at": datetime.now().isoformat(),
            "conversation_count": db.get_conversation_count(),
            "task_count": db.get_task_count(),
            "pending_task_count": db.get_task_count(status="pending"),
            "knowledge_items": len(knowledge),
            "owner_profile": owner_profile,
            "recent_conversations": [
                {
                    "timestamp": row.get("timestamp"),
                    "user_input": row.get("user_input"),
                    "assistant_response": row.get("assistant_response"),
                }
                for row in conversations
            ],
            "recent_tasks": [
                {
                    "id": row.get("id"),
                    "description": row.get("description"),
                    "status": row.get("status"),
                    "created_at": row.get("created_at"),
                    "completed_at": row.get("completed_at"),
                }
                for row in tasks
            ],
            "recent_knowledge_topics": [row.get("topic") for row in knowledge],
        }

        markdown_lines = [
            "# Unified Memory Report",
            "",
            f"Generated: {report['generated_at']}",
            f"Conversations stored: {report['conversation_count']}",
            f"Tasks stored: {report['task_count']}",
            f"Pending tasks: {report['pending_task_count']}",
            f"Knowledge items (sampled): {report['knowledge_items']}",
            "",
            "## Owner Profile",
            f"- Name: {owner_profile.get('name', config.USER_NAME)}",
            f"- Interests: {', '.join(owner_profile.get('interests', [])[-8:]) or 'None'}",
            f"- Goals: {', '.join(owner_profile.get('goals', [])[-6:]) or 'None'}",
            f"- Preferences: {', '.join(owner_profile.get('preferences', [])[-6:]) or 'None'}",
            "",
            "## Recent Tasks",
        ]

        if report["recent_tasks"]:
            for item in report["recent_tasks"][:10]:
                markdown_lines.append(
                    f"- #{item['id']} [{item['status']}] {item['description']}"
                )
        else:
            markdown_lines.append("- None")

        markdown_lines.extend(["", "## Recent Knowledge Topics"])
        if report["recent_knowledge_topics"]:
            for topic in report["recent_knowledge_topics"][:10]:
                markdown_lines.append(f"- {topic}")
        else:
            markdown_lines.append("- None")

        markdown_lines.extend(["", "## Recent Conversations"])
        if report["recent_conversations"]:
            for row in report["recent_conversations"][:5]:
                user_line = row.get("user_input", "")
                assistant_line = row.get("assistant_response", "")
                markdown_lines.append(f"- User: {user_line}")
                markdown_lines.append(f"  Assistant: {assistant_line}")
        else:
            markdown_lines.append("- None")

        self.report_path.write_text("\n".join(markdown_lines) + "\n", encoding="utf-8")
        json_path = self.report_path.with_suffix(".json")
        json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

        return (
            "Unified memory report generated successfully.\n"
            f"Markdown: {self.report_path}\n"
            f"JSON: {json_path}"
        )
