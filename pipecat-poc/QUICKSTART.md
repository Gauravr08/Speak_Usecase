# 🚀 Quick Start Guide - Pipecat POC

## ⚡ 5-Minute Setup

### Prerequisites Checklist
- [ ] Python 3.10+ installed
- [ ] Docker Desktop running
- [ ] OpenAI API key ready
- [ ] Chrome/Edge browser

---

## Step 1: Get API Keys (5 minutes)

### 1.1 OpenAI API Key
1. Go to: https://platform.openai.com/api-keys
2. Click "Create new secret key"
3. Copy the key (starts with `sk-proj-...`)
4. Add $5-10 credit to your account

### 1.2 Pipecat Cloud Account
1. Go to: https://pipecat.daily.co
2. Sign up (free)
3. Verify email
4. You'll automatically get:
   - Pipecat API key
   - Daily.co integration (FREE voice minutes!)

---

## Step 2: Install Pipecat CLI (2 minutes)

```bash
# Install
pip install pipecatcloud

# Login (opens browser)
pipecat cloud auth login

# Verify
pipecat cloud auth whoami
```

---

## Step 3: Configure Project (1 minute)

```bash
cd C:\Users\asus\Desktop\Speak\pipecat-poc

# Create .env file
copy .env.example .env

# Edit .env and add your OpenAI API key
notepad .env
```

Add this line:
```
OPENAI_API_KEY=sk-proj-YOUR-KEY-HERE
```

---

## Step 4: Create OpenAI Secret in Pipecat Cloud

```bash
pipecat cloud secrets create openai-keys \
  --secret OPENAI_API_KEY=sk-proj-YOUR-KEY-HERE
```

---

## Step 5: Build & Deploy (5 minutes)

```bash
# Build Docker image
pipecat cloud docker build --agent spanish-tutor

# Push to Pipecat Cloud
pipecat cloud docker push spanish-tutor

# Deploy
pipecat cloud agent deploy spanish-tutor \
  --secret-set openai-keys
```

**Wait for:** "✅ Agent deployed successfully"

---

## Step 6: Start a Session & Test!

```bash
# Start the bot
pipecat cloud agent start spanish-tutor --use-daily
```

**You'll get output like:**
```
✅ Session started!

Room URL: https://daily.co/spanish-tutor-abc123?t=eyJhbG...

Copy this URL and open it in your browser!
```

### Test It!

**Option A: Quick Browser Test**
1. Copy the full URL (with `?t=...`)
2. Paste into Chrome
3. Click "Join Call"
4. Allow microphone
5. Say: **"Hola María"**
6. Bot responds! 🎉

**Option B: Test Client**
1. Open `test-client/index.html` in Chrome
2. Paste the room URL
3. Click "Start Conversation"
4. Talk to the bot!

---

## 🎯 Test Scenarios

### Test 1: Basic Greeting
**You:** "Hola"  
**Expected:** Bot greets you in Spanish

### Test 2: Start Conversation
**You:** "Quiero practicar español"  
**Expected:** Bot asks what you want to practice

### Test 3: Restaurant Scenario
**You:** "Quiero ordenar comida en un restaurante"  
**Expected:** Bot creates a restaurant scenario

### Test 4: Interruption
Start talking while bot is speaking  
**Expected:** Bot stops and listens to you

---

## 🐛 Troubleshooting

### "Agent not found"
```bash
# List agents
pipecat cloud agent list

# Redeploy
pipecat cloud agent deploy spanish-tutor --secret-set openai-keys
```

### "OpenAI error"
```bash
# Check secret
pipecat cloud secrets get openai-keys

# Update if needed
pipecat cloud secrets update openai-keys \
  --secret OPENAI_API_KEY=sk-proj-NEW-KEY
```

### "No audio"
- Use Chrome or Edge (best WebRTC support)
- Check microphone permissions
- Test at: https://test.daily.co

### "Session failed to start"
```bash
# Check logs
pipecat cloud agent get-logs spanish-tutor --tail

# Stop all sessions and retry
pipecat cloud agent stop spanish-tutor
pipecat cloud agent start spanish-tutor --use-daily
```

---

## 📊 Monitor Your Bot

### View Active Sessions
```bash
pipecat cloud agent get-sessions spanish-tutor
```

### View Logs (Real-time)
```bash
pipecat cloud agent get-logs spanish-tutor --tail
```

### Stop a Session
```bash
pipecat cloud agent stop spanish-tutor
```

---

## 💰 Cost Tracking

### Check Usage
```bash
# View your usage
pipecat cloud agent get spanish-tutor
```

**Expected costs for testing (10 minutes):**
- Pipecat Cloud: FREE (included)
- Daily.co: FREE (1:1 voice included)
- OpenAI Realtime: ~$0.60 ($0.06/min)

**Total: ~$0.60 for 10 minutes of testing**

---

## ✅ Success Checklist

After setup, you should be able to:

- [ ] Start a session with one command
- [ ] Get a Daily.co room URL
- [ ] Open URL in browser
- [ ] Talk to bot in Spanish
- [ ] Bot responds with natural voice
- [ ] Latency feels real-time (<1 second)
- [ ] Can interrupt bot mid-sentence
- [ ] Works on mobile browser too

---

## 🎉 Next Steps

Once working:

1. **Compare with your WebSocket implementation**
   - Audio quality
   - Latency
   - Reliability
   - Setup complexity

2. **Test on different devices**
   - Desktop browser
   - Mobile Safari
   - Mobile Chrome

3. **Integrate with your NestJS backend**
   - See main README.md for integration code
   - Add session tracking
   - Connect to your lessons database

4. **Customize the bot**
   - Edit `bot.py` system prompt
   - Add different scenarios
   - Connect to your lesson data

---

## 📞 Need Help?

**Pipecat Docs:** https://docs.pipecat.ai  
**Discord:** https://discord.gg/pipecat  
**Daily Support:** https://docs.daily.co

---

## 🚀 You're Ready!

Run this now:

```bash
cd C:\Users\asus\Desktop\Speak\pipecat-poc
pipecat cloud agent start spanish-tutor --use-daily
```

Then open the URL in your browser and say **"Hola"**! 🎉
