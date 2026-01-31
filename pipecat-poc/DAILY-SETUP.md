# Spanish Tutor Bot with Daily.co Integration

## What This Does

Creates a voice conversation bot using:
- **Daily.co** for WebRTC (video/audio rooms)
- **OpenAI Realtime API** for AI conversation
- **No Pipecat CLI needed** - uses Daily.co REST API directly

## Quick Start

### Step 1: Get Daily.co API Key

1. Go to https://dashboard.daily.co
2. Sign up for free account
3. Go to "Developers" → "API Keys"
4. Copy your API key

### Step 2: Configure Environment

```powershell
cd C:\Users\asus\Desktop\Speak\pipecat-poc
copy .env.example .env
```

Edit `.env` and add both keys:
```
OPENAI_API_KEY=sk-proj-YOUR-KEY-HERE
DAILY_API_KEY=YOUR-DAILY-KEY-HERE
```

### Step 3: Install Dependencies

```powershell
pip install aiohttp python-dotenv
```

### Step 4: Run Bot

```powershell
python daily-bot.py
```

### Step 5: Test

Open browser: `http://localhost:8080`

Click "Start Session" - it will:
1. Create a Daily.co room
2. Connect you to the room
3. Start voice conversation with AI tutor
4. Speak in Spanish!

## How It Works

```
┌─────────────┐
│  Browser    │ ← Daily.co WebRTC
│  (You)      │
└──────┬──────┘
       │
       ↓
┌──────────────────┐
│  Daily.co Room   │ ← Handles audio/video
└──────┬───────────┘
       │
       ↓
┌──────────────────┐
│  daily-bot.py    │ ← Manages rooms via API
└──────┬───────────┘
       │
       ↓
┌──────────────────┐
│  OpenAI          │ ← AI conversation
│  Realtime API    │
└──────────────────┘
```

## Features

✅ Real WebRTC audio/video via Daily.co  
✅ AI Spanish tutor with OpenAI  
✅ Simple REST API integration  
✅ No complex CLI setup  
✅ Works on Windows  
✅ Built-in web interface  

## Costs

- **Daily.co**: Free tier includes 10,000 participant minutes/month
- **OpenAI Realtime**: ~$0.06/minute

For 5-minute test: ~$0.30

## Next Steps

After testing works:
1. Integrate with your NestJS backend
2. Replace `daily-bot.py` logic with NestJS service
3. Use same Daily.co API calls from backend
4. Frontend connects directly to Daily.co rooms

## Troubleshooting

**"Error creating room"**
- Make sure DAILY_API_KEY is set in .env
- Check your Daily.co dashboard for account status

**"No audio"**
- Allow microphone permissions in browser
- Check browser console for errors
- Try Chrome (best WebRTC support)

**"Can't connect"**
- Make sure bot is running: `python daily-bot.py`
- Check http://localhost:8080 is accessible
- Look for errors in terminal

## Files

- `daily-bot.py` - Main bot with Daily.co integration
- `.env` - Your API keys (don't commit!)
- `.env.example` - Template

## Integration with Backend

Once this works, you can use the same Daily.co API calls in your NestJS `pipecat.service.ts`:

```typescript
// Create room
const response = await fetch('https://api.daily.co/v1/rooms', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${DAILY_API_KEY}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    properties: {
      max_participants: 2,
      exp: Math.floor(Date.now() / 1000) + 3600
    }
  })
});

const room = await response.json();
return room.url; // Return to frontend
```

Frontend then joins this room using Daily.co's JavaScript SDK!
