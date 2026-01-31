# Pipecat Cloud Deployment Guide

## Why Pipecat Cloud?

✅ **NO CREDIT CARD REQUIRED** - Free tier for testing  
✅ **Daily.co rooms included** - Pipecat Cloud provides Daily.co automatically  
✅ **Simple deployment** - One command deployment  
✅ **Production-grade infrastructure** - WebRTC, scaling, monitoring included  

---

## Quick Start (5 Minutes)

### 1. Install Pipecat Cloud CLI

Already installed! ✅
```bash
pip install pipecatcloud
```

### 2. Login to Pipecat Cloud

```bash
pipecatcloud auth login
```

This will open your browser to authenticate.

### 3. Deploy the Bot

```bash
cd C:\Users\asus\Desktop\Speak\pipecat-poc
pipecatcloud deploy cloud-bot.py
```

### 4. Get Your Room URL

After deployment, you'll get a URL like:
```
https://pipecat.example/room/abc123
```

Share this with users to test the voice bot!

---

## Environment Variables

Pipecat Cloud automatically provides:
- `DAILY_ROOM_URL` - Daily.co room URL
- `DAILY_TOKEN` - Authentication token

You need to configure in Pipecat Cloud dashboard:
- `OPENAI_API_KEY` - Your OpenAI API key

### Setting Environment Variables

Option 1 - CLI:
```bash
pipecatcloud env set OPENAI_API_KEY=sk-proj-...
```

Option 2 - Dashboard:
1. Go to https://pipecat.cloud
2. Select your bot
3. Go to Settings → Environment Variables
4. Add: `OPENAI_API_KEY` = `sk-proj-...`

---

## Testing the Bot

### Option A: Use Pipecat's Web Client

1. Deploy bot: `pipecatcloud deploy cloud-bot.py`
2. Get room URL from deployment output
3. Open room URL in browser
4. Allow microphone access
5. Start speaking in Spanish!

### Option B: Use Our Custom Client

1. Update `client.html` with your Pipecat room URL
2. Open `client.html` in browser
3. Click "Connect to Bot"
4. Start speaking!

---

## Architecture with Pipecat Cloud

```
User's Browser
    ↓
    ↓ WebRTC (audio)
    ↓
Daily.co Room (provided by Pipecat Cloud)
    ↓
    ↓ Audio stream
    ↓
Your Bot (cloud-bot.py running on Pipecat Cloud)
    ↓
    ↓ Text processing
    ↓
OpenAI API (gpt-4o-mini + TTS)
    ↓
    ↓ Audio response
    ↓
User hears Spanish tutor
```

### What Pipecat Cloud Provides:

1. **Daily.co Rooms** - Automatic WebRTC room creation (normally requires credit card!)
2. **Hosting** - Runs your bot code
3. **Scaling** - Handles multiple concurrent sessions
4. **Monitoring** - Dashboard with metrics
5. **Free Tier** - Generous limits for testing

---

## Commands Reference

### Authentication
```bash
# Login
pipecatcloud auth login

# Check auth status
pipecatcloud auth status

# Logout
pipecatcloud auth logout
```

### Deployment
```bash
# Deploy bot
pipecatcloud deploy cloud-bot.py

# List deployments
pipecatcloud list

# Get deployment info
pipecatcloud info <deployment-id>

# View logs
pipecatcloud logs <deployment-id>

# Delete deployment
pipecatcloud delete <deployment-id>
```

### Environment Variables
```bash
# Set environment variable
pipecatcloud env set KEY=value

# List environment variables
pipecatcloud env list

# Delete environment variable
pipecatcloud env delete KEY
```

---

## Troubleshooting

### "Authentication failed"
```bash
pipecatcloud auth logout
pipecatcloud auth login
```

### "OPENAI_API_KEY not set"
Make sure you've configured it:
```bash
pipecatcloud env set OPENAI_API_KEY=sk-proj-cy4itJDx...
```

### "Module not found" errors
The `requirements.txt` should be in the same directory as `cloud-bot.py`.

Pipecat Cloud will automatically install dependencies from `requirements.txt`.

### Bot not responding
Check logs:
```bash
pipecatcloud logs <deployment-id>
```

Look for errors in the output.

---

## Cost Comparison

### Pipecat Cloud (Recommended for Testing)
- **Free tier**: Generous limits
- **No credit card**: Required only when exceeding free tier
- **Includes**: Daily.co rooms, hosting, scaling
- **Perfect for**: Testing, POC, small apps

### Self-Hosted Daily.co (What we tried before)
- **Free tier**: 10,000 min/month
- **Credit card**: **REQUIRED even for free tier** ❌
- **Includes**: Only Daily.co rooms
- **Hosting**: You manage yourself
- **Perfect for**: Large-scale production apps

### Cost for This POC

With Pipecat Cloud:
- Pipecat Cloud: **$0** (free tier)
- OpenAI API: ~$0.30 for 5 minutes of testing
- **Total: ~$0.30**

With Self-Hosted:
- Daily.co: $0 (but requires credit card ❌)
- Server hosting: $5-10/month
- OpenAI API: ~$0.30
- **Total: ~$5-10/month** (plus credit card requirement)

---

## Next Steps After Testing

Once bot works with Pipecat Cloud:

### 1. Integrate with NestJS Backend

Update `pipecat.service.ts` to call Pipecat Cloud API:
```typescript
async startSession(lessonId: string, userId: string) {
  // Call Pipecat Cloud API to create bot instance
  const response = await axios.post('https://api.pipecat.cloud/sessions', {
    botId: 'your-bot-id',
    metadata: { lessonId, userId }
  });
  
  return response.data.roomUrl; // Daily.co room URL
}
```

### 2. Build Frontend

Next.js app that:
- Shows lesson list
- Calls backend API to start session
- Gets Daily.co room URL
- Embeds Daily.co iframe or uses Daily.co React SDK
- User talks to Spanish tutor!

### 3. Add Session Tracking

Backend tracks:
- Session start/end times
- Transcripts (get from Daily.co API)
- User progress
- AI feedback

---

## Pipecat Cloud vs Local Development

| Feature | Pipecat Cloud | Local Dev |
|---------|--------------|-----------|
| Daily.co Credit Card | ❌ Not required | ✅ Required |
| Setup Time | 5 minutes | Hours |
| Infrastructure | Managed | DIY |
| Scaling | Automatic | Manual |
| Cost (Testing) | Free | Free (after credit card) |
| Best For | Testing, POC | None (use Pipecat Cloud!) |

**Recommendation**: Use Pipecat Cloud for testing, then decide on production infrastructure.

---

## Support

- **Pipecat Docs**: https://docs.pipecat.ai
- **Pipecat Discord**: https://discord.gg/pipecat
- **Daily.co Docs**: https://docs.daily.co

---

## Summary

To test voice bot **without credit card**:

1. Login: `pipecatcloud auth login`
2. Set API key: `pipecatcloud env set OPENAI_API_KEY=sk-proj-...`
3. Deploy: `pipecatcloud deploy cloud-bot.py`
4. Test: Open room URL in browser
5. Speak: Start conversation in Spanish!

**No credit card. No complex setup. Just works!** ✨
