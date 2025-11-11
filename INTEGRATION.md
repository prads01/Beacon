# Frontend-Backend Integration Guide

This document explains how the Beacon frontend (Next.js) connects to the Beacon backend (FastAPI).

## Architecture Overview

```
┌─────────────────┐         HTTP/REST API        ┌─────────────────┐
│                 │ ◄──────────────────────────► │                 │
│  Next.js Web    │    http://localhost:8000     │  FastAPI        │
│  (Port 3000)    │                              │  (Port 8000)    │
│                 │                              │                 │
└─────────────────┘                              └─────────────────┘
```

## Configuration

### Frontend Configuration

1. **Environment Variables** (`web/.env.local`):
   ```bash
   NEXT_PUBLIC_API_URL=http://localhost:8000
   ```

2. **API Client** (`web/lib/api-client.ts`):
   - Singleton client instance
   - Typed methods for all backend endpoints
   - Built-in error handling

3. **React Hooks** (`web/hooks/use-api.ts`):
   - `useHealthCheck()` - Check backend connectivity
   - `useDashboard(projectId?)` - Fetch dashboard data
   - `useBenchmarks(projectId?)` - Fetch benchmark data
   - `useProjects()` - Fetch user projects
   - `useSkills(userId?)` - Fetch skill analysis
   - `useArchitecture(projectId)` - Fetch architecture data

### Backend Configuration

1. **Environment Variables** (`backend/.env`):
   ```bash
   HOST=0.0.0.0
   PORT=8000
   CORS_ORIGINS=http://localhost:3000,http://localhost:5173
   ANTHROPIC_API_KEY=your_api_key_here
   ```

2. **CORS Configuration** (`backend/main.py`):
   - Already configured to allow requests from `http://localhost:3000`
   - Allows credentials, all methods, and all headers

## Running the Application

### Start the Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

The backend will be available at `http://localhost:8000`

### Start the Frontend

```bash
cd web
npm install  # or pnpm install
npm run dev
```

The frontend will be available at `http://localhost:3000`

## API Endpoints

### Health Check
- `GET /health` - Check API health status

### Authentication
- `POST /api/auth/login` - User login
- `POST /api/auth/register` - User registration
- `GET /api/auth/me` - Get current user

### Dashboard
- `GET /api/dashboard` - Get dashboard data
- `GET /api/dashboard/todos` - Get todo list
- `POST /api/dashboard/todos` - Create todo
- `PUT /api/dashboard/todos/{id}` - Update todo
- `DELETE /api/dashboard/todos/{id}` - Delete todo

### Projects
- `GET /api/projects` - List all projects
- `GET /api/projects/{id}` - Get project details
- `POST /api/projects` - Create new project

### Benchmarks
- `GET /api/benchmarks` - List benchmarks
- `GET /api/benchmarks/summary` - Get benchmark summary
- `POST /api/benchmarks` - Upload benchmark data
- `POST /api/benchmarks/compare` - Compare code performance

### Skills
- `GET /api/skills` - Get skill analysis
- `POST /api/skills/analyze` - Analyze project skills

### Architecture
- `GET /api/architecture` - Get architecture visualization
- `POST /api/architecture/analyze` - Analyze project architecture

### Chat
- `POST /api/chat` - Send message to Beacon AI
- `GET /api/chat/history` - Get chat history

## Usage Examples

### Using the API Client Directly

```typescript
import { apiClient } from '@/lib/api-client';

// Check health
const health = await apiClient.healthCheck();

// Send chat message
const response = await apiClient.sendChatMessage("How can I optimize this code?");

// Get dashboard data
const dashboard = await apiClient.getDashboardData();
```

### Using React Hooks

```typescript
import { useDashboard, useHealthCheck } from '@/hooks/use-api';

function MyComponent() {
  const { isHealthy, isLoading } = useHealthCheck();
  const { data, isLoading: dashboardLoading, error } = useDashboard();

  if (!isHealthy) return <div>Backend is not available</div>;
  if (dashboardLoading) return <div>Loading...</div>;
  if (error) return <div>Error: {error.message}</div>;

  return <div>{/* Render dashboard data */}</div>;
}
```

## Authentication

Most endpoints require authentication using JWT tokens. To use authenticated endpoints:

1. Login to get a token:
   ```typescript
   const { access_token } = await apiClient.login(email, password);
   ```

2. Store the token (e.g., in localStorage or a state management solution)

3. Include the token in requests:
   ```typescript
   const user = await apiClient.getCurrentUser(access_token);
   ```

## Error Handling

The API client includes built-in error handling:

```typescript
try {
  const data = await apiClient.getDashboardData();
} catch (error) {
  if (error.status === 401) {
    // Handle unauthorized
  } else if (error.status === 404) {
    // Handle not found
  } else {
    // Handle other errors
  }
}
```

## Components Updated

The following components have been updated to use the API:

- `BeaconChat` - Uses real chat API instead of mock responses

## Next Steps

1. **Add Authentication**: Implement login/register pages
2. **Update Components**: Migrate remaining components from mock data to API calls
3. **Add Loading States**: Improve UX with proper loading indicators
4. **Error Boundaries**: Add React error boundaries for better error handling
5. **Caching**: Implement React Query or SWR for data caching

## Troubleshooting

### Backend Not Responding

1. Check if backend is running: `curl http://localhost:8000/health`
2. Check CORS settings in `backend/main.py`
3. Verify environment variables in `backend/.env`

### CORS Errors

Make sure `backend/.env` includes:
```bash
CORS_ORIGINS=http://localhost:3000
```

### API Client Errors

1. Check `NEXT_PUBLIC_API_URL` in `web/.env.local`
2. Ensure backend is running on the correct port
3. Check browser console for detailed error messages

## Required Setup

Before the integration will work properly, you need to:

1. **Set up Anthropic API Key** (Required for chat and AI features):
   - Get an API key from https://console.anthropic.com/settings/keys
   - Add to `backend/.env`: `ANTHROPIC_API_KEY=your_key_here`

2. **Set up Firebase** (Required for database):
   - Create a Firebase project at https://console.firebase.google.com/
   - Enable Cloud Firestore
   - Download service account JSON
   - Save as `backend/firebase-service-account.json`

3. **Optional: GitHub OAuth** (For authentication):
   - Create OAuth app at https://github.com/settings/developers
   - Add credentials to `backend/.env`
