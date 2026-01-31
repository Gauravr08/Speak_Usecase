# Session Tracking API - Testing Guide

## Overview
Session tracking allows users to start lessons, track conversation progress, store transcripts, and view session history.

## Session Endpoints

Base URL: `http://localhost:3000/api/v1/sessions`

**Authentication Required**: All endpoints require JWT Bearer token in the Authorization header.

---

## 1. Start a Session

**Endpoint**: `POST /api/v1/sessions/start`

**Description**: Creates a new session for a lesson. Users can only have one active session at a time.

**Request Body**:
```json
{
  "lessonId": "507f1f77bcf86cd799439012"
}
```

**Response** (201):
```json
{
  "_id": "507f1f77bcf86cd799439013",
  "userId": "507f1f77bcf86cd799439011",
  "lessonId": "507f1f77bcf86cd799439012",
  "startTime": "2026-01-30T14:00:00Z",
  "status": "in-progress",
  "durationMinutes": 0,
  "transcript": [],
  "createdAt": "2026-01-30T14:00:00Z",
  "updatedAt": "2026-01-30T14:00:00Z"
}
```

**Error Responses**:
- 400: User already has an active session
- 401: Unauthorized

---

## 2. Get User Sessions

**Endpoint**: `GET /api/v1/sessions`

**Query Parameters**:
- `status` (optional): Filter by session status (`in-progress`, `completed`, `abandoned`)
- `lessonId` (optional): Filter by lesson ID

**Examples**:
- Get all sessions: `GET /api/v1/sessions`
- Get completed sessions: `GET /api/v1/sessions?status=completed`
- Get sessions for specific lesson: `GET /api/v1/sessions?lessonId=507f1f77bcf86cd799439012`

**Response** (200):
```json
[
  {
    "_id": "507f1f77bcf86cd799439013",
    "userId": "507f1f77bcf86cd799439011",
    "lessonId": {
      "_id": "507f1f77bcf86cd799439012",
      "title": "Restaurant Conversation",
      "description": "Learn how to order food",
      "level": "beginner",
      "language": "spanish"
    },
    "startTime": "2026-01-30T14:00:00Z",
    "endTime": "2026-01-30T14:30:00Z",
    "durationMinutes": 30,
    "status": "completed",
    "transcript": [...],
    "performanceMetrics": {...}
  }
]
```

---

## 3. Get Session Statistics

**Endpoint**: `GET /api/v1/sessions/statistics`

**Description**: Get aggregate statistics for the user's sessions.

**Response** (200):
```json
{
  "totalSessions": 10,
  "completedSessions": 8,
  "totalMinutes": 240,
  "averageSessionMinutes": 30,
  "inProgressSessions": 1
}
```

---

## 4. Get Session by ID

**Endpoint**: `GET /api/v1/sessions/:id`

**Description**: Retrieve a specific session with full details including transcript.

**Response** (200):
```json
{
  "_id": "507f1f77bcf86cd799439013",
  "userId": "507f1f77bcf86cd799439011",
  "lessonId": {...},
  "startTime": "2026-01-30T14:00:00Z",
  "endTime": "2026-01-30T14:30:00Z",
  "durationMinutes": 30,
  "status": "completed",
  "transcript": [
    {
      "speaker": "user",
      "text": "Hello, how are you?",
      "timestamp": "2026-01-30T14:01:00Z",
      "audioDuration": 3.5
    },
    {
      "speaker": "ai",
      "text": "I'm fine, thank you!",
      "timestamp": "2026-01-30T14:01:05Z"
    }
  ],
  "performanceMetrics": {
    "vocabularyUsed": 25,
    "fluencyScore": 85,
    "pronunciationScore": 78,
    "grammarScore": 92,
    "averageResponseTime": 2500
  },
  "feedback": "Great session!",
  "aiSummary": "User practiced ordering food at a restaurant..."
}
```

**Error Responses**:
- 404: Session not found
- 403: You do not have access to this session

---

## 5. Update Session

**Endpoint**: `PATCH /api/v1/sessions/:id`

**Description**: Update session details, add transcript entries, or update performance metrics.

**Request Body** (all fields optional):
```json
{
  "status": "completed",
  "transcript": [
    {
      "speaker": "user",
      "text": "Hello!",
      "audioDuration": 2.5
    }
  ],
  "feedback": "Good practice session",
  "performanceMetrics": {
    "vocabularyUsed": 15,
    "fluencyScore": 80
  },
  "aiSummary": "User practiced basic greetings"
}
```

**Note**: Transcript entries are **appended** to existing transcript, not replaced.

**Error Responses**:
- 400: Cannot update a session that is not in progress
- 404: Session not found

---

## 6. Complete Session

**Endpoint**: `POST /api/v1/sessions/:id/complete`

**Description**: Mark session as completed and calculate duration.

**Request Body** (all fields optional):
```json
{
  "feedback": "Great session, learned a lot!",
  "performanceMetrics": {
    "vocabularyUsed": 25,
    "fluencyScore": 85,
    "pronunciationScore": 78,
    "grammarScore": 92
  },
  "aiSummary": "User successfully practiced restaurant conversation..."
}
```

**Response** (200): Returns updated session with status="completed", endTime, and durationMinutes calculated.

**Error Responses**:
- 400: Session is not in progress
- 404: Session not found

---

## 7. Abandon Session

**Endpoint**: `POST /api/v1/sessions/:id/abandon`

**Description**: Mark session as abandoned when user quits without completing.

**Request Body**: None

**Response** (200): Returns updated session with status="abandoned", endTime, and durationMinutes calculated.

---

## 8. Add Transcript Entry

**Endpoint**: `POST /api/v1/sessions/:id/transcript`

**Description**: Add a single transcript entry to an active session.

**Request Body**:
```json
{
  "speaker": "user",
  "text": "Hello, how are you?",
  "audioDuration": 3.5
}
```

**Response** (200): Returns updated session with new transcript entry appended.

**Error Responses**:
- 400: Cannot add transcript to a session that is not in progress

---

## 9. Delete Session

**Endpoint**: `DELETE /api/v1/sessions/:id`

**Description**: Delete a session permanently.

**Response** (204): No content

---

## Testing Workflow

### Step 1: Create a Lesson (if not exists)
First, ensure you have a lesson to practice:
```bash
POST /api/v1/lessons
{
  "title": "Restaurant Conversation",
  "description": "Learn how to order food at a restaurant",
  "level": "beginner",
  "language": "spanish",
  "category": "conversation"
}
```

### Step 2: Start a Session
```bash
POST /api/v1/sessions/start
{
  "lessonId": "<lesson_id_from_step_1>"
}
```
Save the returned session `_id` for next steps.

### Step 3: Add Transcript Entries
```bash
POST /api/v1/sessions/<session_id>/transcript
{
  "speaker": "user",
  "text": "Hola, buenos días"
}

POST /api/v1/sessions/<session_id>/transcript
{
  "speaker": "ai",
  "text": "¡Buenos días! ¿En qué puedo ayudarte?"
}
```

### Step 4: Complete the Session
```bash
POST /api/v1/sessions/<session_id>/complete
{
  "feedback": "Great practice session!",
  "performanceMetrics": {
    "vocabularyUsed": 15,
    "fluencyScore": 85
  }
}
```

### Step 5: View Session History
```bash
GET /api/v1/sessions
```

### Step 6: View Statistics
```bash
GET /api/v1/sessions/statistics
```

---

## Session Status Flow

```
in-progress → completed (via complete endpoint)
            → abandoned (via abandon endpoint)
```

Once a session is `completed` or `abandoned`, it cannot be updated further.

---

## Key Features

1. **Single Active Session**: Users can only have one session in progress at a time
2. **Automatic Duration Calculation**: Duration is calculated when session is completed/abandoned
3. **Transcript Accumulation**: New transcript entries are appended to existing ones
4. **Performance Metrics**: Track vocabulary usage, fluency, pronunciation, and grammar scores
5. **Session Statistics**: View aggregate data across all sessions
6. **Lesson Population**: Sessions automatically populate lesson details when fetched

---

## User Schema Updates

The User model now includes:
- `completedLessonsCount`: Total number of completed sessions

Existing fields:
- `totalSessionMinutes`: Total minutes spent in sessions
- `streakDays`: Current learning streak
- `lastActiveDate`: Last activity timestamp

---

## Next Steps for Integration

1. **Update User Statistics**: When a session is completed, update user's `totalSessionMinutes` and `completedLessonsCount`
2. **OpenAI Integration**: Connect real-time voice API to auto-populate transcripts
3. **AI Summary Generation**: Use GPT to generate session summaries automatically
4. **Performance Scoring**: Implement AI-based scoring for fluency, pronunciation, and grammar

---

**Testing via Swagger UI**: http://localhost:3000/api/docs

All session endpoints are documented in Swagger under the "Sessions" tag.
