# Lesson Management API - Testing Guide

## Step 1 Complete: Lesson Management CRUD

### What was implemented:
- ✅ Lesson schema with MongoDB
- ✅ Full CRUD operations (Create, Read, Update, Delete)
- ✅ Query filters (language, level, category, isActive)
- ✅ Protected with JWT authentication

---

## Available Endpoints

Base URL: `http://localhost:3000/api/v1`

**All lesson endpoints require authentication** - Include your access token in the Authorization header.

---

### 1. Create a Lesson
**POST** `/lessons`

**Headers:**
```
Authorization: Bearer {your_access_token}
Content-Type: application/json
```

**Request Body:**
```json
{
  "title": "Coffee Shop Conversation",
  "description": "Practice ordering drinks and food at a café",
  "level": "beginner",
  "language": "es",
  "category": "conversation",
  "topics": ["food", "drinks", "ordering", "politeness"],
  "vocabulary": ["café", "por favor", "gracias", "quiero"],
  "estimatedMinutes": 15,
  "isActive": true,
  "aiPrompt": {
    "systemMessage": "You are a friendly barista at a Spanish café. Help the student practice ordering.",
    "scenario": "Student walks into your café and wants to order coffee and a pastry",
    "goals": [
      "Successfully place an order",
      "Use polite expressions",
      "Ask about prices"
    ]
  }
}
```

**Expected Response:** (201 Created)
```json
{
  "_id": "65abc123...",
  "title": "Coffee Shop Conversation",
  "description": "Practice ordering drinks and food at a café",
  "level": "beginner",
  "language": "es",
  "category": "conversation",
  "topics": ["food", "drinks", "ordering", "politeness"],
  "vocabulary": ["café", "por favor", "gracias", "quiero"],
  "estimatedMinutes": 15,
  "isActive": true,
  "aiPrompt": {
    "systemMessage": "You are a friendly barista at a Spanish café...",
    "scenario": "Student walks into your café...",
    "goals": ["Successfully place an order", "Use polite expressions", "Ask about prices"]
  },
  "createdAt": "2026-01-30T08:00:00.000Z",
  "updatedAt": "2026-01-30T08:00:00.000Z"
}
```

---

### 2. Get All Lessons
**GET** `/lessons`

**Headers:**
```
Authorization: Bearer {your_access_token}
```

**Query Parameters (all optional):**
- `language` - Filter by language (e.g., `es`, `fr`, `de`)
- `level` - Filter by level (`beginner`, `elementary`, `intermediate`, `upper-intermediate`, `advanced`)
- `category` - Filter by category (`conversation`, `vocabulary`, `grammar`, `pronunciation`, `listening`)
- `isActive` - Filter by active status (`true` or `false`)

**Examples:**
```bash
GET /lessons
GET /lessons?language=es
GET /lessons?language=es&level=beginner
GET /lessons?category=conversation&isActive=true
```

**Expected Response:** (200 OK)
```json
[
  {
    "_id": "65abc123...",
    "title": "Coffee Shop Conversation",
    "level": "beginner",
    "language": "es",
    ...
  },
  {
    "_id": "65abc124...",
    "title": "Hotel Check-in",
    "level": "intermediate",
    "language": "es",
    ...
  }
]
```

---

### 3. Get Single Lesson
**GET** `/lessons/:id`

**Headers:**
```
Authorization: Bearer {your_access_token}
```

**Example:**
```bash
GET /lessons/65abc123...
```

**Expected Response:** (200 OK)
```json
{
  "_id": "65abc123...",
  "title": "Coffee Shop Conversation",
  "description": "Practice ordering drinks and food at a café",
  ...
}
```

**Error Response:** (404 Not Found)
```json
{
  "statusCode": 404,
  "message": "Lesson with ID 65abc123... not found",
  "error": "Not Found"
}
```

---

### 4. Update a Lesson
**PATCH** `/lessons/:id`

**Headers:**
```
Authorization: Bearer {your_access_token}
Content-Type: application/json
```

**Request Body (all fields optional):**
```json
{
  "title": "Coffee Shop Conversation - Updated",
  "estimatedMinutes": 20,
  "isActive": false
}
```

**Expected Response:** (200 OK)
```json
{
  "_id": "65abc123...",
  "title": "Coffee Shop Conversation - Updated",
  "estimatedMinutes": 20,
  "isActive": false,
  ...
}
```

---

### 5. Delete a Lesson
**DELETE** `/lessons/:id`

**Headers:**
```
Authorization: Bearer {your_access_token}
```

**Example:**
```bash
DELETE /lessons/65abc123...
```

**Expected Response:** (204 No Content)
- Empty response body

**Error Response:** (404 Not Found)
```json
{
  "statusCode": 404,
  "message": "Lesson with ID 65abc123... not found",
  "error": "Not Found"
}
```

---

## Testing Steps

### Step 1: Get your access token
First, login to get an access token:

```bash
curl -X POST http://localhost:3000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'
```

Save the `accessToken` from the response.

### Step 2: Create a lesson
```bash
curl -X POST http://localhost:3000/api/v1/lessons \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Restaurant Ordering",
    "description": "Learn to order food at a restaurant",
    "level": "beginner",
    "language": "es",
    "category": "conversation",
    "topics": ["food", "restaurant"],
    "vocabulary": ["menu", "order", "bill"],
    "estimatedMinutes": 20
  }'
```

### Step 3: Get all lessons
```bash
curl -X GET http://localhost:3000/api/v1/lessons \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Step 4: Get lessons by filter
```bash
curl -X GET "http://localhost:3000/api/v1/lessons?language=es&level=beginner" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Step 5: Get single lesson
```bash
curl -X GET http://localhost:3000/api/v1/lessons/LESSON_ID \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Step 6: Update a lesson
```bash
curl -X PATCH http://localhost:3000/api/v1/lessons/LESSON_ID \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated Title", "estimatedMinutes": 25}'
```

### Step 7: Delete a lesson
```bash
curl -X DELETE http://localhost:3000/api/v1/lessons/LESSON_ID \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## Validation Rules

The API validates all inputs:

- **title**: Required, string
- **description**: Required, string
- **level**: Required, must be one of: `beginner`, `elementary`, `intermediate`, `upper-intermediate`, `advanced`
- **language**: Required, string (language code like `es`, `fr`, `de`)
- **category**: Required, must be one of: `conversation`, `vocabulary`, `grammar`, `pronunciation`, `listening`
- **topics**: Optional, array of strings
- **vocabulary**: Optional, array of strings
- **estimatedMinutes**: Optional, number (minimum 1)
- **isActive**: Optional, boolean (defaults to `true`)
- **aiPrompt**: Optional, object with:
  - `systemMessage`: Required string
  - `scenario`: Required string
  - `goals`: Required array of strings

---

## Error Responses

### 401 Unauthorized
```json
{
  "statusCode": 401,
  "message": "Unauthorized"
}
```
**Solution**: Make sure you include a valid JWT token in the Authorization header.

### 400 Bad Request
```json
{
  "statusCode": 400,
  "message": [
    "level must be one of the following values: beginner, elementary, intermediate, upper-intermediate, advanced"
  ],
  "error": "Bad Request"
}
```
**Solution**: Check that all required fields are provided and valid.

### 404 Not Found
```json
{
  "statusCode": 404,
  "message": "Lesson with ID xyz not found",
  "error": "Not Found"
}
```
**Solution**: Verify the lesson ID exists.

---

## Ready to Test!

The backend is running at `http://localhost:3000/api/v1`

All lesson endpoints are ready for testing. Try creating, reading, updating, and deleting lessons!

**Next Step:** Once you've tested these endpoints, we'll move on to **Session Tracking** where users can start and complete lessons.
