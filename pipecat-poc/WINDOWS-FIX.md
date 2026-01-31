# Pipecat CLI Issue - Windows Workaround

## Problem

The Pipecat CLI has a Unicode encoding issue on Windows that prevents it from running:
```
UnicodeEncodeError: 'charmap' codec can't encode characters
```

This is a known issue with Python CLI tools on Windows.

## Solutions

### Solution 1: Fix Python Encoding (Recommended)

Set environment variable to use UTF-8 encoding:

**PowerShell (Run as Administrator):**
```powershell
[System.Environment]::SetEnvironmentVariable('PYTHONIOENCODING', 'utf-8', 'User')
```

**Then restart PowerShell and try again:**
```powershell
python -m pipecatcloud --version
```

### Solution 2: Alternative Approach - Use Pipecat SDK Directly

Instead of using the CLI, we can use Pipecat's Python SDK directly in our bot code and deploy using Docker.

**Skip Pipecat Cloud CLI and use Docker directly:**

1. **Install Docker Desktop** (if not installed)
   - Download: https://www.docker.com/products/docker-desktop
   - Install and start Docker

2. **Build Docker Image Locally**
   ```powershell
   cd C:\Users\asus\Desktop\Speak\pipecat-poc
   docker build -t spanish-tutor .
   ```

3. **Run Locally First** (Test without cloud)
   ```powershell
   docker run -p 7860:7860 -e OPENAI_API_KEY=your-key-here spanish-tutor
   ```

### Solution 3: Use Alternative Voice Solution

Given the CLI issues, we could pivot to a simpler solution:

**Option A: Direct OpenAI Realtime API**
- Skip Pipecat entirely
- Use OpenAI Realtime API directly via WebSocket
- Simpler but requires handling WebRTC ourselves

**Option B: Use Twilio Voice**
- Mature, stable platform
- Good documentation
- Easier Windows setup
- Cost: ~$0.014/min (cheaper than OpenAI Realtime)

**Option C: Use ElevenLabs Conversational AI**
- Easy to use API
- High quality voices
- Good for language learning
- Cost: ~$0.10/min

## Recommended Path Forward

### Quick Test Option (5 minutes)

Try fixing the encoding first:

```powershell
# Fix encoding
[Environment]::SetEnvironmentVariable('PYTHONIOENCODING', 'utf-8', 'User')
[Environment]::SetEnvironmentVariable('PYTHONUTF8', '1', 'User')

# Restart PowerShell, then:
python -m pipecatcloud --version
```

### If That Fails - Docker Approach (15 minutes)

1. Install Docker Desktop
2. Build image locally
3. Test bot locally
4. Deploy to any cloud (Railway, Render, fly.io)

### If You Want to Move On - Skip Voice POC for Now

We can:
1. Continue building other features (frontend, analytics)
2. Come back to voice later with a different approach
3. Focus on text-based chat first (easier to implement)

## My Recommendation

**Try the encoding fix first** - it's quick and might just work.

If it doesn't work in 5 minutes, I suggest we:
1. **Skip the Pipecat Cloud CLI** for now
2. **Deploy the bot using Docker directly** to a simple cloud service
3. **Or temporarily skip voice** and build the frontend/other features first

This Windows encoding issue is a known problem with many Python CLIs, and we shouldn't let it block the entire project.

---

## Alternative: Simple Text Chat First

If you want to make progress while troubleshooting voice, we could:

1. **Build the frontend UI** with text-based chat
2. **Use OpenAI regular API** (not Realtime) for conversation
3. **Add voice later** once we resolve the CLI issues

This would give you a working MVP faster, and we can enhance it with voice afterward.

---

## What Do You Want to Do?

**A)** Try the encoding fix (5 min)  
**B)** Use Docker directly (skip CLI) (15 min)  
**C)** Skip voice POC, build frontend first (1-2 days)  
**D)** Switch to different voice solution (Twilio/ElevenLabs) (30 min)

Let me know which path you prefer, and I'll help you proceed!
