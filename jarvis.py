"""
JARVIS AI - Main Application
CLI entry point powered by the shared AssistantEngine.
"""
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from config.config import config
from core.assistant_engine import AssistantEngine
from interface.cli_interface import CLIInterface
from interface.voice_module import VoiceModule
from utils.logger import logger, setup_logger


class JARVIS:
    """
    Main JARVIS CLI application.
    """

    def __init__(self):
        setup_logger("jarvis", config.LOG_FILE, level=config.LOG_LEVEL)

        logger.info("Starting JARVIS initialization...")
        self.engine = AssistantEngine()
        self.voice = VoiceModule()
        self.cli = CLIInterface()
        logger.info("JARVIS initialization complete")

    def run(self):
        """Run JARVIS main loop"""
        self.cli.clear_screen()
        self.cli.print_header()
        self.cli.print_status(f"JARVIS is now operational, {config.USER_NAME}.")
        self.cli.print_info("Type 'help' for commands or chat naturally.")

        welcome = f"Good day, {config.USER_NAME}. How may I assist you today?"
        self.cli.print_assistant_response(welcome)
        self.voice.speak(welcome)

        while True:
            try:
                user_input = self.cli.get_input()
                if not user_input:
                    continue

                if user_input.lower() in ["exit", "quit", "goodbye"]:
                    self.shutdown()
                    break

                if user_input.lower() in ["help", "?"]:
                    self.cli.print_help()
                    continue

                response = self.engine.process(user_input)
                self.cli.print_assistant_response(response)
                self.voice.speak(response)

            except KeyboardInterrupt:
                print("\n")
                self.cli.print_info("Use 'exit' to quit properly.")
            except Exception as error:
                logger.error(f"Error in main loop: {error}")
                self.cli.print_error(f"An error occurred: {error}")

    def shutdown(self):
        """Shutdown JARVIS gracefully"""
        self.cli.print_status("Shutting down...")

        summary = self.engine.brain.memory.get_session_summary()
        farewell = (
            f"Goodbye, {config.USER_NAME}. "
            f"We had {summary['messages_count']} exchanges in this session. Until next time."
        )
        self.cli.print_assistant_response(farewell)
        self.voice.speak(farewell)

        self.engine.close()
        logger.info("JARVIS shutdown complete")


def main():
    """Main entry point"""
    try:
        jarvis = JARVIS()
        jarvis.run()
    except Exception as error:
        logger.error(f"Fatal error: {error}")
        print(f"Fatal error: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
