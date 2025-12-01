# Authentication System Integration Guide

Complete authentication system for **Cyber Sankalp – Automated CCTV VAPT Platform** with JWT-based authentication, role-based access control, and secure session management.

## Features

✅ **Backend**:
- User model with MongoDB/Beanie
- JWT token-based authentication
- Password hashing with bcrypt
- Password strength validation
- Auth middleware for route protection
- Role-based access control (admin/user)

✅ **Frontend**:
- Login & Signup pages with Cyber Sankalp dark theme
- Glassmorphism UI effects
- Password strength meter
- Real-time form validation
- Toast notifications
- Session persistence with localStorage
- Protected routes
- User info display in Sidebar & Topbar

## Setup Instructions

### 1. Backend Setup

#### Install Dependencies
```bash
cd backend
pip install passlib[bcrypt]==1.7.4 python-jose[cryptography]==3.3.0 python-multipart==0.0.9
```

#### Configure Environment Variables
Update `.env` file with JWT settings:
```env
JWT_SECRET=cyber-sankalp-cctv-vapt-secret-key-2025-change-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24
```

**⚠️ IMPORTANT**: Change the `JWT_SECRET` to a strong random string in production!

#### Start Backend Server
```bash
uvicorn app:app --reload
```

The backend will be available at `http://localhost:8000`

### 2. Frontend Setup

#### Start Development Server
```bash
cd frontend
npm run dev
```

The frontend will be available at `http://localhost:5173`

## API Endpoints

### Authentication Routes

All auth routes are prefixed with `/api/v1/auth`

#### 1. User Signup
```http
POST /api/v1/auth/signup
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "SecurePass@123"
}
```

**Response** (201 Created):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": "507f1f77bcf86cd799439011",
    "name": "John Doe",
    "email": "john@example.com",
    "role": "user",
    "created_at": "2025-01-22T10:30:00Z",
    "last_login": "2025-01-22T10:30:00Z"
  }
}
```

#### 2. User Login
```http
POST /api/v1/auth/login
Content-Type: application/json

{
  "email": "john@example.com",
  "password": "SecurePass@123"
}
```

**Response** (200 OK):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": "507f1f77bcf86cd799439011",
    "name": "John Doe",
    "email": "john@example.com",
    "role": "user",
    "created_at": "2025-01-22T10:30:00Z",
    "last_login": "2025-01-22T10:35:00Z"
  }
}
```

#### 3. Get Current User
```http
GET /api/v1/auth/me
Authorization: Bearer <access_token>
```

**Response** (200 OK):
```json
{
  "id": "507f1f77bcf86cd799439011",
  "name": "John Doe",
  "email": "john@example.com",
  "role": "user",
  "created_at": "2025-01-22T10:30:00Z",
  "last_login": "2025-01-22T10:35:00Z"
}
```

#### 4. Logout
```http
POST /api/v1/auth/logout
Authorization: Bearer <access_token>
```

**Response** (200 OK):
```json
{
  "message": "Successfully logged out",
  "success": true
}
```

## Password Requirements

Passwords must meet the following criteria:
- ✅ Minimum 8 characters
- ✅ At least one uppercase letter (A-Z)
- ✅ At least one lowercase letter (a-z)
- ✅ At least one digit (0-9)
- ✅ At least one special character (!@#$%^&*(),.?":{}|<>)

## Frontend Integration

### Using Authentication in Components

```typescript
import { useAuth } from "../contexts/AuthContext";

function MyComponent() {
  const { user, isAuthenticated, login, logout } = useAuth();

  if (!isAuthenticated) {
    return <div>Please login</div>;
  }

  return (
    <div>
      <h1>Welcome, {user.name}!</h1>
      <p>Role: {user.role}</p>
      <button onClick={logout}>Logout</button>
    </div>
  );
}
```

### Using Toast Notifications

```typescript
import { useToast } from "../contexts/ToastContext";

function MyComponent() {
  const { showToast } = useToast();

  const handleAction = () => {
    showToast("Action completed successfully!", "success");
    // Types: "success", "error", "warning", "info"
  };

  return <button onClick={handleAction}>Do Something</button>;
}
```

### Creating Protected Routes

```typescript
import ProtectedRoute from "./components/auth/ProtectedRoute";

<Route
  path="/dashboard"
  element={
    <ProtectedRoute>
      <Dashboard />
    </ProtectedRoute>
  }
/>
```

## Security Best Practices

### Backend
1. **JWT Secret**: Use a strong, random secret key (minimum 32 characters)
2. **HTTPS**: Always use HTTPS in production
3. **Token Expiration**: Tokens expire after 24 hours by default
4. **Password Hashing**: Passwords are hashed using bcrypt with automatic salt generation
5. **Input Validation**: All inputs are validated before processing
6. **Rate Limiting**: Consider adding rate limiting for login endpoints in production

### Frontend
1. **Token Storage**: Tokens are stored in localStorage (consider HTTP-only cookies for production)
2. **Auto-logout**: Users are automatically logged out when tokens expire
3. **CSRF Protection**: Not implemented (required if using cookies)
4. **XSS Protection**: React automatically escapes content

## Troubleshooting

### Backend Issues

**Problem**: `ModuleNotFoundError: No module named 'passlib'`
```bash
# Solution: Install dependencies
pip install passlib[bcrypt] python-jose[cryptography] python-multipart
```

**Problem**: `JWT decode error`
```bash
# Solution: Check JWT_SECRET in .env matches between signup and login
# Regenerate token by logging in again
```

**Problem**: `User already exists`
```bash
# Solution: Use a different email or delete the existing user from MongoDB
```

### Frontend Issues

**Problem**: `Cannot find module '../contexts/AuthContext'`
```bash
# Solution: Ensure all context files are created in src/contexts/
# Restart the development server
```

**Problem**: `Network Error` on login/signup
```bash
# Solution: Ensure backend is running on http://localhost:8000
# Check CORS settings in backend/app.py
```

**Problem**: Redirected to login after page refresh
```bash
# Solution: Check if token exists in localStorage
# Verify token is valid by calling /api/v1/auth/me
```

## Creating Admin Users

To create an admin user, you can either:

### Option 1: Modify User in MongoDB
```javascript
// In MongoDB shell or Compass
db.Users.updateOne(
  { email: "admin@example.com" },
  { $set: { role: "admin" } }
)
```

### Option 2: Create Admin via Script
Create a Python script in `backend/scripts/create_admin.py`:
```python
import asyncio
from models.user_mongo import UserDocument
from utils.auth_utils import hash_password
from core.db import mongo_connection

async def create_admin():
    await mongo_connection.connect()
    
    admin = UserDocument(
        name="Admin User",
        email="admin@cybersankalp.com",
        password_hash=hash_password("Admin@123"),
        role="admin"
    )
    
    await admin.insert()
    print(f"Admin user created: {admin.email}")

if __name__ == "__main__":
    asyncio.run(create_admin())
```

Run:
```bash
python scripts/create_admin.py
```

## Testing

### Manual Testing Checklist

- [ ] Signup with valid credentials
- [ ] Signup with weak password (should fail)
- [ ] Signup with duplicate email (should fail)
- [ ] Login with correct credentials
- [ ] Login with wrong password (should fail)
- [ ] Access protected route without login (should redirect)
- [ ] Access protected route with login (should work)
- [ ] Logout and verify redirect to login
- [ ] Refresh page and verify session persists
- [ ] Check user info displays in Sidebar and Topbar

### API Testing with cURL

```bash
# Signup
curl -X POST http://localhost:8000/api/v1/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"name":"Test User","email":"test@example.com","password":"Test@1234"}'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"Test@1234"}'

# Get Current User (replace TOKEN with actual token)
curl -X GET http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer TOKEN"
```

## Production Deployment

### Environment Variables
```env
# Production .env
MONGO_URI=mongodb+srv://user:password@cluster.mongodb.net/dbname
DATABASE_NAME=cybersankalp_prod
JWT_SECRET=<generate-strong-random-secret-minimum-32-chars>
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24
CORS_ORIGINS=https://yourdomain.com
```

### Security Checklist
- [ ] Change JWT_SECRET to a strong random value
- [ ] Enable HTTPS
- [ ] Configure CORS to allow only your domain
- [ ] Add rate limiting to auth endpoints
- [ ] Enable MongoDB authentication
- [ ] Set up monitoring and logging
- [ ] Consider using HTTP-only cookies instead of localStorage
- [ ] Add CSRF protection if using cookies
- [ ] Implement refresh tokens for better security

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review the implementation plan
3. Check backend logs for error messages
4. Verify environment variables are set correctly

---

**© 2025 Cyber Sankalp - Automated CCTV VAPT Platform**
