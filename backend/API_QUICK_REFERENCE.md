# Beacon API - Quick Reference Guide

## Base URL
```
http://localhost:8000/api
```

## Authentication

All endpoints (except `/auth/*`) require JWT authentication:
```
Authorization: Bearer {jwt_token}
```

### Get JWT Token
```http
POST /auth/github/callback
Content-Type: application/json

{
  "code": "github_oauth_code"
}

Response:
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "user": {...}
}
```

## Core Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/github/callback` | Exchange GitHub code for JWT |
| GET | `/auth/me` | Get current user profile |
| PUT | `/auth/me` | Update user profile |
| POST | `/auth/theme` | Toggle theme (dark/light) |
| POST | `/auth/logout` | Logout user |

### Projects
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/projects/` | Create new project |
| GET | `/projects/` | Get all user projects |
| GET | `/projects/{id}` | Get specific project |
| PUT | `/projects/{id}` | Update project |
| POST | `/projects/{id}/switch` | Set as active project |
| DELETE | `/projects/{id}` | Delete project |

### Dashboard
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/dashboard/` | Get dashboard stats |
| PUT | `/dashboard/progress` | Update project progress |
| GET | `/dashboard/todos` | Get todo list |
| POST | `/dashboard/todos` | Create todo item |
| PUT | `/dashboard/todos/{id}` | Update todo |
| DELETE | `/dashboard/todos/{id}` | Delete todo |
| POST | `/dashboard/insights` | Get AI insights |

### Chat
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/chat/` | Send message to AI |
| GET | `/chat/history` | Get chat history |
| DELETE | `/chat/history` | Clear chat history |

### Benchmarks (with Claude AI)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/benchmarks/` | Upload benchmark data |
| GET | `/benchmarks/summary` | Get benchmark summary |
| GET | `/benchmarks/file/{path}` | Get file benchmarks |
| POST | `/benchmarks/insights` | Get AI insights (Claude) |
| POST | `/benchmarks/compare` | Compare code (Claude) |

### Skills (with Claude AI)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/skills/` | Get skill map |
| PUT | `/skills/{id}` | Update skill proficiency |
| POST | `/skills/insights` | Get career insights (Claude) |
| POST | `/skills/calculate/{project_id}` | Auto-detect skills (Claude) |

### Architecture (with Claude AI)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/architecture/analyze` | Analyze project (Claude) |
| GET | `/architecture/graph/{project_id}` | Get architecture graph |
| GET | `/architecture/node/{node_id}` | Get node details |
| POST | `/architecture/summary` | Get summary (Claude) |

### Notifications
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/notifications/` | Send notification |
| GET | `/notifications/` | Get notifications |
| PUT | `/notifications/{id}/read` | Mark as read |
| PUT | `/notifications/read-all` | Mark all as read |
| DELETE | `/notifications/{id}` | Delete notification |

### Admin
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/admin/status` | Get system status |
| POST | `/admin/cleanup` | Cleanup old data |
| GET | `/admin/api-keys` | Get API keys |
| POST | `/admin/api-keys` | Create API key |
| PUT | `/admin/api-keys/{id}/toggle` | Toggle API key |
| DELETE | `/admin/api-keys/{id}` | Delete API key |

## Example Usage (JavaScript/React)

### Setup Axios Instance
```javascript
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to all requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default api;
```

### GitHub OAuth Flow
```javascript
// 1. Redirect to GitHub
const githubAuthUrl = `https://github.com/login/oauth/authorize?client_id=${GITHUB_CLIENT_ID}&redirect_uri=${REDIRECT_URI}&scope=user:email`;
window.location.href = githubAuthUrl;

// 2. Handle callback
const params = new URLSearchParams(window.location.search);
const code = params.get('code');

if (code) {
  const response = await api.post('/auth/github/callback', { code });
  localStorage.setItem('token', response.data.access_token);
  localStorage.setItem('user', JSON.stringify(response.data.user));
}
```

### Get Dashboard Data
```javascript
const dashboard = await api.get('/dashboard/');
console.log(dashboard.data);
// {
//   total_projects: 5,
//   active_project: {...},
//   total_todos: 12,
//   completed_todos: 8,
//   average_improvement: 35.5,
//   ...
// }
```

### Create Project
```javascript
const project = await api.post('/projects/', {
  name: 'My New Project',
  description: 'A cool project',
  repository_url: 'https://github.com/user/repo',
  language: 'python',
  framework: 'fastapi'
});
```

### Get AI Benchmark Insights
```javascript
const insights = await api.post('/benchmarks/insights', {
  project_id: 'proj_abc123'
});
console.log(insights.data.insight);
// AI-generated insights from Claude about performance
```

### Compare Code Performance
```javascript
const comparison = await api.post('/benchmarks/compare', {
  before_code: 'def slow_function():\n  ...',
  after_code: 'def fast_function():\n  ...',
  language: 'python'
});
console.log(comparison.data.analysis);
// Claude analysis of performance differences
```

### Get Skill Insights
```javascript
const skillInsights = await api.post('/skills/insights', {
  project_id: 'proj_abc123'
});
console.log(skillInsights.data.insight);
// Career development advice from Claude
console.log(skillInsights.data.recommendations);
// Learning path recommendations
```

### Analyze Architecture
```javascript
const analysis = await api.post('/architecture/analyze', {
  project_id: 'proj_abc123',
  code_samples: [
    { path: 'main.py', code: '...' },
    { path: 'utils.py', code: '...' }
  ],
  file_structure: { ... }
});
console.log(analysis.data.analysis);
// Claude analysis of architecture patterns
```

### Chat with AI
```javascript
const response = await api.post('/chat/', {
  message: 'How can I improve this code?',
  project_id: 'proj_abc123',
  context: { file: 'app.py' }
});
console.log(response.data.content);
// Claude response
```

### Create Todo
```javascript
const todo = await api.post('/dashboard/todos', {
  title: 'Refactor authentication',
  description: 'Improve security',
  priority: 'high',
  project_id: 'proj_abc123'
});
```

### Get Notifications
```javascript
const notifications = await api.get('/notifications/?unread_only=true');
notifications.data.forEach(notif => {
  console.log(notif.title, notif.message);
});
```

## Response Formats

### Success Response
```json
{
  "data": {...},
  "message": "Success"
}
```

### Error Response
```json
{
  "detail": "Error message"
}
```

### Common HTTP Status Codes
- `200` - Success
- `201` - Created
- `204` - No Content (successful deletion)
- `400` - Bad Request
- `401` - Unauthorized (missing/invalid token)
- `404` - Not Found
- `500` - Internal Server Error

## Environment Setup

Frontend should set these environment variables:
```bash
VITE_API_BASE_URL=http://localhost:8000/api
VITE_GITHUB_CLIENT_ID=your_github_client_id
VITE_GITHUB_REDIRECT_URI=http://localhost:3000/auth/callback
```

## CORS Configuration

Backend is configured to accept requests from:
- `http://localhost:3000` (React default)
- `http://localhost:5173` (Vite default)

Add more origins in backend `.env`:
```
CORS_ORIGINS=http://localhost:3000,http://localhost:5173,https://yourdomain.com
```

## Rate Limiting

Currently no rate limiting is implemented. Should be added in production.

## WebSocket Support

Not currently implemented. Future feature for real-time notifications.

## File Upload

Currently not implemented. Benchmarks and code analysis accept code as strings.

## Pagination

Add query parameters for pagination:
```
GET /dashboard/todos?limit=20&offset=0
```

## Filtering

Some endpoints support filtering:
```
GET /notifications/?unread_only=true
GET /chat/history?project_id=proj_abc123&limit=50
```

## Testing Endpoints

Use the interactive API docs at:
- http://localhost:8000/docs (Swagger UI)
- http://localhost:8000/redoc (ReDoc)

Or use curl:
```bash
# Health check
curl http://localhost:8000/health

# Get dashboard (with auth)
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:8000/api/dashboard/
```
