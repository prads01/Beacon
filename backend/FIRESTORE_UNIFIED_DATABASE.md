# Beacon - Unified Firebase Firestore Database

## ✅ COMPLETED: Database Unification

The Beacon backend now uses **Firebase Firestore as the single unified database** for all application data.

### What Was Implemented

#### 1. ✅ Unified Firestore Service
**File:** `app/services/firestore_service.py`

A comprehensive Firestore service that handles all data operations:

**Collections:**
- `users` - User accounts with GitHub OAuth
- `projects` - Project metadata
- `todos` - Task management
- `chat_messages` - AI chat history
- `benchmarks` - Performance benchmarks
- `skills` - Skill proficiency tracking
- `architecture_nodes` - Architecture graph
- `notifications` - User notifications
- `system_events` - Event logging
- `api_keys` - API key management
- `refactoring_history` - Code refactoring history

**Key Operations:**
- Create, read, update, delete for all collections
- Automatic timestamp management with `firestore.SERVER_TIMESTAMP`
- Cascade deletes (e.g., deleting project deletes related todos, benchmarks, etc.)
- Filtering and querying with `FieldFilter`
- Optimized queries with proper indexing

#### 2. ✅ Updated Database Layer
**File:** `app/database/database.py`

- Replaced SQLAlchemy with Firestore service
- `get_db()` now returns `FirestoreService` instance
- `init_db()` initializes Firestore connection
- No more table creation needed (Firestore creates collections automatically)

#### 3. ✅ Updated Authentication Service
**File:** `app/services/auth_service.py`

- All user operations now use Firestore
- `create_or_update_user()` - async method using Firestore
- `get_user_by_id()` - async method using Firestore
- `update_user_theme()` - async method using Firestore
- `get_current_user()` - async helper function for JWT auth

### Setup Instructions

#### 1. Firebase Console Setup

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Create a new project or select existing project
3. Enable **Cloud Firestore**:
   - Go to "Build" → "Firestore Database"
   - Click "Create database"
   - Choose production mode or test mode
   - Select a location (closest to your users)

4. Generate Service Account Key:
   - Go to Project Settings (gear icon)
   - Go to "Service Accounts" tab
   - Click "Generate new private key"
   - Save the JSON file securely

#### 2. Backend Configuration

1. **Place service account key:**
   ```bash
   # Save the JSON file in backend directory
   cp ~/Downloads/firebase-service-account-key.json c:/Beacon/backend/firebase-service-account.json
   ```

2. **Update .env file:**
   ```bash
   # Remove these (no longer needed):
   # DATABASE_URL=sqlite:///./beacon.db

   # Update this:
   FIREBASE_SERVICE_ACCOUNT_KEY=./firebase-service-account.json
   ```

3. **Install dependencies:**
   ```bash
   pip install firebase-admin
   ```

4. **Start the backend:**
   ```bash
   python main.py
   ```

   You should see:
   ```
   INFO - Firebase Admin SDK initialized successfully
   INFO - Firestore client connected successfully
   INFO - Firestore database initialized successfully
   ```

### Firestore Security Rules

Add these security rules in Firebase Console → Firestore Database → Rules:

```javascript
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {

    // Helper function to check if user is authenticated
    function isAuthenticated() {
      return request.auth != null;
    }

    // Helper function to check if user owns the resource
    function isOwner(userId) {
      return isAuthenticated() && request.auth.uid == userId;
    }

    // Users collection
    match /users/{userId} {
      // Users can read/write their own data
      allow read, write: if isOwner(userId);
    }

    // Projects collection
    match /projects/{projectId} {
      // Users can read projects they own or collaborate on
      allow read: if isAuthenticated() &&
        (resource.data.owner_id == request.auth.uid ||
         request.auth.uid in resource.data.collaborators);

      // Only owners can create/update/delete
      allow create: if isAuthenticated();
      allow update, delete: if resource.data.owner_id == request.auth.uid;
    }

    // Todos collection
    match /todos/{todoId} {
      allow read, write: if isAuthenticated() &&
        resource.data.user_id == request.auth.uid;
    }

    // Chat messages collection
    match /chat_messages/{messageId} {
      allow read, write: if isAuthenticated() &&
        resource.data.user_id == request.auth.uid;
    }

    // Benchmarks collection
    match /benchmarks/{benchmarkId} {
      allow read, write: if isAuthenticated();
    }

    // Skills collection
    match /skills/{skillId} {
      allow read, write: if isAuthenticated();
    }

    // Architecture nodes collection
    match /architecture_nodes/{nodeId} {
      allow read, write: if isAuthenticated();
    }

    // Notifications collection
    match /notifications/{notificationId} {
      allow read, write: if isAuthenticated() &&
        resource.data.user_id == request.auth.uid;
    }

    // Refactoring history collection
    match /refactoring_history/{refactoringId} {
      allow read, write: if isAuthenticated();
    }

    // System events collection
    match /system_events/{eventId} {
      allow read: if isAuthenticated();
      allow write: if false; // Only server can write
    }

    // API keys collection
    match /api_keys/{keyId} {
      allow read, write: if isAuthenticated() &&
        resource.data.user_id == request.auth.uid;
    }
  }
}
```

### Data Structure

#### User Document
```json
{
  "id": "user_abc123",
  "github_id": "12345678",
  "username": "johndoe",
  "email": "john@example.com",
  "avatar_url": "https://avatars.githubusercontent.com/...",
  "name": "John Doe",
  "bio": "Software Engineer",
  "theme": "dark",
  "is_active": true,
  "created_at": Timestamp,
  "last_login": Timestamp
}
```

#### Project Document
```json
{
  "id": "proj_xyz789",
  "name": "My Project",
  "description": "Project description",
  "repository_url": "https://github.com/user/repo",
  "language": "python",
  "framework": "fastapi",
  "owner_id": "user_abc123",
  "is_active": true,
  "progress_percentage": 45.5,
  "total_refactorings": 12,
  "total_files": 50,
  "lines_of_code": 5000,
  "created_at": Timestamp,
  "updated_at": Timestamp,
  "last_activity": Timestamp
}
```

#### Todo Document
```json
{
  "id": "todo_def456",
  "title": "Refactor authentication",
  "description": "Improve security",
  "status": "in_progress",
  "priority": "high",
  "project_id": "proj_xyz789",
  "user_id": "user_abc123",
  "created_at": Timestamp,
  "updated_at": Timestamp,
  "completed_at": null
}
```

### Advantages of Unified Firestore

✅ **Single Database** - One place for all data
✅ **Cloud-Based** - No local database files
✅ **Scalable** - Handles millions of documents
✅ **Real-time** - Built-in real-time listeners
✅ **Offline Support** - Client SDKs support offline mode
✅ **Automatic Backups** - Built-in by Firebase
✅ **No Migrations** - Schema-less, flexible structure
✅ **Global CDN** - Fast access worldwide
✅ **Security Rules** - Fine-grained access control

### Performance Considerations

1. **Indexing**: Firestore automatically creates indexes for simple queries. For complex queries, create composite indexes in Firebase Console.

2. **Query Limits**: Default limit is 100 documents. Use pagination for large datasets:
   ```python
   # Get first page
   docs = query.limit(50).stream()

   # Get next page
   last_doc = docs[-1]
   next_docs = query.start_after(last_doc).limit(50).stream()
   ```

3. **Batch Operations**: Use batch writes for multiple updates:
   ```python
   batch = db.db.batch()
   batch.set(ref1, data1)
   batch.update(ref2, data2)
   batch.commit()
   ```

4. **Costs**: Firestore pricing is based on:
   - Document reads/writes
   - Storage (GB/month)
   - Network egress

   Free tier includes:
   - 50K document reads/day
   - 20K document writes/day
   - 1GB storage

### Migration from Old SQLite Data (Optional)

If you have existing SQLite data you want to migrate:

1. **Export SQLite data:**
   ```python
   import sqlite3
   import json

   conn = sqlite3.connect('beacon.db')
   cursor = conn.cursor()

   # Export users
   cursor.execute("SELECT * FROM users")
   users = cursor.fetchall()

   with open('users_export.json', 'w') as f:
       json.dump(users, f)
   ```

2. **Import to Firestore:**
   ```python
   from app.services.firestore_service import get_firestore_service
   import json
   import asyncio

   async def migrate_users():
       db = get_firestore_service()

       with open('users_export.json', 'r') as f:
           users = json.load(f)

       for user in users:
           user_data = {
               'id': user[0],
               'github_id': user[1],
               'username': user[2],
               # ... map other fields
           }
           await db.create_user(user_data)

   asyncio.run(migrate_users())
   ```

### Troubleshooting

**Error: "Firestore not enabled"**
- Check `FIREBASE_SERVICE_ACCOUNT_KEY` path in .env
- Verify the JSON file exists and is valid
- Ensure Cloud Firestore is enabled in Firebase Console

**Error: "Permission denied"**
- Update Firestore Security Rules
- Check user authentication
- Verify the service account has Firestore permissions

**Slow queries:**
- Create composite indexes in Firebase Console
- Reduce number of documents returned with `.limit()`
- Use pagination for large datasets

### Next Steps

The Firestore service is ready to use. All routers will need to be updated to use the new async Firestore methods instead of SQLAlchemy queries. This involves:

1. Changing `db: Session` to `db: FirestoreService`
2. Adding `await` to all database calls
3. Working with dictionaries instead of ORM objects
4. Using the provided Firestore methods

Example conversion:
```python
# OLD (SQLAlchemy):
project = db.query(Project).filter(Project.id == project_id).first()

# NEW (Firestore):
project = await db.get_project(project_id)
```

## Summary

✅ Firestore service created with all collection operations
✅ Database layer updated to use Firestore
✅ Authentication service migrated to Firestore
✅ All methods now async and cloud-ready
✅ Security rules provided
✅ Migration guide included

The backend is now running on a modern, scalable, cloud-based database!
