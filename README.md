# J.A.R.V.I.S - Just A Rather Very Intelligent System

<div align="center">

```
╔═══════════════════════════════════════════════════════╗
║                     J.A.R.V.I.S                       ║
║          Just A Rather Very Intelligent System        ║
╚═══════════════════════════════════════════════════════╝
```

**An advanced AI assistant inspired by JARVIS from The Avengers**

*Featuring autonomous learning, research capabilities, and intelligent task execution*

</div>

## 🌟 Features

### 🧠 **Intelligence Core**
- **Advanced Natural Language Understanding** - Understands complex commands and questions
- **Contextual Awareness** - Maintains conversation context across sessions
- **Decision Making** - Intelligent routing of tasks to appropriate subsystems

### 💾 **Multi-Layered Memory System**
- **Short-term Memory** - Recent conversation context
- **Long-term Memory** - Persistent SQLite database for all interactions
- **Knowledge Graph** - Entity relationships and learned facts using NetworkX
- **Episodic Memory** - Complete interaction history with timestamps

### 📚 **Autonomous Research Engine**
- **Web Search Integration** - DuckDuckGo search for information gathering
- **Content Extraction** - Intelligent parsing of web pages
- **Multi-Source Synthesis** - Combines information from multiple sources
- **Automatic Summarization** - Generates concise summaries
- **Knowledge Base Management** - Stores research results for future reference

### 🎓 **Adaptive Learning**
- **Pattern Recognition** - Learns from user interaction patterns
- **Preference Tracking** - Adapts to your communication style
- **Topic Interest Learning** - Remembers what topics you care about
- **Continuous Improvement** - Gets better with every interaction

### ⚙️ **Task Automation**
- **File Operations** - Create, read, delete files and directories
- **System Information** - Time, date, system stats
- **Command Execution** - Execute system commands (with safety controls)
- **Task Tracking** - Records and monitors task completion

### 🗣️ **Voice Interaction**
- **Text-to-Speech** - Natural voice responses using pyttsx3
- **Speech Recognition** - Voice command support (optional)
- **Wake Word Detection** - Activate with custom wake word

### 🎨 **Enhanced Interface**
- **Colorized CLI** - Beautiful terminal interface with colors
- **Rich Formatting** - Clear status messages and separators
- **Real-time Feedback** - See JARVIS thinking and processing

## 📁 Project Structure

```
jarvis-ai/
├── core/                    # Core intelligence modules
│   ├── brain.py            # Central intelligence coordinator
│   ├── memory_system.py    # Multi-layered memory
│   └── learning_engine.py  # Adaptive learning
├── modules/                 # Functional modules
│   ├── research_engine.py  # Web research & information gathering
│   ├── command_parser.py   # Natural language understanding
│   └── task_executor.py    # Task automation & execution
├── interface/               # User interfaces
│   ├── voice_module.py     # Speech/TTS
│   └── cli_interface.py    # Enhanced terminal UI
├── data/                    # Data storage
│   ├── database.py         # SQLite database layer
│   ├── jarvis_memory.db    # Memory database (created at runtime)
│   └── knowledge_graph.json # Knowledge graph (created at runtime)
├── config/                  # Configuration
│   └── config.py           # Centralized settings
├── utils/                   # Utilities
│   ├── logger.py           # Logging system
│   └── utils.py            # Helper functions
├── logs/                    # Log files (created at runtime)
├── jarvis.py               # Main application
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (you create this)
└── .env.example           # Environment template
```

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.8 or higher
- OpenAI API key (or compatible API)

### 2. Installation

```bash
# Clone or navigate to the jarvis-ai directory
cd d:\jarvis-ai

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration

Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
```

Edit `.env` with your settings:

```env
# OpenAI API Configuration
GPT_OSS_API_KEY=your_actual_api_key
GPT_OSS_BASE_URL=https://api.openai.com/v1
GPT_OSS_MODEL=gpt-4
USE_REMOTE_LLM=false

# Voice Settings
TTS_ENABLED=true
STT_ENABLED=false
VOICE_ONLY_MODE=false
RESPONSE_DEADLINE_SECONDS=5
USER_NAME=Sir
```

### 4. Run JARVIS

```bash
python jarvis.py
```

Voice-first GUI mode:

```bash
python jarvis_voice_gui.py
```

## 💬 Usage Examples

### General Conversation
```
You: Hello JARVIS
JARVIS: Good day, Sir. How may I assist you today?

You: How are you?
JARVIS: All systems operational, Sir. I'm ready to assist you.
```

### Research Capabilities
```
You: Research quantum computing
JARVIS: [Researching 'quantum computing'...]
JARVIS: I've researched quantum computing for you, Sir.

[Detailed information with sources]

*I've stored this information in my knowledge base for future reference.*
```

### Knowledge Recall
```
You: What did we talk about quantum computing?
JARVIS: I found this in my knowledge base:
1. **quantum computing**
[Previously stored information...]
```

### System Status
```
You: status
JARVIS: System Status Report:

Session Information:
• Messages: 15
• Topics discussed: quantum computing, AI, research

Learning Insights:
• Total interactions: 42
• Most active time: evening
• Preferred topics: technology, science

Status: OPERATIONAL
```

### Task Execution
```
You: What time is it?
JARVIS: The current time is 10:57 AM, Sir.
```

## 🔧 Configuration Options

### Voice Settings
- `TTS_ENABLED` - Enable text-to-speech (true/false)
- `STT_ENABLED` - Enable speech recognition (true/false)
- `VOICE_RATE` - Speech rate (default: 180)
- `EDGE_TTS_VOICE` - Neural voice id (default: `en-US-GuyNeural`)
- `WAKE_WORD` - Custom wake word (default: "jarvis")
- `WAKE_WORD_REQUIRED` - Require wake word for voice commands (default: true)
- `WAKE_SESSION_SECONDS` - After wake word, keep listening without repeating wake word
- `VOICE_LISTEN_TIMEOUT` - Microphone listen timeout seconds
- `VOICE_PHRASE_TIME_LIMIT` - Maximum phrase capture duration before transcription
- `VOICE_END_SILENCE_SECONDS` - Silence threshold (2-3s recommended) before response
- `AUTO_LISTEN_ON_START` - Start listening automatically on GUI launch
- `ASSISTANT_ALWAYS_ON_TOP` - Keep GUI popup on top
- `VOICE_ONLY_MODE` - Disable typing UI and keep voice-first workflow
- `RESPONSE_DEADLINE_SECONDS` - Fast-response voice acknowledgement deadline
- `OWNER_MODE_ENABLED` - Require passcode before commands run
- `OWNER_PASSCODE` - Passcode used to unlock assistant
- `OWNER_UNLOCK_COMMAND` - Unlock keyword (default: `authenticate`)
- `OWNER_AUTH_VALID_DAYS` - Authentication validity window (default: 7 days)

### Cloud Model Settings
- `USE_REMOTE_LLM` - Use OpenAI-compatible remote model endpoint
- `GPT_OSS_BASE_URL` - Endpoint URL (NVIDIA/OpenAI-compatible)
- `GPT_OSS_API_KEY` - API key (keep in `.env`, never hardcode)
- `GPT_OSS_MODEL` - Remote model id

### Memory Settings
- `MAX_SHORT_TERM_MEMORY` - Number of recent messages to keep (default: 50)

### Research Settings
- `SEARCH_ENGINE` - Search engine to use (default: "duckduckgo")
- `MAX_SEARCH_RESULTS` - Results per search (default: 5)

### Safety Settings
- `ALLOW_FILE_OPERATIONS` - Enable file operations (default: true)
- `ALLOW_SYSTEM_COMMANDS` - Enable system commands (default: false)

## 🎯 Available Commands

- `research <topic>` - Research any topic
- `recall <query>` - Search knowledge base
- `status` - Check system status
- `note <task>` - Save a task to SQLite + task notebook
- `take notes` / `open notepad and take notes` - Start live note session
- `stop notes` - End active note session
- `fetch notes on <topic>` - Reopen notes by topic/time keyword
- `list tasks` - Show pending tasks
- `unified memory report` - Export memory report to `data/unified_memory_report.md`
- `open <app>` - Launch allowed app (example: `open vscode`)
- `open browser and search <topic>` - Open browser and search immediately
- `open youtube` / `open gmail` - Open common sites directly
- `check job mails` - Open Gmail filtered search for job offers
- `authenticate <passcode>` - Unlock owner-only mode
- `<passcode>` - Passcode-only unlock also works in locked mode (example: `0010`)
- `lock` - Lock assistant again
- `help` - Show help information
- `exit` - Shutdown JARVIS

Or just chat naturally! JARVIS understands natural language.

## 🧪 Advanced Features

### Knowledge Graph
JARVIS builds a knowledge graph of learned information, connecting related topics and entities for intelligent recall and suggestions.

### Learning & Adaptation
JARVIS learns your:
- Most active times of day
- Preferred topics
- Communication style
- Common commands

### Task Automation
JARVIS can execute various tasks:
- File/folder operations
- System information queries
- Web research
- Information storage and retrieval

## 🛡️ Safety Features

- **Configurable Permissions** - Control what JARVIS can access
- **Safe Defaults** - System commands disabled by default
- **Safety Guardrails** - Refuses hacking/unauthorized cyber abuse requests
- **Error Handling** - Graceful error recovery
- **Logging** - Complete audit trail of all actions

## 📝 Logs & Data

- **Logs**: `logs/jarvis.log`
- **Database**: `data/jarvis_memory.db`
- **Knowledge Graph**: `data/knowledge_graph.json`
- **Conversations**: `data/conversations.json` (in database)

## 🔮 Future Enhancements

- Web dashboard for visual control
- Email and calendar integration
- Smart home device control
- Custom plugin system
- Voice-only operation mode
- Multi-language support

## 🤝 Contributing

This is a personal AI assistant project. Feel free to fork and customize for your needs!

## 📄 License

Personal use project. Customize as needed.

## 🙏 Acknowledgments

Inspired by JARVIS from Marvel's Iron Man/Avengers
Built with love for AI and automation

---

<div align="center">

**"At your service, Sir."** - JARVIS

</div>
