# Project Structure

## Complete Directory Tree

```
Speak/
│
├── README.md                          # Main project documentation
├── GETTING-STARTED.md                 # Quick start guide
├── PROJECT-STRUCTURE.md               # This file
├── COMMANDS.md                        # Command reference
│
├── language-learning-api/             # 🔧 BACKEND (NestJS)
│   ├── src/
│   │   ├── modules/
│   │   │   ├── auth/                  # Authentication & JWT
│   │   │   ├── users/                 # User management
│   │   │   ├── lessons/               # Lesson CRUD
│   │   │   ├── sessions/              # Real-time voice sessions
│   │   │   ├── progress/              # Progress tracking
│   │   │   └── analytics/             # Analytics & metrics
│   │   ├── config/
│   │   │   ├── app.config.ts          # App configuration
│   │   │   ├── database.config.ts     # DB connections
│   │   │   ├── jwt.config.ts          # JWT settings
│   │   │   └── openai.config.ts       # OpenAI API config
│   │   ├── common/
│   │   │   ├── guards/                # Auth guards
│   │   │   ├── interceptors/          # Request/response interceptors
│   │   │   ├── decorators/            # Custom decorators
│   │   │   └── filters/               # Exception filters
│   │   ├── app.module.ts              # Root module
│   │   └── main.ts                    # Entry point
│   ├── .env                           # Environment variables
│   ├── .env.example                   # Environment template
│   ├── package.json                   # Dependencies
│   └── tsconfig.json                  # TypeScript config
│
└── language-learning-web/             # 🌐 WEB FRONTEND (Next.js)
    ├── src/
    │   ├── app/                       # Next.js App Router
    │   │   ├── page.tsx               # Home page
    │   │   ├── layout.tsx             # Root layout
    │   │   └── session/
    │   │       └── [lessonId]/        # Dynamic session pages
    │   ├── components/
    │   │   └── ui/                    # Reusable UI components
    │   ├── hooks/                     # Custom React hooks
    │   ├── lib/
    │   │   ├── utils.ts               # Utility functions
    │   │   └── api-client.ts          # Axios API client
    │   ├── services/                  # API service layer
    │   ├── store/                     # Zustand stores
    │   └── types/
    │       └── index.ts               # TypeScript types
    ├── public/                        # Static assets
    ├── .env.local                     # Environment variables
    ├── .env.example                   # Environment template
    ├── package.json                   # Dependencies
    ├── tailwind.config.ts             # Tailwind configuration
    └── tsconfig.json                  # TypeScript config
```

## Key Files Created

### Backend (language-learning-api)
- ✅ NestJS project initialized
- ✅ All dependencies installed (TypeORM, Mongoose, OpenAI, Socket.io, etc.)
- ✅ Configuration files (app, database, jwt, openai)
- ✅ Module structure created (auth, users, lessons, sessions, progress, analytics)
- ✅ Environment variables configured (.env, .env.example)
- ✅ Main application setup with CORS, validation, global prefix

### Web Frontend (language-learning-web)
- ✅ Next.js 15+ with App Router initialized
- ✅ Tailwind CSS configured
- ✅ All dependencies installed (OpenAI, Socket.io, Axios, Zustand)
- ✅ Project structure created (lib, components, services, hooks, store, types)
- ✅ API client configured with interceptors
- ✅ TypeScript types defined
- ✅ Environment variables configured

## Quick Start Commands

### Terminal 1 - Backend
```bash
cd language-learning-api
yarn start:dev
# Runs on http://localhost:3000/api/v1
```

### Terminal 2 - Web Frontend
```bash
cd language-learning-web
npm run dev
# Runs on http://localhost:3001
```

## Next Steps

1. **Configure Environment Variables**
   - Update `.env` in backend with real database credentials
   - Update `.env.local` in web with real API URL
   - Add your OpenAI API key in both projects

2. **Start Databases**
   - PostgreSQL on port 5432
   - MongoDB on port 27017
   - Redis on port 6379

3. **Begin Development**
   - Implement authentication module
   - Create lesson management system
   - Integrate OpenAI Realtime API
   - Build UI components

## Project Status

✅ **COMPLETED**: Full project setup and initialization
⏳ **NEXT**: Authentication implementation
⏳ **PENDING**: Real-time voice integration
⏳ **PENDING**: Lesson management
⏳ **PENDING**: Progress tracking
