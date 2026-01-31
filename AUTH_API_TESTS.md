# Authentication API Testing

## Base URL
```
http://localhost:3000/api/v1
```

## Endpoints Tested

### 1. Register User
**POST** `/auth/register`

**Request:**
```json
{
  "email": "test@example.com",
  "password": "password123",
  "firstName": "John",
  "lastName": "Doe",
  "nativeLanguage": "en",
  "learningLanguage": "es",
  "proficiencyLevel": "beginner"
}
```

**Response:** ✅ Success (201)
```json
{
  "user": {
    "id": "697c5e61a4433e2a6ab6e823",
    "email": "test@example.com",
    "firstName": "John",
    "lastName": "Doe",
    "nativeLanguage": "en",
    "learningLanguage": "es",
    "proficiencyLevel": "beginner"
  },
  "accessToken": "eyJhbGci...",
  "refreshToken": "eyJhbGci..."
}
```

---

### 2. Login
**POST** `/auth/login`

**Request:**
```json
{
  "email": "test@example.com",
  "password": "password123"
}
```

**Response:** ✅ Success (200)
```json
{
  "user": {
    "id": "697c5e61a4433e2a6ab6e823",
    "email": "test@example.com",
    "firstName": "John",
    "lastName": "Doe",
    "nativeLanguage": "en",
    "learningLanguage": "es",
    "proficiencyLevel": "beginner"
  },
  "accessToken": "eyJhbGci...",
  "refreshToken": "eyJhbGci..."
}
```

---

### 3. Get User Profile (Protected)
**GET** `/users/profile`

**Headers:**
```
Authorization: Bearer {accessToken}
```

**Response:** ✅ Success (200)
```json
{
  "id": "697c5e61a4433e2a6ab6e823",
  "email": "test@example.com",
  "firstName": "John",
  "lastName": "Doe",
  "nativeLanguage": "en",
  "learningLanguage": "es",
  "proficiencyLevel": "beginner",
  "totalSessionMinutes": 0,
  "streakDays": 0,
  "lastActiveDate": "2026-01-30T07:31:50.495Z"
}
```

---

### 4. Logout
**POST** `/auth/logout`

**Headers:**
```
Authorization: Bearer {accessToken}
```

**Response:** ✅ Success (200)
```json
{
  "message": "Logged out successfully"
}
```

---

### 5. Invalid Credentials Test
**POST** `/auth/login`

**Request:**
```json
{
  "email": "test@example.com",
  "password": "wrongpassword"
}
```

**Response:** ✅ Error Handled Correctly (401)
```json
{
  "message": "Invalid credentials",
  "error": "Unauthorized",
  "statusCode": 401
}
```

---

## Test Results Summary

| Endpoint | Method | Status | Result |
|----------|--------|--------|--------|
| `/auth/register` | POST | ✅ | User registration successful |
| `/auth/login` | POST | ✅ | User login successful |
| `/users/profile` | GET | ✅ | Protected route works with JWT |
| `/auth/logout` | POST | ✅ | Logout successful |
| `/auth/login` (invalid) | POST | ✅ | Error handling works |

## Notes

- All endpoints are working correctly
- JWT authentication is functional
- MongoDB connection is stable
- Password hashing with bcrypt is working
- Access and refresh tokens are generated properly
- Protected routes require valid JWT token

## Next Steps

1. Implement session management for language lessons
2. Create lesson schemas and endpoints
3. Implement progress tracking
4. Add OpenAI integration for conversation practice
5. Build frontend authentication flow
