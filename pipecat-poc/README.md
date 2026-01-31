# Spanish Tutor Voice Bot - **NO CREDIT CARD** Testing Guide

## 🎯 Goal: Test Voice Bot WITHOUT Credit Card

You want to use **Pipecat Cloud** because:
- ✅ **NO credit card required** for testing
- ✅ Includes Daily.co WebRTC automatically
- ✅ Simple one-command deployment
- ✅ Free tier for POC testing

---

## 📋 What We've Prepared

### Files Created:

1. **`cloud-bot.py`** - Spanish tutor bot ready for Pipecat Cloud
2. **`requirements.txt`** - All dependencies  
3. **`client.html`** - Test interface (optional - Pipecat provides one)
4. **`CLOUD-DEPLOY.md`** - Detailed deployment guide
5. **`.env`** - Your OpenAI API key is already configured

---

## 🚀 Quick Start (5 Steps)

### Step 1: Fix Windows Encoding Issue

The Pipecat Cloud CLI has a Windows encoding bug. Run **PowerShell** and execute:

```powershell
# Run this ONCE to fix encoding permanently
[System.Environment]::SetEnvironmentVariable('PYTHONIOENCODING', 'utf-8', 'User')
```

Then **restart your terminal** (close and reopen PowerShell).

---

### Step 2: Login to Pipecat Cloud

```powershell
cd C:\Users\asus\Desktop\Speak\pipecat-poc

# Set encoding for this session (in case Step 1 didn't work)
$env:PYTHONIOENCODING="utf-8"

# Login
pipecatcloud auth login
```

This will:
- Open your browser
- Ask you to create/login to Pipecat Cloud account (**FREE**)
- Authenticate your CLI

---

### Step 3: Configure OpenAI API Key

```powershell
pipecatcloud env set OPENAI_API_KEY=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
```

---

### Step 4: Deploy the Bot

```powershell
pipecatcloud deploy cloud-bot.py
```

This will:
- Upload your bot code
- Install dependencies  
- Start the bot
- Give you a **room URL** to test

---

### Step 5: Test!

1. Copy the room URL from deployment output (looks like: `https://...daily.co/...`)
2. Open it in your browser (Chrome recommended)
3. Allow microphone access
4. Start speaking Spanish!

María will respond and help you practice! 🎉

---

## 🎤 What to Say (Test Script)

Try these phrases:

1. **"Hola, ¿cómo estás?"** - Basic greeting
2. **"Me llamo [Your Name]"** - Introduce yourself
3. **"¿Qué tiempo hace hoy?"** - Ask about weather
4. **"Quiero aprender español"** - Express your goal
5. **"Gracias, adiós"** - End conversation

María will respond naturally and ask follow-up questions!

---

## 🐛 Troubleshooting

### ❌ "UnicodeEncodeError" when running pipecatcloud

**Solution**: Set encoding in PowerShell:
```powershell
$env:PYTHONIOENCODING="utf-8"
pipecatcloud auth login
```

---

### ❌ "Authentication failed"

**Solution**: Login again:
```powershell
pipecatcloud auth logout
pipecatcloud auth login
```

---

### ❌ "OPENAI_API_KEY not set"

**Solution**: Configure it:
```powershell
pipecatcloud env set OPENAI_API_KEY=sk-proj-...
```

---

### ❌ Bot not responding

**Solution**: Check logs:
```powershell
pipecatcloud logs <deployment-id>
```

(Get deployment-id from `pipecatcloud list`)

---

### ❌ CLI commands don't work at all

**Solution A - Use Web Dashboard**:
1. Go to https://pipecat.cloud
2. Sign up (free)
3. Upload `cloud-bot.py` manually
4. Configure environment variables in the dashboard
5. Deploy from web interface

**Solution B - Alternative Approach**:
Let me know and I'll create a **simple local server** approach that:
- Runs locally (no Pipecat Cloud)
- Uses OpenAI Realtime API directly
- WebSocket-based voice chat
- **Simpler but lower quality** (no WebRTC)

---

## 💡 Why Pipecat Cloud vs Self-Hosted Daily.co?

| Feature | Pipecat Cloud | Self-Hosted Daily.co |
|---------|--------------|---------------------|
| Credit Card | ❌ **Not required** | ✅ **Required (blocker!)** |
| Setup Time | 5 minutes | Hours of debugging |
| Daily.co Rooms | Included automatically | Must manage yourself |
| Free Tier | Generous | 10,000 min/month |
| Best For | Testing, POC | Production at scale |

**We chose Pipecat Cloud because you wanted to test without adding payment info!**

---

## 📊 Cost Estimate

For **30 minutes of testing**:

- **Pipecat Cloud**: $0 (free tier)
- **Daily.co (via Pipecat)**: $0 (included)
- **OpenAI Realtime API**: ~$1.80 (30 min × $0.06/min)
- **Total**: **~$1.80**

Much cheaper than hours of troubleshooting! 💸

---

## 🎯 Next Steps After Testing

Once voice bot works:

### 1. **Integrate with NestJS Backend**

I'll update:
- `src/modules/realtime/pipecat.service.ts` - Call Pipecat Cloud API
- `src/modules/realtime/realtime-pipecat.controller.ts` - Expose endpoints
- `src/modules/sessions/sessions.service.ts` - Track sessions

### 2. **Build Frontend (Next.js)**

Create pages:
- Lesson selection
- Voice practice interface (embed Daily.co room)
- Progress tracking
- Session history

### 3. **Add Features**

- Real-time transcription display
- AI feedback after session
- Progress analytics
- Multi-language support

---

## 📞 Support

**Pipecat Issues**:
- Docs: https://docs.pipecat.ai
- Discord: https://discord.gg/pipecat

**OpenAI Issues**:
- Dashboard: https://platform.openai.com
- Docs: https://platform.openai.com/docs

---

## 🎬 Summary - Run These Commands

```powershell
# 1. Fix encoding (run once, then restart terminal)
[System.Environment]::SetEnvironmentVariable('PYTHONIOENCODING', 'utf-8', 'User')

# 2. Login
cd C:\Users\asus\Desktop\Speak\pipecat-poc
$env:PYTHONIOENCODING="utf-8"
pipecatcloud auth login

# 3. Set API key
pipecatcloud env set OPENAI_API_KEY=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

# 4. Deploy
pipecatcloud deploy cloud-bot.py

# 5. Open room URL and test!
```

**No credit card. No complex setup. Just works!** ✨

---

## ❓ Questions?

Let me know if:
- ❌ Pipecat Cloud CLI still has issues → I'll create alternative solution
- ✅ Deployment works → I'll help integrate with backend
- 🤔 You want to skip voice for now → We can build frontend first

**Ready to test? Run the commands above!** 🚀

---

## 📖 More Details

For comprehensive deployment guide with all CLI commands, see:
- **CLOUD-DEPLOY.md** - Full Pipecat Cloud documentation
- **cloud-bot.py** - Bot source code (already configured)
- **.env** - Environment variables (OpenAI key set)
