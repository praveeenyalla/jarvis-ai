# 🎯 JARVIS Quick Start Guide

## ✅ What's Working Right Now

### **Voice Output (Speaking)** ✅
- JARVIS speaks all responses using Edge TTS
- High-quality natural voice
- Plays through Windows Media Player

### **Text Input (Typing)** ✅
- Type messages in the text box at bottom
- Press Enter or click SEND
- Fully functional conversation

### **GUI Interface** ✅
- Beautiful dark theme
- Status indicators
- Conversation history
- Control buttons

## 🚀 How to Start JARVIS

### **Option 1: Using PowerShell**
```powershell
cd D:\jarvis-ai
.\venv\Scripts\Activate.ps1
python jarvis_voice_gui.py
```

### **Option 2: Quick Launch (Recommended)**
Double-click the `start_jarvis.bat` file (if created)

## 📝 How to Use JARVIS

### **Text Mode (Currently Active)**
1. Look at the **text input box** at the bottom of the window
2. Type your message (e.g., "What's the weather?", "Tell me about AI")
3. Press **Enter** or click the blue **SEND** button
4. JARVIS will:
   - Show response in the conversation area
   - **Speak the response** with voice

### **Control Buttons**
- 📊 **STATUS** - View system information and learning stats
- 🗑️ **CLEAR** - Clear the conversation history

### **Wake Word Mode**
- If `WAKE_WORD_REQUIRED=true`, voice commands only run after saying the wake word.
- Example: `Jarvis, research quantum computing`
- If you only say `Jarvis`, JARVIS replies with "I'm listening."
- With `WAKE_SESSION_SECONDS`, follow-up commands continue without repeating wake word.
- To disable wake word requirement, set `WAKE_WORD_REQUIRED=false` in `.env`.

### **Owner-Only Mode (Loyalty Mode)**
- Set `OWNER_MODE_ENABLED=true` and `OWNER_PASSCODE=your_secret` in `.env`
- Unlock command: `authenticate your_secret`
- Passcode-only unlock works too: `Hey Jarvis 0010`
- Lock again anytime: `lock`
- Weekly re-auth is supported with `OWNER_AUTH_VALID_DAYS=7`.
- Until unlocked, JARVIS refuses normal commands.

### **Voice-Only + Fast Response**
- Set `VOICE_ONLY_MODE=true` to disable typing UI.
- Set `AUTO_LISTEN_ON_START=true` so listening starts automatically.
- Set `RESPONSE_DEADLINE_SECONDS=5` for quick acknowledgement if a request takes longer.
- Set `VOICE_END_SILENCE_SECONDS=2.3` so JARVIS waits until you finish speaking.
- For cloud LLM, set `USE_REMOTE_LLM=true` and configure `GPT_OSS_BASE_URL`, `GPT_OSS_API_KEY`, and `GPT_OSS_MODEL`.

## ⚠️ Voice Input (Microphone) - Currently Disabled

The **🎤 START LISTENING** button won't work because:
- Speech recognition requires `pyaudio`
- PyAudio needs C++ build tools on Windows
- This is optional - text input works great!

### **To Enable Voice Input (Optional)**

If you really want microphone input:

1. **Install Microsoft C++ Build Tools** (large download)
   - Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/
   - Install "Desktop development with C++" workload

2. **Install PyAudio**
   ```powershell
   .\venv\Scripts\pip.exe install pyaudio
   ```

3. **Enable in config**
   - Open `.env` file
   - Change `STT_ENABLED=false` to `STT_ENABLED=true`

4. **Restart JARVIS**

## 🎤 Voice Features Summary

| Feature | Status | How It Works |
|---------|--------|--------------|
| **Text Input** | ✅ Working | Type in the text box |
| **Voice Output** | ✅ Working | JARVIS speaks responses automatically |
| **Voice Input** | ❌ Disabled | Requires PyAudio (optional) |

## 💡 Example Conversations

Try these commands:

- "Tell me about quantum computing"
- "What's the latest in AI research?"
- "Explain machine learning"
- "What can you do?"
- "Show status"
- "Note submit tax documents on Monday"
- "List tasks"
- "Unified memory report"
- "Authenticate mysecretpasscode"
- "Lock"
- "Open VS Code"
- "Open browser and search best AI agent frameworks"
- "Open YouTube"
- "Play recent video of MrBeast"
- "Open Gmail praveen@example.com"
- "Open notepad and take notes what I am saying"
- "Fetch notes on neural links"

## 🐛 Troubleshooting

### **GUI doesn't show all buttons**
- Maximize the window
- Or resize it to be taller

### **No voice output**
- Check your speakers/volume
- Voice output uses Windows Media Player

### **Dependencies missing error**
```powershell
# Reinstall dependencies in venv
.\venv\Scripts\pip.exe install -r requirements.txt
```

## 📁 File Structure

- `jarvis.py` - Terminal/CLI version
- `jarvis_voice_gui.py` - GUI version (recommended)
- `.env` - Configuration settings
- `data/` - Memory and knowledge base
- `logs/` - Application logs

## 🎨 Interface Guide

```
┌─────────────────────────────────────────┐
│           J.A.R.V.I.S                   │  ← Title
│  Just A Rather Very Intelligent System  │
├─────────────────────────────────────────┤
│              ● READY                    │  ← Status
├─────────────────────────────────────────┤
│                                         │
│  [Conversation Area]                    │  ← Chat history
│  You: Hello                             │
│  JARVIS: Good day, Sir...               │
│                                         │
├─────────────────────────────────────────┤
│  [Type message here... ]      [SEND]    │  ← Input box
├─────────────────────────────────────────┤
│  🎤 START  📊 STATUS       🗑️ CLEAR     │  ← Controls
└─────────────────────────────────────────┘
```

---

**Enjoy using JARVIS!** 🤖✨
