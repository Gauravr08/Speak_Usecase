# Language Learning App - Speak.com Clone

Production-grade AI-powered language learning web application using GPT-4o-mini Realtime API.

## Architecture Overview

**Option A: Fast Launch** (Selected for MVP)
- Frontend → GPT-4o-mini Realtime API → User
- Cost: $0.054/session ($3,564/month for 22k users)
- Time to market: 1-2 weeks

## Project Structure

```
Speak/
├── language-learning-api/     # NestJS Backend
└── language-learning-web/     # Next.js Web App
```

## Tech Stack

### Backend (NestJS)
- **Framework**: NestJS with TypeScript
- **Databases**: 
  - PostgreSQL (user data, progress)
  - MongoDB (lesson content)
  - Redis (sessions, caching)
- **AI Integration**: OpenAI GPT-4o-mini Realtime API
- **Real-time**: Socket.io for WebSocket connections
- **Authentication**: JWT with Passport

### Frontend Web (Next.js)
- **Framework**: Next.js 15+ with App Router
- **Styling**: Tailwind CSS
- **State Management**: Zustand
- **API Client**: Axios
- **Real-time**: Socket.io-client
- **AI**: OpenAI SDK for Realtime API

## Getting Started

### Prerequisites
- Node.js 18+ and Yarn
- PostgreSQL 14+
- MongoDB 6+
- Redis 7+
- OpenAI API Key

### 1. Backend Setup

```bash
cd language-learning-api

# Install dependencies (already done)
# yarn install

# Configure environment
cp .env.example .env
# Edit .env and add your credentials:
# - DATABASE_URL
# - MONGODB_URI
# - REDIS_URL
# - OPENAI_API_KEY

# Start development server
yarn start:dev
```

Backend will run on: `http://localhost:3000/api/v1`

### 2. Web Frontend Setup

```bash
cd language-learning-web

# Install dependencies (already done)
# npm install

# Configure environment
cp .env.example .env.local
# Edit .env.local:
# - NEXT_PUBLIC_API_URL=http://localhost:3000/api/v1
# - NEXT_PUBLIC_OPENAI_API_KEY=your-key

# Start development server
npm run dev
```

Web app will run on: `http://localhost:3001`

## Environment Variables

### Backend (.env)
```
NODE_ENV=development
PORT=3000
API_PREFIX=api/v1

DATABASE_URL=postgresql://user:password@localhost:5432/language_learning
MONGODB_URI=mongodb://localhost:27017/language_learning
REDIS_URL=redis://localhost:6379

JWT_SECRET=your-secret-key
OPENAI_API_KEY=sk-proj-xxxxx
OPENAI_MODEL=gpt-4o-mini-realtime-preview
```

### Web Frontend (.env.local)
```
NEXT_PUBLIC_API_URL=http://localhost:3000/api/v1
NEXT_PUBLIC_SOCKET_URL=http://localhost:3000
NEXT_PUBLIC_OPENAI_API_KEY=sk-proj-xxxxx
```

## Backend Module Structure

```
src/
├── modules/
│   ├── auth/           # JWT authentication
│   ├── users/          # User management & profiles
│   ├── lessons/        # Lesson content & scenarios
│   ├── sessions/       # Real-time voice session orchestration
│   ├── progress/       # User progress & analytics
│   └── analytics/      # Usage metrics
├── config/             
│   ├── app.config.ts
│   ├── database.config.ts
│   ├── jwt.config.ts
│   └── openai.config.ts
├── common/
│   ├── guards/         # Auth guards
│   ├── interceptors/   # Logging, transformations
│   ├── decorators/     # Custom decorators
│   └── filters/        # Exception filters
└── main.ts
```

## Key Features to Implement

### Phase 1: Core Setup ✅
- [x] NestJS backend initialization
- [x] Next.js web frontend
- [x] Environment configuration
- [x] Database configuration

### Phase 2: Authentication (Next)
- [ ] User registration & login
- [ ] JWT token generation
- [ ] Password hashing with bcrypt
- [ ] Auth guards and decorators

### Phase 3: Lesson Management
- [ ] Lesson CRUD operations
- [ ] Roleplay scenarios
- [ ] Free talk mode
- [ ] Grammar lessons

### Phase 4: Real-time Voice Sessions
- [ ] OpenAI Realtime API integration
- [ ] Session management
- [ ] Audio streaming
- [ ] Conversation state handling

### Phase 5: Progress Tracking
- [ ] Session recording
- [ ] Mistake analysis
- [ ] Performance metrics
- [ ] Learning insights

### Phase 6: Advanced Features
- [ ] Personalized curriculum
- [ ] Pronunciation feedback
- [ ] Vocabulary builder
- [ ] Gamification

## API Endpoints (To Be Implemented)

### Authentication
- `POST /api/v1/auth/register` - User registration
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/refresh` - Refresh token

### Lessons
- `GET /api/v1/lessons` - Get all lessons
- `GET /api/v1/lessons/:id` - Get lesson by ID
- `POST /api/v1/lessons` - Create lesson (admin)

### Sessions
- `POST /api/v1/sessions/start` - Start real-time session
- `POST /api/v1/sessions/complete` - Complete session
- `GET /api/v1/sessions/history` - Get session history

### Progress
- `GET /api/v1/progress` - Get user progress
- `GET /api/v1/progress/stats` - Get statistics

## Cost Analysis

### Per 3-Minute Session
- GPT-4o-mini Realtime API: **$0.054**
- Audio tokens: ~12,000 tokens (6k input + 6k output)
- System prompt overhead: ~1,300 tokens

### Monthly Cost (22,000 users, 3 sessions each)
- Total sessions: 66,000
- **Total cost: $3,564/month**
- Per user: ~$0.16/month

## Development Roadmap

### Week 1: Foundation
- Day 1-2: Project setup ✅
- Day 3-4: Authentication system
- Day 5-7: Lesson management

### Week 2: Core Features
- Day 8-10: OpenAI Realtime integration
- Day 11-12: Session management
- Day 13-14: Progress tracking

### Week 3: Polish & Testing
- Day 15-17: Frontend UI/UX
- Day 18-19: Testing & bug fixes
- Day 20-21: Deployment & launch

## Database Schema

### PostgreSQL Tables
- **users**: User accounts and profiles
- **user_progress**: Learning progress and session history
- **subscriptions**: Payment and subscription info

### MongoDB Collections
- **lessons**: Lesson content and scenarios
- **conversation_logs**: Full conversation transcripts
- **feedback**: AI-generated feedback per session

## Deployment

### Backend (Recommended: Railway/Render)
```bash
# Build
yarn build

# Deploy to Railway
railway up
```

### Web (Vercel)
```bash
# Deploy
vercel --prod
```

## Monitoring & Observability

### Recommended Tools
- **Error Tracking**: Sentry
- **Logging**: Winston + CloudWatch
- **Metrics**: Prometheus + Grafana
- **Cost Tracking**: OpenAI Dashboard

## Security Considerations

- Never expose OpenAI API keys in frontend
- Use ephemeral API keys for Realtime sessions
- Implement rate limiting (already configured)
- Validate all user inputs
- Use HTTPS in production
- Implement CORS properly

## Quick Start Commands

```bash
# Terminal 1 - Start Backend
cd language-learning-api && yarn start:dev

# Terminal 2 - Start Web Frontend
cd language-learning-web && npm run dev
```

## License

MIT

## Contributors

Built with OpenCode
