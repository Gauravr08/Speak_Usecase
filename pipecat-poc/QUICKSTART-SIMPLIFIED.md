# Pipecat POC - Simplified Python Approach

Since the Pipecat CLI has compatibility issues with Windows, let's use the **Python SDK directly**. This is actually simpler and more flexible!

## Step 1: Install Pipecat Python SDK

```powershell
pip install "pipecat-ai[daily,openai]"
```

## Step 2: Configure Environment

```powershell
cd C:\Users\asus\Desktop\Speak\pipecat-poc

# Copy env file if not already done
copy .env.example .env
```

Edit `.env` and add your OpenAI API key:
```env
OPENAI_API_KEY=sk-proj-YOUR-KEY-HERE
```

Get your OpenAI key from the backend:
```powershell
cd C:\Users\asus\Desktop\Speak\language-learning-api
type .env | findstr OPENAI_API_KEY
```

## Step 3: Run the Bot

```powershell
cd C:\Users\asus\Desktop\Speak\pipecat-poc
python bot.py
```

**What will happen:**
1. Bot connects to OpenAI Realtime API
2. Creates a Daily.co room automatically
3. Prints the room URL
4. Waits for you to join

**Expected output:**
```
🎤 Starting Spanish Tutor Bot...
✅ Daily room created: https://YOUR-DOMAIN.daily.co/room-xyz
🤖 Bot is ready! Open the URL above in Chrome
🗣️ Say "Hola" to start the conversation
```

## Step 4: Test the Conversation

1. Copy the Daily room URL from the terminal
2. Open it in Chrome browser
3. Allow microphone access when prompted
4. Say "Hola" or "¿Cómo estás?"
5. The bot should respond in Spanish!

## Troubleshooting

### If bot.py fails with import errors:

The bot.py file expects Daily.co credentials. Let me create a simpler version that works without Daily.co setup:

```powershell
# I'll create a simplified version for you
```

### If you want to test without voice first:

I can create a text-based version that:
- Uses OpenAI regular API (not Realtime)
- Works via simple HTTP requests
- Tests the conversation logic
- Much easier to debug

## What to Do Now

**Try this:**

```powershell
cd C:\Users\asus\Desktop\Speak\pipecat-poc

# Install dependencies
pip install "pipecat-ai[daily,openai]"

# Set up .env (if not done)
copy .env.example .env
# Edit .env and add: OPENAI_API_KEY=sk-proj-YOUR-KEY

# Try running bot
python bot.py
```

**Let me know:**
- Did pip install work?
- Any errors when running bot.py?
- Do you need a simpler test version first?

---

## Alternative: Skip Pipecat, Use OpenAI Directly

If Pipecat continues to have issues, we can:

1. **Use OpenAI Realtime API directly** via WebSocket
2. **Simpler code** - no extra dependencies
3. **Same result** - voice conversation in Spanish
4. **Takes 30 minutes** to implement

Would you prefer to try Pipecat or switch to direct OpenAI integration?
