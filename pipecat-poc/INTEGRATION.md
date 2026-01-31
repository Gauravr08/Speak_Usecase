# Integration Guide: Pipecat POC → Your NestJS Backend

## Overview

This guide shows how to integrate the Pipecat voice bot with your existing NestJS backend.

**Architecture:**
```
Frontend (Next.js)
    ↓ REST API
NestJS Backend (existing)
    ↓ REST API
Pipecat Cloud
    ↓ WebRTC
Daily.co + OpenAI Realtime
```

---

## Phase 1: Add Pipecat API Client to NestJS

### 1.1 Install Axios (if not already installed)

```bash
cd C:\Users\asus\Desktop\Speak\language-learning-api
yarn add axios
```

### 1.2 Add Pipecat API Key to .env

```env
# Add to language-learning-api/.env
PIPECAT_API_KEY=pk_your_key_here
PIPECAT_AGENT_NAME=spanish-tutor
```

### 1.3 Create Pipecat Service

Create `src/modules/realtime/pipecat.service.ts`:

```typescript
import { Injectable, Logger } from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import axios from 'axios';

export interface StartSessionResponse {
  sessionId: string;
  dailyRoom: string;
  dailyToken: string;
  agentName: string;
}

@Injectable()
export class PipecatService {
  private readonly logger = new Logger(PipecatService.name);
  private readonly apiKey: string;
  private readonly agentName: string;
  private readonly baseUrl = 'https://api.pipecat.daily.co/v1/public';

  constructor(private configService: ConfigService) {
    this.apiKey = this.configService.get<string>('PIPECAT_API_KEY');
    this.agentName = this.configService.get<string>('PIPECAT_AGENT_NAME');
  }

  /**
   * Start a new Pipecat session
   */
  async startSession(config?: {
    systemPrompt?: string;
    lessonTitle?: string;
    vocabulary?: string[];
    userId?: string;
    sessionId?: string;
  }): Promise<StartSessionResponse> {
    try {
      this.logger.log(`Starting Pipecat session for agent: ${this.agentName}`);

      const response = await axios.post(
        `${this.baseUrl}/${this.agentName}/start`,
        {
          createDailyRoom: true,
          config: config || {},
        },
        {
          headers: {
            'Authorization': `Bearer ${this.apiKey}`,
            'Content-Type': 'application/json',
          },
        },
      );

      return {
        sessionId: response.data.sessionId,
        dailyRoom: response.data.dailyRoom,
        dailyToken: response.data.dailyToken,
        agentName: this.agentName,
      };
    } catch (error) {
      this.logger.error(`Failed to start Pipecat session: ${error.message}`);
      throw new Error('Failed to start voice session');
    }
  }

  /**
   * Stop a Pipecat session
   */
  async stopSession(sessionId: string): Promise<void> {
    try {
      this.logger.log(`Stopping Pipecat session: ${sessionId}`);

      await axios.post(
        `${this.baseUrl}/${this.agentName}/stop`,
        { sessionId },
        {
          headers: {
            'Authorization': `Bearer ${this.apiKey}`,
            'Content-Type': 'application/json',
          },
        },
      );
    } catch (error) {
      this.logger.error(`Failed to stop Pipecat session: ${error.message}`);
      throw new Error('Failed to stop voice session');
    }
  }

  /**
   * Get active sessions
   */
  async getActiveSessions(): Promise<any[]> {
    try {
      const response = await axios.get(
        `${this.baseUrl}/${this.agentName}/sessions`,
        {
          headers: {
            'Authorization': `Bearer ${this.apiKey}`,
          },
        },
      );

      return response.data.sessions || [];
    } catch (error) {
      this.logger.error(`Failed to get active sessions: ${error.message}`);
      return [];
    }
  }
}
```

---

## Phase 2: Update Realtime Module

### 2.1 Update realtime.service.ts

Replace the existing OpenAI WebSocket service with Pipecat integration:

```typescript
// src/modules/realtime/realtime.service.ts

import { Injectable, Logger, NotFoundException } from '@nestjs/common';
import { InjectModel } from '@nestjs/mongoose';
import { Model, Types } from 'mongoose';
import { Session, SessionDocument } from '../sessions/schemas/session.schema';
import { Lesson, LessonDocument } from '../lessons/schemas/lesson.schema';
import { PipecatService } from './pipecat.service';

@Injectable()
export class RealtimeService {
  private readonly logger = new Logger(RealtimeService.name);

  constructor(
    private pipecatService: PipecatService,
    @InjectModel(Session.name) private sessionModel: Model<SessionDocument>,
    @InjectModel(Lesson.name) private lessonModel: Model<LessonDocument>,
  ) {}

  /**
   * Start a voice conversation using Pipecat
   */
  async startVoiceSession(
    userId: string,
    sessionId: string,
    lessonId: string,
  ) {
    // 1. Verify session belongs to user
    const session = await this.sessionModel
      .findOne({
        _id: new Types.ObjectId(sessionId),
        userId: new Types.ObjectId(userId),
      })
      .exec();

    if (!session) {
      throw new NotFoundException('Session not found');
    }

    // 2. Get lesson details
    const lesson = await this.lessonModel.findById(lessonId).exec();

    if (!lesson) {
      throw new NotFoundException('Lesson not found');
    }

    // 3. Build system prompt from lesson
    const systemPrompt = this.buildSystemPrompt(lesson);

    // 4. Start Pipecat session
    const pipecatSession = await this.pipecatService.startSession({
      systemPrompt,
      lessonTitle: lesson.title,
      vocabulary: lesson.vocabulary || [],
      userId,
      sessionId,
    });

    // 5. Update MongoDB session with Pipecat details
    await this.sessionModel.findByIdAndUpdate(sessionId, {
      pipecatSessionId: pipecatSession.sessionId,
      dailyRoomUrl: pipecatSession.dailyRoom,
    });

    return {
      sessionId: pipecatSession.sessionId,
      roomUrl: pipecatSession.dailyRoom,
      token: pipecatSession.dailyToken,
      lessonTitle: lesson.title,
    };
  }

  /**
   * Stop voice session
   */
  async stopVoiceSession(userId: string, sessionId: string) {
    const session = await this.sessionModel
      .findOne({
        _id: new Types.ObjectId(sessionId),
        userId: new Types.ObjectId(userId),
      })
      .exec();

    if (!session || !session.pipecatSessionId) {
      throw new NotFoundException('Voice session not found');
    }

    await this.pipecatService.stopSession(session.pipecatSessionId);

    return { message: 'Voice session stopped' };
  }

  /**
   * Build system prompt from lesson
   */
  private buildSystemPrompt(lesson: LessonDocument): string {
    const basePrompt =
      lesson.aiPrompt?.systemMessage ||
      `You are a helpful language teacher for ${lesson.language} at ${lesson.level} level.`;

    const scenario = lesson.aiPrompt?.scenario || '';
    const goals = lesson.aiPrompt?.goals || [];
    const vocabulary = lesson.vocabulary || [];

    let prompt = basePrompt;

    if (scenario) {
      prompt += `\n\nScenario: ${scenario}`;
    }

    if (goals.length > 0) {
      prompt += `\n\nLearning goals:\n${goals.map((g) => `- ${g}`).join('\n')}`;
    }

    if (vocabulary.length > 0) {
      prompt += `\n\nKey vocabulary:\n${vocabulary.map((v) => `- ${v}`).join('\n')}`;
    }

    return prompt;
  }
}
```

### 2.2 Update realtime.controller.ts

Add new endpoints:

```typescript
// src/modules/realtime/realtime.controller.ts

import {
  Controller,
  Post,
  Delete,
  Param,
  Body,
  UseGuards,
  Request,
} from '@nestjs/common';
import { ApiTags, ApiOperation, ApiBearerAuth } from '@nestjs/swagger';
import { RealtimeService } from './realtime.service';
import { JwtAuthGuard } from '../auth/guards/jwt-auth.guard';

@ApiTags('Realtime Voice')
@ApiBearerAuth('JWT-auth')
@UseGuards(JwtAuthGuard)
@Controller('realtime')
export class RealtimeController {
  constructor(private readonly realtimeService: RealtimeService) {}

  @Post('start')
  @ApiOperation({
    summary: 'Start voice conversation',
    description: 'Start a Pipecat voice session with Daily.co + OpenAI Realtime',
  })
  async startVoiceSession(
    @Request() req,
    @Body() body: { sessionId: string; lessonId: string },
  ) {
    return this.realtimeService.startVoiceSession(
      req.user.userId,
      body.sessionId,
      body.lessonId,
    );
  }

  @Delete(':sessionId')
  @ApiOperation({
    summary: 'Stop voice conversation',
    description: 'Stop an active Pipecat voice session',
  })
  async stopVoiceSession(@Request() req, @Param('sessionId') sessionId: string) {
    return this.realtimeService.stopVoiceSession(req.user.userId, sessionId);
  }
}
```

### 2.3 Update realtime.module.ts

Add PipecatService:

```typescript
// src/modules/realtime/realtime.module.ts

import { Module } from '@nestjs/common';
import { MongooseModule } from '@nestjs/mongoose';
import { RealtimeController } from './realtime.controller';
import { RealtimeService } from './realtime.service';
import { PipecatService } from './pipecat.service';
import { Session, SessionSchema } from '../sessions/schemas/session.schema';
import { Lesson, LessonSchema } from '../lessons/schemas/lesson.schema';

@Module({
  imports: [
    MongooseModule.forFeature([
      { name: Session.name, schema: SessionSchema },
      { name: Lesson.name, schema: LessonSchema },
    ]),
  ],
  controllers: [RealtimeController],
  providers: [RealtimeService, PipecatService],
  exports: [RealtimeService],
})
export class RealtimeModule {}
```

### 2.4 Update Session Schema

Add Pipecat fields to session schema:

```typescript
// src/modules/sessions/schemas/session.schema.ts

// Add these fields to the Session class:

@Prop()
pipecatSessionId?: string;

@Prop()
dailyRoomUrl?: string;
```

---

## Phase 3: Frontend Integration (Next.js)

### 3.1 Install Daily React SDK

```bash
cd language-learning-web
npm install @daily-co/daily-react @daily-co/daily-js
```

### 3.2 Create Voice Conversation Component

Create `components/VoiceConversation.tsx`:

```typescript
'use client';

import { useEffect, useState } from 'react';
import { DailyProvider, useDaily, useLocalSessionId } from '@daily-co/daily-react';

interface VoiceConversationProps {
  sessionId: string;
  lessonId: string;
  accessToken: string;
}

export default function VoiceConversation({
  sessionId,
  lessonId,
  accessToken,
}: VoiceConversationProps) {
  const [roomUrl, setRoomUrl] = useState<string | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const startConversation = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch('http://localhost:3000/api/v1/realtime/start', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${accessToken}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ sessionId, lessonId }),
      });

      if (!response.ok) {
        throw new Error('Failed to start conversation');
      }

      const data = await response.json();
      setRoomUrl(data.roomUrl);
      setToken(data.token);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  if (error) {
    return (
      <div className="error">
        <p>Error: {error}</p>
        <button onClick={startConversation}>Retry</button>
      </div>
    );
  }

  if (!roomUrl) {
    return (
      <button onClick={startConversation} disabled={loading}>
        {loading ? 'Starting...' : '🎙️ Start Voice Practice'}
      </button>
    );
  }

  return (
    <DailyProvider url={roomUrl} token={token}>
      <VoiceUI />
    </DailyProvider>
  );
}

function VoiceUI() {
  const daily = useDaily();
  const sessionId = useLocalSessionId();
  const [isMuted, setIsMuted] = useState(false);

  const toggleMute = () => {
    daily?.setLocalAudio(!isMuted);
    setIsMuted(!isMuted);
  };

  const endCall = () => {
    daily?.leave();
  };

  return (
    <div className="voice-ui">
      <div className="status">
        {sessionId ? '🎙️ Connected - Speak in Spanish!' : 'Connecting...'}
      </div>

      <div className="controls">
        <button onClick={toggleMute}>
          {isMuted ? '🔇 Unmute' : '🎤 Mute'}
        </button>
        <button onClick={endCall} className="danger">
          ❌ End Practice
        </button>
      </div>
    </div>
  );
}
```

---

## Phase 4: Testing End-to-End

### 4.1 Start Your Services

```bash
# Terminal 1: NestJS Backend
cd language-learning-api
yarn start:dev

# Terminal 2: Next.js Frontend
cd language-learning-web
npm run dev
```

### 4.2 Test Flow

1. **Login** to get JWT token
2. **Create a lesson** (if not exists)
3. **Start a session** via Sessions API
4. **Click "Start Voice Practice"** in frontend
5. **Talk to the bot** in Spanish!

---

## 📊 Data Flow

```
1. User clicks "Start Voice Practice"
   └─> Frontend → POST /api/v1/realtime/start

2. NestJS Backend
   ├─> Get lesson from MongoDB
   ├─> Build system prompt
   └─> Call Pipecat Cloud API

3. Pipecat Cloud
   ├─> Start bot container
   ├─> Create Daily.co room
   └─> Return room URL + token

4. Frontend
   ├─> Receive room URL
   ├─> Connect via Daily React SDK
   └─> WebRTC established

5. User speaks → Bot responds
   └─> Audio: User → Daily → Pipecat → OpenAI → Pipecat → Daily → User
```

---

## 🎉 Benefits vs. Your WebSocket Implementation

| Feature | Your WebSocket | With Pipecat + Daily |
|---------|----------------|---------------------|
| Setup complexity | High (DIY) | Low (managed) |
| WebRTC quality | Manual | Production-grade |
| Echo cancellation | DIY | Built-in |
| NAT traversal | Complex | Automatic |
| Global CDN | No | Yes |
| Latency | Variable | <500ms |
| Reliability | DIY | 99.99% uptime |
| Maintenance | High | Low |
| Cost | Infrastructure | Pay-per-use |

---

## 🚀 You're Done!

Your NestJS backend now:
- ✅ Manages user auth, lessons, sessions (existing)
- ✅ Starts voice conversations via Pipecat Cloud (new)
- ✅ Provides Daily.co room URLs to frontend (new)
- ✅ Tracks voice sessions in MongoDB (new)

Your frontend can:
- ✅ Connect to Daily.co rooms
- ✅ Have production-quality voice conversations
- ✅ Use OpenAI Realtime API for natural responses

**Test it now!** 🎯
