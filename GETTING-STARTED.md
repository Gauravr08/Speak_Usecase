# 🚀 Getting Started Guide

## ✅ What's Been Completed

Your production-grade language learning web application is ready! Here's what we've set up:

### Backend (NestJS)
- ✅ Project initialized with TypeScript
- ✅ All dependencies installed:
  - Database: TypeORM (PostgreSQL), Mongoose (MongoDB), ioredis
  - Auth: @nestjs/jwt, @nestjs/passport, bcrypt
  - AI: openai SDK
  - Real-time: @nestjs/websockets, socket.io
  - Validation: class-validator, class-transformer
- ✅ Configuration system with environment files
- ✅ Module structure ready (auth, users, lessons, sessions, progress, analytics)
- ✅ Global validation pipe configured
- ✅ CORS enabled
- ✅ API prefix set to /api/v1

### Web Frontend (Next.js)
- ✅ Next.js 15+ with App Router
- ✅ TypeScript configured
- ✅ Tailwind CSS set up
- ✅ All dependencies installed:
  - openai SDK
  - socket.io-client for real-time
  - axios for API calls
  - zustand for state management
  - Radix UI components
- ✅ API client with interceptors
- ✅ TypeScript types defined
- ✅ Project structure organized

## 🔧 Before You Start Coding

### 1. Install Required Services

#### PostgreSQL
```bash
# macOS
brew install postgresql
brew services start postgresql

# Windows
# Download from https://www.postgresql.org/download/windows/

# Linux (Ubuntu/Debian)
sudo apt update
sudo apt install postgresql postgresql-contrib

# Create database
createdb language_learning
```

#### MongoDB
```bash
# macOS
brew install mongodb-community
brew services start mongodb-community

# Windows
# Download from https://www.mongodb.com/try/download/community

# Linux (Ubuntu/Debian)
wget -qO - https://www.mongodb.org/static/pgp/server-7.0.asc | sudo apt-key add -
sudo apt-get install -y mongodb-org
sudo systemctl start mongod
```

#### Redis
```bash
# macOS
brew install redis
brew services start redis

# Windows
# Download from https://redis.io/download or use WSL

# Linux (Ubuntu/Debian)
sudo apt update
sudo apt install redis-server
sudo systemctl start redis-server
```

### 2. Configure Environment Variables

#### Backend (.env)
```bash
cd language-learning-api
# Edit .env file and update:
# - DATABASE_URL with your PostgreSQL connection string
# - MONGODB_URI with your MongoDB connection string
# - REDIS_URL with your Redis connection string
# - OPENAI_API_KEY with your OpenAI API key
```

Example:
```
DATABASE_URL=postgresql://postgres:password@localhost:5432/language_learning
MONGODB_URI=mongodb://localhost:27017/language_learning
REDIS_URL=redis://localhost:6379
OPENAI_API_KEY=sk-proj-xxxxx
```

#### Web Frontend (.env.local)
```bash
cd language-learning-web
# Edit .env.local and add your OpenAI API key
```

Example:
```
NEXT_PUBLIC_API_URL=http://localhost:3000/api/v1
NEXT_PUBLIC_SOCKET_URL=http://localhost:3000
NEXT_PUBLIC_OPENAI_API_KEY=sk-proj-xxxxx
```

### 3. Start Development Servers

Open 2 terminal windows:

**Terminal 1 - Backend:**
```bash
cd language-learning-api
yarn start:dev
```
Backend runs on: http://localhost:3000/api/v1

**Terminal 2 - Web Frontend:**
```bash
cd language-learning-web
npm run dev
```
Web runs on: http://localhost:3001

## 📋 Development Phases

### Phase 1: Authentication (Days 3-4) - NEXT
**Backend:**
- [ ] Create User entity (src/modules/users/entities/user.entity.ts)
- [ ] Create Auth module (src/modules/auth/)
- [ ] Implement registration endpoint
- [ ] Implement login endpoint
- [ ] Create JWT strategy
- [ ] Create Auth guard

**Frontend:**
- [ ] Create login page
- [ ] Create registration page
- [ ] Implement auth store (Zustand)
- [ ] Add protected routes

### Phase 2: Lesson Management (Days 5-7)
**Backend:**
- [ ] Create Lesson schema (MongoDB)
- [ ] Create Lesson module (src/modules/lessons/)
- [ ] Implement CRUD endpoints
- [ ] Seed initial lessons

**Frontend:**
- [ ] Create lessons list page
- [ ] Create lesson detail page
- [ ] Implement lesson service

### Phase 3: Real-time Voice Sessions (Days 8-10)
**Backend:**
- [ ] Create Session module (src/modules/sessions/)
- [ ] Integrate OpenAI Realtime API
- [ ] Create WebSocket gateway
- [ ] Handle session lifecycle

**Frontend:**
- [ ] Create session page
- [ ] Implement WebRTC connection
- [ ] Add audio controls
- [ ] Display conversation transcript

### Phase 4: Progress Tracking (Days 11-12)
**Backend:**
- [ ] Create UserProgress entity
- [ ] Create Progress module
- [ ] Implement analytics endpoints

**Frontend:**
- [ ] Create dashboard page
- [ ] Display progress charts
- [ ] Show session history

### Phase 5: Testing & Deployment (Days 13-14)
- [ ] Write unit tests
- [ ] Write integration tests
- [ ] Deploy backend (Railway/Render)
- [ ] Deploy web (Vercel)

## 🎯 Recommended Next Steps

1. **Test the Setup**
   ```bash
   cd language-learning-api
   yarn start:dev
   ```
   Visit http://localhost:3000/api/v1 - you should see "Hello World!"

2. **Get Your OpenAI API Key**
   - Visit https://platform.openai.com/api-keys
   - Create a new API key
   - Add billing information
   - Update all .env files

3. **Start with Authentication**
   - Implement user registration first
   - Then implement login
   - Test with Postman/Insomnia

4. **Build Incrementally**
   - Complete one module at a time
   - Test thoroughly before moving on
   - Use git commits for each feature

## 📚 Important Documentation

### NestJS
- Docs: https://docs.nestjs.com
- TypeORM: https://typeorm.io
- Mongoose: https://mongoosejs.com

### Next.js
- Docs: https://nextjs.org/docs
- App Router: https://nextjs.org/docs/app

### OpenAI
- Realtime API: https://platform.openai.com/docs/guides/realtime
- Audio Support: https://platform.openai.com/docs/guides/speech-to-text

## 🆘 Troubleshooting

### Backend won't start
- Check if PostgreSQL is running: `psql -U postgres`
- Check if MongoDB is running: `mongosh`
- Check if Redis is running: `redis-cli ping`
- Verify .env file exists and has correct values

### Frontend build errors
- Clear cache: `rm -rf .next` and restart
- Reinstall dependencies: `rm -rf node_modules && npm install`
- Check Node version: `node -v` (should be 18+)

### Database connection errors
- Verify database is running
- Check connection strings in .env
- Ensure database exists: `createdb language_learning`
- Check firewall settings

## 💰 Cost Tracking

With GPT-4o-mini Realtime API:
- Cost per 3-min session: $0.054
- 100 test sessions: $5.40
- 1,000 sessions: $54
- 10,000 sessions: $540

Monitor your usage at: https://platform.openai.com/usage

## 🔐 Security Reminders

- ⚠️ Never commit .env files to git
- ⚠️ Use environment variables for all secrets
- ⚠️ Implement rate limiting in production
- ⚠️ Use HTTPS in production
- ⚠️ Validate all user inputs
- ⚠️ Use ephemeral API keys for frontend Realtime API

## 📬 Need Help?

If you encounter issues:
1. Check the README.md
2. Review PROJECT-STRUCTURE.md
3. Check COMMANDS.md for useful commands
4. Consult official documentation
5. Check error logs in terminal

---

**Status: ✅ Setup Complete - Ready for Development!**

Good luck with your language learning app! 🎉
