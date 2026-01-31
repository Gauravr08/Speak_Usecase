# 🚀 Pipecat Cloud Deployment Guide

## Spanish Tutor Voice Bot - Complete Setup

This guide walks you through deploying the Spanish Tutor bot to Pipecat Cloud.

---

## ✅ Prerequisites Completed

You've already done:
- [x] Pipecat CLI installed (`pipecatcloud`)
- [x] Authenticated with Pipecat Cloud (`pipecatcloud auth login`)
- [x] Docker installed

---

## 📋 Step-by-Step Deployment

### Step 1: Get API Keys

You need these API keys (get free tiers from each service):

| Service | Purpose | Sign Up |
|---------|---------|---------|
| **OpenAI** | LLM (GPT-4o-mini) + TTS | [platform.openai.com](https://platform.openai.com/api-keys) |
| **Deepgram** | Speech-to-Text | [console.deepgram.com](https://console.deepgram.com/signup) |
| **Cartesia** (optional) | High-quality TTS | [play.cartesia.ai](https://play.cartesia.ai/sign-up) |

### Step 2: Update .env File

Edit `pipecat-poc\.env` and add your API keys:

```env
OPENAI_API_KEY=sk-proj-your-key-here
DEEPGRAM_API_KEY=your-deepgram-key-here
CARTESIA_API_KEY=your-cartesia-key-here  # Optional
```

### Step 3: Upload Secrets to Pipecat Cloud

```powershell
cd C:\Users\asus\Desktop\Speak\pipecat-poc
pipecatcloud secrets set spanish-tutor-secrets --file .env --skip
```

Verify secrets were created:
```powershell
pipecatcloud secrets list spanish-tutor-secrets
```

### Step 4: Update Docker Hub Username

Edit `pcc-deploy.toml` and replace `YOUR_DOCKERHUB_USERNAME`:

```toml
image = "YOUR_DOCKERHUB_USERNAME/spanish-tutor:0.1"
```

Example: If your Docker Hub username is `johndev`:
```toml
image = "johndev/spanish-tutor:0.1"
```

### Step 5: Login to Docker Hub

```powershell
docker login
```

Enter your Docker Hub username and password when prompted.

### Step 6: Build and Push Docker Image

```powershell
cd C:\Users\asus\Desktop\Speak\pipecat-poc
pipecatcloud docker build-push spanish-tutor --registry dockerhub -u YOUR_DOCKERHUB_USERNAME -v 0.1
```

This builds the image for `linux/arm64` and pushes to Docker Hub.

### Step 7: Deploy to Pipecat Cloud

```powershell
pipecatcloud deploy
```

The CLI will read `pcc-deploy.toml` and deploy your agent.

### Step 8: Test Your Bot

1. Open [Pipecat Cloud Dashboard](https://pipecat.daily.co/)
2. Select your `spanish-tutor` agent
3. Click **Sandbox**
4. Allow microphone access
5. Click **Connect**
6. Say "¡Hola!" to test

---

## 🔧 Quick Command Summary

```powershell
# Navigate to project
cd C:\Users\asus\Desktop\Speak\pipecat-poc

# Update secrets (after editing .env)
pipecatcloud secrets set spanish-tutor-secrets --file .env --skip

# Build and push Docker image
pipecatcloud docker build-push spanish-tutor -u YOUR_DOCKERHUB_USERNAME -v 0.1

# Deploy to Pipecat Cloud
pipecatcloud deploy

# Check deployment status
pipecatcloud agent status spanish-tutor

# View logs (after connecting)
# Check dashboard at https://pipecat.daily.co/
```

---

## 🐛 Troubleshooting

### "Image / repository URL is required"
→ Make sure `pcc-deploy.toml` has the correct `image` field with your Docker Hub username.

### "Secret set not found"
→ Run `pipecatcloud secrets list` to see available secret sets.
→ Create secrets: `pipecatcloud secrets set spanish-tutor-secrets --file .env`

### Docker build fails
→ Make sure Docker Desktop is running
→ Run `docker login` first

### Bot doesn't respond
→ Check the dashboard logs
→ Verify your API keys are correct in secrets
→ Ensure Deepgram key is set (required for STT)

---

## 📁 Project Structure

```
pipecat-poc/
├── bot.py              # Main bot code (required name!)
├── pyproject.toml      # Python dependencies for uv
├── uv.lock             # Locked dependencies
├── Dockerfile          # Uses dailyco/pipecat-base
├── pcc-deploy.toml     # Deployment configuration
├── .env                # API keys (for secrets upload)
└── DEPLOY.md           # This guide
```

---

## 🔗 Useful Links

- [Pipecat Cloud Dashboard](https://pipecat.daily.co/)
- [Pipecat Documentation](https://docs.pipecat.ai/)
- [Pipecat Cloud Secrets](https://docs.pipecat.ai/deployment/pipecat-cloud/fundamentals/secrets)
- [Pipecat Cloud Deployment](https://docs.pipecat.ai/deployment/pipecat-cloud/fundamentals/deploy)

---

## 🎉 Next Steps After Deployment

Once your bot is working:

1. **Integrate with your NestJS backend** - Create API endpoints to start/stop sessions
2. **Connect to your Next.js frontend** - Build a web client using Pipecat's RTVI protocol
3. **Add lesson tracking** - Store session data in MongoDB

See the main project documentation for integration details.
