"""
JARVIS AI - Remote LLM Adapter
Compatible with OpenAI SDK providers (including NVIDIA hosted endpoints).
"""
from typing import Dict, Optional

from config.config import config
from utils.logger import logger

try:
    from openai import OpenAI
except Exception:  # pragma: no cover - dependency/runtime check
    OpenAI = None


class RemoteAIModel:
    """
    Remote AI model wrapper using OpenAI-compatible chat completions API.
    """

    def __init__(self):
        if OpenAI is None:
            raise RuntimeError(
                "openai package is not installed. Run: pip install openai"
            )

        api_key = (config.OPENAI_API_KEY or "").strip()
        if not api_key or "your_api_key" in api_key.lower():
            raise RuntimeError("GPT_OSS_API_KEY is missing in environment")

        self.client = OpenAI(
            base_url=config.OPENAI_BASE_URL,
            api_key=api_key,
        )
        self.model = config.OPENAI_MODEL
        logger.info(f"RemoteAIModel initialized with model: {self.model}")

    def process(self, user_input: str, context: Optional[Dict] = None) -> str:
        """
        Generate a response from remote model.
        """
        context = context or {}
        user_name = context.get("user_name", config.USER_NAME)
        history = context.get("conversation_history", "")

        system_prompt = (
            "You are JARVIS, a fast and reliable personal voice assistant. "
            "Be accurate, concise, and action-oriented. "
            "Prefer answers that can be spoken quickly (2-5 short sentences). "
            f"Address the user as {user_name} when appropriate."
        )

        messages = [{"role": "system", "content": system_prompt}]
        if history:
            messages.append(
                {
                    "role": "system",
                    "content": f"Recent context:\n{history}",
                }
            )
        messages.append({"role": "user", "content": user_input})

        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=config.REMOTE_TEMPERATURE,
                top_p=1,
                max_tokens=config.REMOTE_MAX_TOKENS,
                timeout=config.REMOTE_TIMEOUT_SECONDS,
            )

            content = ""
            if completion and completion.choices:
                message = completion.choices[0].message
                content = (message.content or "").strip()

            if content:
                return content

            return "I could not generate a response right now. Please try again."

        except Exception as error:
            logger.error(f"Remote AI request failed: {error}")
            return (
                "I could not reach the cloud model right now. "
                "Please check network/API settings and try again."
            )

    def get_stats(self) -> Dict:
        return {
            "mode": "remote",
            "model": self.model,
            "vocabulary_size": 0,
            "total_words_learned": 0,
            "intents_known": 0,
            "learning_stats": {"total_interactions": 0},
        }

    def close(self):
        """No-op for remote model."""
        return
