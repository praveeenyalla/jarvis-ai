"""
JARVIS AI - CLI Interface
Clean terminal interface with optional colors.
"""
from typing import Optional

try:
    from colorama import init, Fore, Style

    init(autoreset=True)
except ImportError:
    class Fore:
        CYAN = ""
        YELLOW = ""
        GREEN = ""
        RED = ""
        MAGENTA = ""

    class Style:
        BRIGHT = ""
        RESET_ALL = ""


class CLIInterface:
    """Enhanced command-line interface."""

    def __init__(self):
        self.colors_enabled = True

    def print_header(self):
        header = f"""
{Fore.CYAN}{Style.BRIGHT}+------------------------------------------------------+
|                     J.A.R.V.I.S                      |
|          Just A Rather Very Intelligent System       |
+------------------------------------------------------+{Style.RESET_ALL}
"""
        print(header)

    def print_status(self, message: str):
        print(f"{Fore.CYAN}[STATUS] {message}{Style.RESET_ALL}")

    def print_error(self, message: str):
        print(f"{Fore.RED}[ERROR] {message}{Style.RESET_ALL}")

    def print_success(self, message: str):
        print(f"{Fore.GREEN}[SUCCESS] {message}{Style.RESET_ALL}")

    def print_info(self, message: str):
        print(f"{Fore.YELLOW}[INFO] {message}{Style.RESET_ALL}")

    def print_user_input(self, text: str):
        print(f"\n{Fore.GREEN}You:{Style.RESET_ALL} {text}")

    def print_assistant_response(self, text: str):
        print(f"{Fore.CYAN}JARVIS:{Style.RESET_ALL} {text}\n")

    def get_input(self, prompt: str = "You") -> str:
        try:
            return input(f"\n{Fore.GREEN}{prompt}:{Style.RESET_ALL} ").strip()
        except (KeyboardInterrupt, EOFError):
            return "exit"

    def print_separator(self):
        print(f"{Fore.CYAN}{'-' * 60}{Style.RESET_ALL}")

    def clear_screen(self):
        import os

        os.system("cls" if os.name == "nt" else "clear")

    def print_help(self):
        help_text = f"""
{Fore.YELLOW}Available Commands:{Style.RESET_ALL}
  - {Fore.CYAN}research <topic>{Style.RESET_ALL} : Research a topic
  - {Fore.CYAN}note <task>{Style.RESET_ALL} : Save a task to notebook + database
  - {Fore.CYAN}recall <query>{Style.RESET_ALL} : Recall stored information
  - {Fore.CYAN}list tasks{Style.RESET_ALL} : Show pending tasks
  - {Fore.CYAN}unified memory report{Style.RESET_ALL} : Export full memory report
  - {Fore.CYAN}authenticate <passcode>{Style.RESET_ALL} : Unlock owner-only mode
  - {Fore.CYAN}lock{Style.RESET_ALL} : Lock assistant again
  - {Fore.CYAN}status{Style.RESET_ALL} : Check system status
  - {Fore.CYAN}help{Style.RESET_ALL} : Show this help
  - {Fore.CYAN}exit / quit{Style.RESET_ALL} : Exit JARVIS

Or just chat naturally with JARVIS.
"""
        print(help_text)
