# OpenAI Realtime API Integration - Documentation

## Overview
The Realtime module enables real-time voice conversations with AI using OpenAI's GPT models. Users can practice language learning through natural conversations powered by AI.

---

## Architecture

### Components:
1. **RealtimeGateway** - WebSocket gateway for client connections
2. **RealtimeService** - Business logic and OpenAI integration
3. **RealtimeController** - REST endpoints for evaluation and status

### Flow:
```
Client (Frontend)
    ↓ WebSocket
RealtimeGateway
    ↓
RealtimeService
    ↓ OpenAI SDK
OpenAI API
```

---

## WebSocket Events

### Connection
**Namespace**: `/realtime`  
**URL**: `ws://localhost:3000/realtime`

**Authentication**: Pass JWT token in handshake:
```javascript
const socket = io('http://localhost:3000/realtime', {
  auth: {
    token: 'your-jwt-token-here'
  }
});
```

---

### Client → Server Events

#### 1. `start-conversation`
Start a new AI conversation session.

**Payload**:
```json
{
  "sessionId": "507f1f77bcf86cd799439013",
  "lessonId": "507f1f77bcf86cd799439012"
}
```

**Response Event**: `conversation-started`
```json
{
  "sessionId": "507f1f77bcf86cd799439013",
  "config": {
    "model": "gpt-4o-mini-realtime-preview",
    "voice": "alloy",
    "systemPrompt": "You are a helpful language teacher...",
    "lessonTitle": "Restaurant Conversation",
    "vocabulary": ["menu", "order", "waiter"],
    "topics": ["ordering food", "asking for the bill"]
  }
}
```

---

#### 2. `send-audio`
Send audio data to AI (for voice input).

**Payload**:
```json
{
  "audio": "base64-encoded-audio-data",
  "sessionId": "507f1f77bcf86cd799439013"
}
```

**Response Event**: `ai-audio-response` (in production)

---

#### 3. `send-text`
Send text message to AI.

**Payload**:
```json
{
  "text": "Hello, I would like to order food",
  "sessionId": "507f1f77bcf86cd799439013"
}
```

**Response Event**: `ai-response`
```json
{
  "text": "Of course! What would you like to order?",
  "timestamp": "2026-01-30T16:00:00Z"
}
```

---

#### 4. `interrupt-response`
Interrupt current AI response (useful when user wants to speak).

**Payload**:
```json
{
  "sessionId": "507f1f77bcf86cd799439013"
}
```

---

#### 5. `end-conversation`
End the conversation session.

**Payload**:
```json
{
  "sessionId": "507f1f77bcf86cd799439013"
}
```

**Response Event**: `conversation-ended`
```json
{
  "sessionId": "507f1f77bcf86cd799439013",
  "summary": {
    "duration": 15,
    "messageCount": 24,
    "vocabularyUsed": ["menu", "order", "please", "thank", "waiter"]
  }
}
```

---

#### 6. `update-session-config`
Update session configuration (voice, temperature, etc.).

**Payload**:
```json
{
  "sessionId": "507f1f77bcf86cd799439013",
  "config": {
    "voice": "nova",
    "temperature": 0.8
  }
}
```

**Response Event**: `config-updated`

---

### Server → Client Events

#### `conversation-started`
Emitted when conversation successfully starts.

#### `ai-response`
Emitted when AI responds with text.

#### `ai-audio-response`
Emitted when AI responds with audio (in production).

#### `conversation-ended`
Emitted when conversation ends.

#### `config-updated`
Emitted when configuration is updated.

#### `error`
Emitted when an error occurs.
```json
{
  "message": "Failed to start conversation",
  "error": "Session not found"
}
```

---

## REST API Endpoints

Base URL: `http://localhost:3000/api/v1/realtime`

**Authentication**: All endpoints require JWT Bearer token.

---

### 1. Get Active Sessions

**Endpoint**: `GET /api/v1/realtime/active-sessions`

**Description**: Get list of active realtime sessions for the authenticated user.

**Response** (200):
```json
{
  "sessions": [
    "507f1f77bcf86cd799439013",
    "507f1f77bcf86cd799439014"
  ]
}
```

---

### 2. Get Session Status

**Endpoint**: `GET /api/v1/realtime/session/:sessionId/status`

**Description**: Get current status of a specific session.

**Response** (200):
```json
{
  "isActive": true,
  "messageCount": 15,
  "duration": "5 minutes",
  "startTime": "2026-01-30T15:55:00Z"
}
```

**Response** (404 - Session not active):
```json
{
  "isActive": false
}
```

---

### 3. Evaluate Conversation

**Endpoint**: `POST /api/v1/realtime/evaluate`

**Description**: Use AI to evaluate user's performance in a conversation.

**Request Body**:
```json
{
  "sessionId": "507f1f77bcf86cd799439013",
  "focusAreas": ["pronunciation", "grammar", "vocabulary"],
  "includeDetailedFeedback": true
}
```

**Response** (200):
```json
{
  "fluencyScore": 85,
  "pronunciationScore": 78,
  "grammarScore": 92,
  "vocabularyUsed": 25,
  "feedback": "Great conversation! You used appropriate vocabulary and maintained good flow...",
  "suggestions": [
    "Practice pronouncing words with 'th' sound",
    "Review present perfect tense",
    "Expand vocabulary around food and dining"
  ],
  "strengths": [
    "Good sentence structure",
    "Appropriate use of common phrases",
    "Natural conversational flow"
  ],
  "areasForImprovement": [
    "Pronunciation of certain consonants",
    "Using more varied vocabulary",
    "Speaking with more confidence"
  ]
}
```

---

## Integration Workflow

### Step 1: Create a Session
First, create a session using the Sessions API:
```
POST /api/v1/sessions/start
{
  "lessonId": "507f1f77bcf86cd799439012"
}
```
Save the returned `sessionId`.

---

### Step 2: Connect to WebSocket
```javascript
import io from 'socket.io-client';

const socket = io('http://localhost:3000/realtime', {
  auth: {
    token: localStorage.getItem('access_token')
  }
});

socket.on('connect', () => {
  console.log('Connected to realtime server');
});

socket.on('error', (error) => {
  console.error('Error:', error);
});
```

---

### Step 3: Start Conversation
```javascript
socket.emit('start-conversation', {
  sessionId: '507f1f77bcf86cd799439013',
  lessonId: '507f1f77bcf86cd799439012'
});

socket.on('conversation-started', (data) => {
  console.log('Conversation started:', data);
  // Display system prompt, lesson info, etc.
});
```

---

### Step 4: Send Messages
```javascript
// Text input
socket.emit('send-text', {
  text: userInput,
  sessionId: sessionId
});

// Listen for AI response
socket.on('ai-response', (response) => {
  console.log('AI:', response.text);
  // Display AI response in chat
});
```

---

### Step 5: Handle Audio (Future)
```javascript
// When microphone is recording
const audioData = await recordAudio();
const base64Audio = btoa(String.fromCharCode(...new Uint8Array(audioData)));

socket.emit('send-audio', {
  audio: base64Audio,
  sessionId: sessionId
});

// Listen for audio response
socket.on('ai-audio-response', (response) => {
  playAudio(response.audio);
});
```

---

### Step 6: End Conversation
```javascript
socket.emit('end-conversation', {
  sessionId: sessionId
});

socket.on('conversation-ended', (data) => {
  console.log('Summary:', data.summary);
  // Show session summary, redirect to results page
});
```

---

### Step 7: Evaluate Performance
```javascript
const response = await fetch('http://localhost:3000/api/v1/realtime/evaluate', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    sessionId: sessionId,
    includeDetailedFeedback: true
  })
});

const evaluation = await response.json();
console.log('Scores:', evaluation);
// Display scores, feedback, suggestions
```

---

## Configuration

### Environment Variables

```env
# OpenAI Configuration
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini-realtime-preview
OPENAI_VOICE=alloy

# Frontend URL for CORS
FRONTEND_URL=http://localhost:3001
```

### Available Voices
- `alloy` - Balanced, neutral
- `echo` - Male, clear
- `fable` - British accent
- `onyx` - Deep male voice
- `nova` - Female, warm
- `shimmer` - Female, bright

---

## Lesson Configuration for AI

When creating lessons, configure the AI behavior:

```json
{
  "title": "Restaurant Conversation",
  "language": "spanish",
  "level": "beginner",
  "aiPrompt": {
    "systemMessage": "You are a friendly waiter in a Spanish restaurant...",
    "scenario": "The student is ordering food at a restaurant in Madrid",
    "goals": [
      "Practice ordering food and drinks",
      "Learn restaurant vocabulary",
      "Practice polite requests"
    ]
  },
  "vocabulary": ["menu", "cuenta", "por favor", "gracias"],
  "topics": ["ordering food", "asking for recommendations"]
}
```

---

## Current Implementation Status

### ✅ Implemented:
- WebSocket gateway with authentication
- Session management
- Text-based conversation (using GPT-4o-mini chat)
- Transcript recording
- Active session tracking
- Evaluation endpoint structure
- Swagger documentation

### 🔄 Partial Implementation:
- Audio processing (structure in place, needs full WebSocket integration)
- Performance evaluation (returns mock data, needs AI analysis)

### 📋 TODO (Production):
1. **Full OpenAI Realtime API Integration**
   - Replace chat completions with Realtime API WebSocket
   - Implement audio streaming (input/output)
   - Handle real-time audio transcription

2. **Audio Processing**
   - Implement proper audio encoding/decoding
   - Add audio quality checks
   - Support multiple audio formats

3. **AI Evaluation**
   - Analyze transcript for grammar errors
   - Pronunciation scoring from audio
   - Vocabulary usage analysis
   - Fluency calculation

4. **Performance Optimization**
   - Connection pooling
   - Rate limiting
   - Audio compression
   - Caching system prompts

---

## Testing

### Test WebSocket Connection

You can test using `wscat` or browser:

```bash
npm install -g wscat

wscat -c "ws://localhost:3000/realtime" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"

# Then send:
{"event": "start-conversation", "data": {"sessionId": "...", "lessonId": "..."}}
```

### Test REST Endpoints

Via Swagger: `http://localhost:3000/api/docs`

Or using cURL:
```bash
curl -X GET http://localhost:3000/api/v1/realtime/active-sessions \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

---

## Frontend Integration Example

```typescript
// realtime.service.ts
import io, { Socket } from 'socket.io-client';

export class RealtimeService {
  private socket: Socket;

  connect(token: string) {
    this.socket = io('http://localhost:3000/realtime', {
      auth: { token }
    });

    this.socket.on('connect', () => console.log('Connected'));
    this.socket.on('error', (err) => console.error(err));
  }

  startConversation(sessionId: string, lessonId: string) {
    this.socket.emit('start-conversation', { sessionId, lessonId });
    
    return new Promise((resolve) => {
      this.socket.once('conversation-started', resolve);
    });
  }

  sendMessage(text: string, sessionId: string) {
    this.socket.emit('send-text', { text, sessionId });
  }

  onAIResponse(callback: (response: any) => void) {
    this.socket.on('ai-response', callback);
  }

  endConversation(sessionId: string) {
    this.socket.emit('end-conversation', { sessionId });
    
    return new Promise((resolve) => {
      this.socket.once('conversation-ended', resolve);
    });
  }

  disconnect() {
    this.socket.disconnect();
  }
}
```

---

## Next Steps

1. **Test the current implementation** via Swagger and WebSocket
2. **Implement full OpenAI Realtime API** WebSocket connection
3. **Add audio recording/playback** in frontend
4. **Build conversation UI** components
5. **Implement AI-powered evaluation** with actual analysis

---

## Support & Documentation

- **Swagger UI**: http://localhost:3000/api/docs
- **WebSocket Namespace**: `/realtime`
- **OpenAI Docs**: https://platform.openai.com/docs/guides/realtime

---

**Status**: ✅ Core structure implemented and ready for testing!
