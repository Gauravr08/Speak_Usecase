# Pipecat Integration Summary

## Files Created/Modified for Integration

### New Files Created

1. **`pipecat.service.ts`** - Pipecat Cloud API service
   - Location: `src/modules/realtime/pipecat.service.ts`
   - Methods:
     - `startSession()` - Start voice conversation
     - `stopSession()` - Stop voice conversation
     - `getSessionStatus()` - Get session status
     - `getSessionTranscript()` - Fetch transcript
     - `updateSessionConfig()` - Update bot config

2. **`realtime-pipecat.controller.ts`** - New REST API controller
   - Location: `src/modules/realtime/realtime-pipecat.controller.ts`
   - Endpoints:
     - `POST /api/v1/realtime/start` - Start voice session
     - `DELETE /api/v1/realtime/:sessionId` - Stop session
     - `GET /api/v1/realtime/:sessionId/status` - Get status
     - `GET /api/v1/realtime/active` - List active sessions

### Files Modified

3. **`session.schema.ts`** - Updated with Pipecat fields
   - Location: `src/modules/sessions/schemas/session.schema.ts`
   - Added fields:
     - `pipecatSessionId` - Pipecat session ID
     - `dailyRoomUrl` - Daily.co room URL
     - `dailyRoomToken` - Daily room token

---

## Integration Steps

### Step 1: Environment Configuration

Add to `.env` file:
```bash
# Pipecat Cloud Configuration
PIPECAT_API_KEY=pk_your_api_key_here
PIPECAT_AGENT_NAME=spanish-tutor
```

Get your Pipecat API key from: https://pipecat.daily.co/dashboard

### Step 2: Update Realtime Module

**File**: `src/modules/realtime/realtime.module.ts`

```typescript
import { Module } from '@nestjs/common';
import { ConfigModule } from '@nestjs/config';
import { PipecatService } from './pipecat.service';
import { RealtimeController } from './realtime-pipecat.controller';
import { SessionsModule } from '../sessions/sessions.module';
import { LessonsModule } from '../lessons/lessons.module';

@Module({
  imports: [
    ConfigModule,
    SessionsModule,
    LessonsModule,
  ],
  controllers: [RealtimeController],
  providers: [PipecatService],
  exports: [PipecatService],
})
export class RealtimeModule {}
```

### Step 3: Update Sessions Service

**File**: `src/modules/sessions/sessions.service.ts`

Add method to find active sessions:

```typescript
async findAllActive(userId: string): Promise<SessionDocument[]> {
  return this.sessionModel
    .find({
      userId,
      status: SessionStatus.IN_PROGRESS,
    })
    .populate('lessonId')
    .sort({ startTime: -1 })
    .exec();
}
```

### Step 4: Install Dependencies (if needed)

```bash
cd C:\Users\asus\Desktop\Speak\language-learning-api
yarn add node-fetch  # If not already installed
```

### Step 5: Restart Backend

```bash
cd C:\Users\asus\Desktop\Speak\language-learning-api
yarn start:dev
```

---

## API Usage Examples

### Start Voice Session

**Request:**
```bash
POST http://localhost:3000/api/v1/realtime/start
Authorization: Bearer YOUR_JWT_TOKEN
Content-Type: application/json

{
  "lessonId": "507f1f77bcf86cd799439011",
  "language": "es",
  "level": "intermediate"
}
```

**Response:**
```json
{
  "sessionId": "507f1f77bcf86cd799439013",
  "pipecatSessionId": "pipecat-session-abc123",
  "roomUrl": "https://pipecat.daily.co/room-xyz",
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "lesson": {
    "id": "507f1f77bcf86cd799439011",
    "title": "Restaurant Conversation",
    "language": "Spanish",
    "level": "Intermediate",
    "category": "Travel"
  }
}
```

### Stop Voice Session

**Request:**
```bash
DELETE http://localhost:3000/api/v1/realtime/507f1f77bcf86cd799439013
Authorization: Bearer YOUR_JWT_TOKEN
```

**Response:**
```json
{
  "message": "Session stopped successfully",
  "sessionId": "507f1f77bcf86cd799439013",
  "duration": 300,
  "messageCount": 25
}
```

### Get Session Status

**Request:**
```bash
GET http://localhost:3000/api/v1/realtime/507f1f77bcf86cd799439013/status
Authorization: Bearer YOUR_JWT_TOKEN
```

**Response:**
```json
{
  "sessionId": "507f1f77bcf86cd799439013",
  "status": "active",
  "roomUrl": "https://pipecat.daily.co/room-xyz",
  "duration": 120,
  "participantCount": 2,
  "lesson": {
    "title": "Restaurant Conversation",
    "language": "Spanish"
  }
}
```

### List Active Sessions

**Request:**
```bash
GET http://localhost:3000/api/v1/realtime/active
Authorization: Bearer YOUR_JWT_TOKEN
```

**Response:**
```json
{
  "sessions": [
    {
      "sessionId": "507f1f77bcf86cd799439013",
      "pipecatSessionId": "pipecat-session-abc123",
      "roomUrl": "https://pipecat.daily.co/room-xyz",
      "lessonTitle": "Restaurant Conversation",
      "lessonLanguage": "Spanish",
      "startTime": "2026-01-31T10:30:00Z",
      "duration": 180
    }
  ],
  "count": 1
}
```

---

## Frontend Integration

### Install Dependencies

```bash
npm install @daily-co/daily-react @daily-co/daily-js
```

### Example React Component

```tsx
import { useEffect, useRef } from 'react';
import DailyIframe from '@daily-co/daily-js';

export default function VoiceChat({ roomUrl, onSessionEnd }) {
  const callFrameRef = useRef(null);
  const containerRef = useRef(null);

  useEffect(() => {
    if (!roomUrl) return;

    // Create Daily call frame
    const callFrame = DailyIframe.createFrame(containerRef.current, {
      showLeaveButton: true,
      iframeStyle: {
        width: '100%',
        height: '100%',
        border: 0,
      },
    });

    callFrameRef.current = callFrame;

    // Join room
    callFrame.join({ url: roomUrl });

    // Handle events
    callFrame.on('left-meeting', () => {
      console.log('User left the meeting');
      onSessionEnd?.();
    });

    callFrame.on('error', (e) => {
      console.error('Daily error:', e);
    });

    // Cleanup
    return () => {
      callFrame.destroy();
    };
  }, [roomUrl, onSessionEnd]);

  return (
    <div style={{ width: '100%', height: '600px' }}>
      <div ref={containerRef} style={{ width: '100%', height: '100%' }} />
    </div>
  );
}
```

### Usage in Your App

```tsx
import { useState } from 'react';
import VoiceChat from './VoiceChat';

export default function LessonPage() {
  const [roomUrl, setRoomUrl] = useState(null);
  const [sessionId, setSessionId] = useState(null);

  const startVoiceSession = async (lessonId) => {
    const response = await fetch('http://localhost:3000/api/v1/realtime/start', {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${yourJwtToken}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ lessonId }),
    });

    const data = await response.json();
    setRoomUrl(data.roomUrl);
    setSessionId(data.sessionId);
  };

  const stopVoiceSession = async () => {
    await fetch(`http://localhost:3000/api/v1/realtime/${sessionId}`, {
      method: 'DELETE',
      headers: {
        'Authorization': `Bearer ${yourJwtToken}`,
      },
    });

    setRoomUrl(null);
    setSessionId(null);
  };

  return (
    <div>
      {!roomUrl ? (
        <button onClick={() => startVoiceSession('your-lesson-id')}>
          Start Practice
        </button>
      ) : (
        <>
          <VoiceChat roomUrl={roomUrl} onSessionEnd={stopVoiceSession} />
          <button onClick={stopVoiceSession}>End Session</button>
        </>
      )}
    </div>
  );
}
```

---

## Testing the Integration

### 1. Test Backend APIs

Use Swagger UI: http://localhost:3000/api/docs

1. Login to get JWT token
2. Navigate to "Realtime Voice" section
3. Try "POST /api/v1/realtime/start"
4. Copy the `roomUrl` from response
5. Open `roomUrl` in Chrome to test voice
6. Try "DELETE /api/v1/realtime/:sessionId" to stop

### 2. Test Voice Quality

Checklist:
- [ ] Audio is clear and natural
- [ ] Latency is acceptable (<2 seconds)
- [ ] Bot responds correctly in Spanish
- [ ] Can interrupt bot naturally
- [ ] No echo or feedback issues
- [ ] Session transcript saved correctly

### 3. Test Error Handling

- Try stopping non-existent session
- Try accessing another user's session
- Test with invalid lesson ID
- Test network disconnection handling

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                         Frontend (Next.js)                   │
│                                                               │
│  ┌──────────────┐      ┌─────────────────────────────────┐  │
│  │ Lesson Page  │─────>│  Daily.co WebRTC Component      │  │
│  └──────────────┘      │  (@daily-co/daily-react)        │  │
│         │              └─────────────────────────────────┘  │
│         │                            │                       │
└─────────┼────────────────────────────┼───────────────────────┘
          │                            │
          │ REST API                   │ WebRTC
          │                            │
┌─────────▼────────────────────────────▼───────────────────────┐
│                    Backend (NestJS)                           │
│                                                               │
│  ┌──────────────────┐         ┌──────────────────────┐       │
│  │ Realtime         │────────>│ Pipecat Service      │       │
│  │ Controller       │         └──────────────────────┘       │
│  └──────────────────┘                  │                     │
│         │                               │                     │
│  ┌──────▼──────────┐                   │                     │
│  │ Sessions        │                   │                     │
│  │ Service         │                   │                     │
│  └─────────────────┘                   │                     │
│         │                               │                     │
└─────────┼───────────────────────────────┼─────────────────────┘
          │                               │
          │ MongoDB                       │ HTTPS
          │                               │
┌─────────▼───────────────────────────────▼─────────────────────┐
│                    External Services                          │
│                                                               │
│  ┌──────────────────┐         ┌──────────────────────┐       │
│  │ MongoDB          │         │ Pipecat Cloud        │       │
│  │ (Sessions DB)    │         │ + Daily.co WebRTC    │       │
│  └──────────────────┘         │ + OpenAI Realtime    │       │
│                               └──────────────────────┘       │
└───────────────────────────────────────────────────────────────┘
```

---

## Production Considerations

### Security

1. **Room Token Authentication**
   - Use Daily.co private rooms with tokens
   - Set token expiration (e.g., 1 hour)
   - Implement room access validation

2. **API Rate Limiting**
   - Limit session starts per user (e.g., 10/day)
   - Implement throttling for API calls
   - Monitor for abuse

3. **Data Privacy**
   - Encrypt transcripts at rest
   - Implement GDPR compliance (data deletion)
   - Add consent for voice recording

### Monitoring

1. **Metrics to Track**
   - Active sessions count
   - Average session duration
   - Voice quality scores
   - API error rates
   - Pipecat API latency

2. **Logging**
   - Log all session start/stop events
   - Track errors and failures
   - Monitor OpenAI API usage/costs

3. **Alerts**
   - Session failures > 5%
   - OpenAI API errors
   - Daily.co connection issues
   - High latency (>3 seconds)

### Cost Optimization

1. **Pipecat Cloud**
   - Start with free tier (1:1 voice)
   - Monitor usage before upgrading
   - Estimate: $0.001/min = $0.30/5 hours

2. **OpenAI Realtime API**
   - Most expensive component: $0.06/min
   - 5 hours/user/month = $18
   - Consider caching common responses

3. **Daily.co**
   - Included with Pipecat Cloud
   - Minimal additional cost for scale

### Scaling

1. **Current Architecture (MVP)**
   - Single NestJS instance
   - MongoDB for sessions
   - Pipecat Cloud handles voice infrastructure

2. **Growth Phase (100-1000 users)**
   - Add Redis for session caching
   - Implement load balancer
   - Database read replicas

3. **Scale Phase (1000+ users)**
   - Microservices architecture
   - Separate voice service
   - CDN for static assets
   - Database sharding

---

## Troubleshooting

### Common Issues

**1. "Pipecat API key not configured"**
- Add `PIPECAT_API_KEY` to `.env`
- Restart backend

**2. "Failed to start voice session"**
- Check Pipecat Cloud account status
- Verify OpenAI API key has Realtime access
- Check logs: `pipecat cloud agent logs spanish-tutor`

**3. "Room URL not working"**
- Ensure Daily.co is enabled (automatic with Pipecat)
- Check browser microphone permissions
- Try different browser (Chrome recommended)

**4. "Session not found"**
- Verify session ID format
- Check user ownership
- Query MongoDB directly to debug

**5. "Transcript not saving"**
- Check Pipecat API response format
- Verify session.transcript schema matches
- Add error logging in stopSession()

### Debug Commands

```bash
# Check backend logs
cd C:\Users\asus\Desktop\Speak\language-learning-api
yarn start:dev  # Watch console output

# Check Pipecat agent logs
pipecat cloud agent logs spanish-tutor --follow

# Check MongoDB session data
docker exec -it language_learning_mongodb mongosh
use language_learning
db.sessions.find().pretty()

# Test API endpoint directly
curl -X POST http://localhost:3000/api/v1/realtime/start \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"lessonId":"507f1f77bcf86cd799439011"}'
```

---

## Next Steps After Integration

### Phase 1: Core Features (Week 1)
- [ ] Complete frontend voice chat UI
- [ ] Add session history page
- [ ] Display transcripts to user
- [ ] Implement session replay

### Phase 2: Enhanced Experience (Week 2)
- [ ] Add pronunciation feedback
- [ ] Real-time vocabulary highlighting
- [ ] Grammar correction suggestions
- [ ] Progress visualization

### Phase 3: Gamification (Week 3)
- [ ] Points and streaks system
- [ ] Achievement badges
- [ ] Leaderboards
- [ ] Daily challenges

### Phase 4: Advanced Features (Week 4)
- [ ] Multiple language support
- [ ] Custom lesson creation
- [ ] Voice speed adjustment
- [ ] Background noise filtering

### Phase 5: Production (Week 5-6)
- [ ] Security audit
- [ ] Load testing
- [ ] Monitoring setup
- [ ] Deployment pipeline
- [ ] Documentation
- [ ] User onboarding

---

## Support Resources

- **Pipecat Docs**: https://docs.pipecat.ai
- **Daily.co Docs**: https://docs.daily.co
- **OpenAI Realtime**: https://platform.openai.com/docs/guides/realtime
- **Pipecat Discord**: https://discord.gg/pipecat

---

**Status**: Integration code ready
**Next Action**: Test POC, then apply integration
**Est. Integration Time**: 3-4 hours
