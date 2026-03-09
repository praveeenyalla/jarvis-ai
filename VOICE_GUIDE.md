# JARVIS Voice AI - Quick Start

## 🎤 Voice Interface with Natural Speech!

JARVIS now has two modes:

### 1. **Voice GUI Mode** (Recommended!)
Beautiful graphical interface with natural human-like voice

```bash
python jarvis_voice_gui.py
```

**Features:**
- 🎨 Modern dark-themed GUI
- 🎤 Voice input (click "START LISTENING")  
- 🗣️ Natural human-like voice (Microsoft Edge TTS)
- 💬 Text chat option
- 📊 Real-time status
- 🎯 Visual feedback

### 2. **Terminal Mode**
Classic command-line interface

```bash
python jarvis.py
```

---

## 🎨 GUI Interface Preview

![JARVIS GUI](C:/Users/Praveen/.gemini/antigravity/brain/2b35774a-d047-4f8b-b66f-e581e5d092ac/jarvis_gui_preview_1769667228213.png)

The GUI features:
- **Cyan blue JARVIS branding**
- **Status indicator** (Green = Ready, Orange = Listening/Processing, Blue = Speaking)
- **Conversation display** - User messages in green, JARVIS in cyan
- **Text input** - Type messages directly
- **Voice button** - Click to start/stop voice listening
- **Status button** - View AI statistics
- **Clear button** - Reset conversation

---

## 🗣️ Voice Quality

**Edge TTS** provides:
- ✅ Natural human-like speech
- ✅ Multiple voice options (male/female)
- ✅ Better pronunciation
- ✅ Clear, professional quality
- ✅ Free (no API costs!)

**Voices available:**
- `en-US-GuyNeural` - Male, natural (default)
- `en-US-AriaNeural` - Female, natural
- More voices in the code!

---

## 💬 How to Use

### Voice Mode
1. Click **"START LISTENING"** button
2. Speak your message clearly
3. JARVIS will respond with voice and text
4. Click **"STOP LISTENING"** when done

### Text Mode  
1. Type in the input box at the bottom
2. Press Enter or click **"SEND"**
3. JARVIS responds with voice and text

### Commands to Try
- "Hello JARVIS"
- "Status"
- "Research artificial intelligence"
- "Thank you"
- "What did we talk about?"

---

## ⚙️ Configuration

Edit `.env` file:

```env
# User name
USER_NAME=Sir

# Voice settings
TTS_ENABLED=true  # Enable voice output
STT_ENABLED=true  # Enable voice input

# Voice speed (150-200 recommended)
VOICE_RATE=175
```

---

## 🛠️ Troubleshooting

### "No audio output"
- Check your speakers/headphones
- Verify TTS_ENABLED=true in .env
- Make sure Windows Media Player works

### "Voice input not working"
- Check microphone permissions
- Verify STT_ENABLED=true in .env  
- Speak clearly and close to mic

### "GUI not opening"
- Make sure all dependencies installed: `pip install -r requirements.txt`
- Check Python version (3.8+)

---

## 🎯 Tips for Best Experience

1. **Use headphones** - Prevents JARVIS from hearing himself
2. **Speak clearly** - Natural pace, clear pronunciation
3. **Quiet environment** - Reduces background noise
4. **Test with text first** - Verify AI is working
5. **Adjust voice rate** - Edit VOICE_RATE in .env

---

## 🆚 Comparison

| Feature | Terminal Mode | Voice GUI Mode |
|---------|--------------|----------------|
| Interface | Text-based | Graphical |
| Voice Quality | Basic (pyttsx3) | Natural (Edge TTS) |
| Voice Input | ❌ | ✅ |
| Visual Feedback | Minimal | Full |
| Status Display | Text | Visual |
| Best For | Quick commands | Full conversations |

---

## 🚀 Next Steps

**Try the Voice GUI now:**

```bash
python jarvis_voice_gui.py
```

Then click "START LISTENING" and say "Hello JARVIS"!

---

**Enjoy your voice-enabled AI assistant!** 🎉
