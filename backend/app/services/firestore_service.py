"""
Unified Firestore Service for All Beacon Data.

This service replaces both SQLite and the old Firebase service,
providing a single cloud-based database for all application data.
"""

import os
from typing import Optional, List, Dict, Any
from datetime import datetime
import firebase_admin
from firebase_admin import credentials, firestore
from google.cloud.firestore_v1 import FieldFilter

from app.utils.logger import get_logger

logger = get_logger(__name__)


class FirestoreService:
    """Unified Firestore service for all Beacon data."""

    def __init__(self):
        """Initialize Firestore connection."""
        self.db = None
        self.collections = {
            'users': 'users',
            'projects': 'projects',
            'todos': 'todos',
            'chat_messages': 'chat_messages',
            'benchmarks': 'benchmarks',
            'skills': 'skills',
            'architecture_nodes': 'architecture_nodes',
            'notifications': 'notifications',
            'system_events': 'system_events',
            'api_keys': 'api_keys',
            'refactoring_history': 'refactoring_history'
        }
        self._initialize_firestore()

    def _initialize_firestore(self):
        """Initialize Firebase Admin SDK."""
        try:
            # Check if Firebase is already initialized
            if not firebase_admin._apps:
                # Get service account key path from environment
                service_account_path = os.getenv("FIREBASE_SERVICE_ACCOUNT_KEY")

                if not service_account_path:
                    logger.warning(
                        "FIREBASE_SERVICE_ACCOUNT_KEY not set. "
                        "Firestore storage will be disabled. "
                        "Set this in .env to enable cloud storage."
                    )
                    return

                if not os.path.exists(service_account_path):
                    logger.error(f"Firebase service account key not found at: {service_account_path}")
                    return

                # Initialize Firebase app
                cred = credentials.Certificate(service_account_path)
                firebase_admin.initialize_app(cred)

                logger.info("Firebase Admin SDK initialized successfully")

            # Get Firestore client
            self.db = firestore.client()
            logger.info("Firestore client connected successfully")

        except Exception as e:
            logger.error(f"Failed to initialize Firestore: {e}")
            self.db = None

    def is_enabled(self) -> bool:
        """Check if Firestore is properly initialized and enabled."""
        return self.db is not None

    # ==================== USER OPERATIONS ====================

    async def create_user(self, user_data: Dict[str, Any]) -> Optional[str]:
        """Create a new user."""
        if not self.is_enabled():
            return None

        try:
            user_id = user_data.get('id')
            user_data['created_at'] = firestore.SERVER_TIMESTAMP
            user_data['last_login'] = firestore.SERVER_TIMESTAMP

            self.db.collection(self.collections['users']).document(user_id).set(user_data)
            logger.info(f"Created user: {user_id}")
            return user_id
        except Exception as e:
            logger.error(f"Failed to create user: {e}")
            return None

    async def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user by ID."""
        if not self.is_enabled():
            return None

        try:
            doc = self.db.collection(self.collections['users']).document(user_id).get()
            if doc.exists:
                data = doc.to_dict()
                data['id'] = doc.id
                return data
            return None
        except Exception as e:
            logger.error(f"Failed to get user {user_id}: {e}")
            return None

    async def get_user_by_github_id(self, github_id: str) -> Optional[Dict[str, Any]]:
        """Get user by GitHub ID."""
        if not self.is_enabled():
            return None

        try:
            query = self.db.collection(self.collections['users']).where(
                filter=FieldFilter('github_id', '==', github_id)
            ).limit(1)

            docs = query.stream()
            for doc in docs:
                data = doc.to_dict()
                data['id'] = doc.id
                return data
            return None
        except Exception as e:
            logger.error(f"Failed to get user by github_id {github_id}: {e}")
            return None

    async def update_user(self, user_id: str, updates: Dict[str, Any]) -> bool:
        """Update user data."""
        if not self.is_enabled():
            return False

        try:
            updates['updated_at'] = firestore.SERVER_TIMESTAMP
            self.db.collection(self.collections['users']).document(user_id).update(updates)
            logger.info(f"Updated user: {user_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to update user {user_id}: {e}")
            return False

    # ==================== PROJECT OPERATIONS ====================

    async def create_project(self, project_data: Dict[str, Any]) -> Optional[str]:
        """Create a new project."""
        if not self.is_enabled():
            return None

        try:
            project_id = project_data.get('id')
            project_data['created_at'] = firestore.SERVER_TIMESTAMP
            project_data['updated_at'] = firestore.SERVER_TIMESTAMP
            project_data['last_activity'] = firestore.SERVER_TIMESTAMP

            self.db.collection(self.collections['projects']).document(project_id).set(project_data)
            logger.info(f"Created project: {project_id}")
            return project_id
        except Exception as e:
            logger.error(f"Failed to create project: {e}")
            return None

    async def get_project(self, project_id: str) -> Optional[Dict[str, Any]]:
        """Get project by ID."""
        if not self.is_enabled():
            return None

        try:
            doc = self.db.collection(self.collections['projects']).document(project_id).get()
            if doc.exists:
                data = doc.to_dict()
                data['id'] = doc.id
                return data
            return None
        except Exception as e:
            logger.error(f"Failed to get project {project_id}: {e}")
            return None

    async def get_user_projects(self, user_id: str) -> List[Dict[str, Any]]:
        """Get all projects for a user."""
        if not self.is_enabled():
            return []

        try:
            query = self.db.collection(self.collections['projects']).where(
                filter=FieldFilter('owner_id', '==', user_id)
            ).order_by('last_activity', direction=firestore.Query.DESCENDING)

            docs = query.stream()
            projects = []
            for doc in docs:
                data = doc.to_dict()
                data['id'] = doc.id
                projects.append(data)

            logger.info(f"Retrieved {len(projects)} projects for user {user_id}")
            return projects
        except Exception as e:
            logger.error(f"Failed to get projects for user {user_id}: {e}")
            return []

    async def update_project(self, project_id: str, updates: Dict[str, Any]) -> bool:
        """Update project data."""
        if not self.is_enabled():
            return False

        try:
            updates['updated_at'] = firestore.SERVER_TIMESTAMP
            updates['last_activity'] = firestore.SERVER_TIMESTAMP
            self.db.collection(self.collections['projects']).document(project_id).update(updates)
            logger.info(f"Updated project: {project_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to update project {project_id}: {e}")
            return False

    async def set_active_project(self, user_id: str, project_id: str) -> bool:
        """Set one active project for a user, deactivate others."""
        if not self.is_enabled():
            return False
        try:
            query = self.db.collection(self.collections['projects']).where(
                filter=FieldFilter('owner_id', '==', user_id)
            )
            for doc in query.stream():
                doc.reference.update({'is_active': False})
            self.db.collection(self.collections['projects']).document(project_id).update({
                'is_active': True,
                'last_activity': firestore.SERVER_TIMESTAMP
            })
            return True
        except Exception as e:
            logger.error(f"Failed to set active project {project_id}: {e}")
            return False

    async def delete_project(self, project_id: str) -> bool:
        """Delete a project and all related data."""
        if not self.is_enabled():
            return False

        try:
            # Delete project document
            self.db.collection(self.collections['projects']).document(project_id).delete()

            # Delete related todos
            await self._delete_collection_where(self.collections['todos'], 'project_id', project_id)

            # Delete related benchmarks
            await self._delete_collection_where(self.collections['benchmarks'], 'project_id', project_id)

            # Delete related skills
            await self._delete_collection_where(self.collections['skills'], 'project_id', project_id)

            # Delete related architecture nodes
            await self._delete_collection_where(self.collections['architecture_nodes'], 'project_id', project_id)

            logger.info(f"Deleted project and related data: {project_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to delete project {project_id}: {e}")
            return False

    async def _delete_collection_where(self, collection: str, field: str, value: Any):
        """Helper to delete documents matching a filter."""
        if not self.is_enabled():
            return

        try:
            docs = self.db.collection(collection).where(filter=FieldFilter(field, '==', value)).stream()
            for doc in docs:
                doc.reference.delete()
        except Exception as e:
            logger.error(f"Failed to delete from {collection} where {field}={value}: {e}")

    # ==================== HISTORY EXTRA METHODS ====================
    async def delete_refactoring(self, doc_id: str) -> bool:
        if not self.is_enabled():
            return False
        try:
            self.db.collection(self.collections['refactoring_history']).document(doc_id).delete()
            return True
        except Exception as e:
            logger.error(f"Failed to delete refactoring {doc_id}: {e}")
            return False

    async def get_refactorings_by_file(self, file_path: str, limit: int = 50) -> List[Dict[str, Any]]:
        if not self.is_enabled():
            return []
        try:
            query = self.db.collection(self.collections['refactoring_history']).where(
                filter=FieldFilter('file_path', '==', file_path)
            ).order_by('timestamp', direction=firestore.Query.DESCENDING).limit(limit)
            return [dict(doc.to_dict(), id=doc.id) for doc in query.stream()]
        except Exception as e:
            logger.error(f"Failed to get refactorings by file: {e}")
            return []

    async def get_statistics(self) -> Dict[str, Any]:
        if not self.is_enabled():
            return {
                'total_refactorings': 0,
                'average_confidence': 0.0,
                'languages': [],
                'goals': {}
            }
        try:
            docs = self.db.collection(self.collections['refactoring_history']).stream()
            total = 0
            conf_sum = 0.0
            langs = set()
            goals: Dict[str, int] = {}
            for doc in docs:
                d = doc.to_dict()
                total += 1
                conf_sum += float(d.get('scores', {}).get('confidence', d.get('confidence_score', 0.0)) or 0.0)
                lang = (d.get('metadata', {}) or {}).get('language') or d.get('language')
                if lang:
                    langs.add(lang)
                goal = d.get('goal')
                if goal:
                    goals[goal] = goals.get(goal, 0) + 1
            avg_conf = (conf_sum / total) if total else 0.0
            return {
                'total_refactorings': total,
                'average_confidence': round(avg_conf, 3),
                'languages': sorted(list(langs)),
                'goals': goals
            }
        except Exception as e:
            logger.error(f"Failed to build statistics: {e}")
            return {
                'total_refactorings': 0,
                'average_confidence': 0.0,
                'languages': [],
                'goals': {}
            }

    async def search_by_code_similarity(self, code_snippet: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Placeholder: Firestore has no full-text contains; return most recent entries.
        TODO: Integrate with external search or store n-gram index.
        """
        if not self.is_enabled():
            return []
        try:
            query = self.db.collection(self.collections['refactoring_history']).order_by(
                'timestamp', direction=firestore.Query.DESCENDING
            ).limit(limit)
            return [dict(doc.to_dict(), id=doc.id) for doc in query.stream()]
        except Exception as e:
            logger.error(f"Failed to search similar code: {e}")
            return []

    # ==================== BENCHMARK OPERATIONS ====================
    async def create_benchmark(self, data: Dict[str, Any]) -> Optional[str]:
        if not self.is_enabled():
            return None
        try:
            bid = data.get('id') or self.db.collection(self.collections['benchmarks']).document().id
            self.db.collection(self.collections['benchmarks']).document(bid).set({
                **data,
                'created_at': firestore.SERVER_TIMESTAMP
            })
            return bid
        except Exception as e:
            logger.error(f"Failed to create benchmark: {e}")
            return None

    async def get_benchmarks_for_projects(self, project_ids: List[str]) -> List[Dict[str, Any]]:
        if not self.is_enabled() or not project_ids:
            return []
        try:
            results: List[Dict[str, Any]] = []
            for i in range(0, len(project_ids), 10):
                batch = project_ids[i:i+10]
                query = self.db.collection(self.collections['benchmarks']).where(
                    filter=FieldFilter('project_id', 'in', batch)
                )
                for doc in query.stream():
                    d = doc.to_dict(); d['id'] = doc.id; results.append(d)
            return results
        except Exception as e:
            logger.error(f"Failed to get benchmarks: {e}")
            return []

    async def get_benchmarks_by_file(self, project_ids: List[str], file_path: str) -> List[Dict[str, Any]]:
        if not self.is_enabled() or not project_ids:
            return []
        try:
            results: List[Dict[str, Any]] = []
            for i in range(0, len(project_ids), 10):
                batch = project_ids[i:i+10]
                query = self.db.collection(self.collections['benchmarks']).where(
                    filter=FieldFilter('project_id', 'in', batch)
                ).where(filter=FieldFilter('file_path', '==', file_path))
                for doc in query.stream():
                    d = doc.to_dict(); d['id'] = doc.id; results.append(d)
            return results
        except Exception as e:
            logger.error(f"Failed to get benchmarks by file: {e}")
            return []

    # ==================== TODO OPERATIONS ====================
    async def create_todo(self, data: Dict[str, Any]) -> Optional[str]:
        if not self.is_enabled():
            return None
        try:
            tid = data.get('id') or self.db.collection(self.collections['todos']).document().id
            self.db.collection(self.collections['todos']).document(tid).set({
                **data,
                'created_at': firestore.SERVER_TIMESTAMP,
                'updated_at': firestore.SERVER_TIMESTAMP
            })
            return tid
        except Exception as e:
            logger.error(f"Failed to create todo: {e}")
            return None

    async def get_todos_for_user(self, user_id: str, project_id: Optional[str] = None) -> List[Dict[str, Any]]:
        if not self.is_enabled():
            return []
        try:
            base = self.db.collection(self.collections['todos']).where(
                filter=FieldFilter('user_id', '==', user_id)
            )
            if project_id:
                base = base.where(filter=FieldFilter('project_id', '==', project_id))
            return [dict(doc.to_dict(), id=doc.id) for doc in base.stream()]
        except Exception as e:
            logger.error(f"Failed to get todos: {e}")
            return []

    async def update_todo(self, todo_id: str, updates: Dict[str, Any]) -> bool:
        if not self.is_enabled():
            return False
        try:
            updates['updated_at'] = firestore.SERVER_TIMESTAMP
            self.db.collection(self.collections['todos']).document(todo_id).update(updates)
            return True
        except Exception as e:
            logger.error(f"Failed to update todo {todo_id}: {e}")
            return False

    async def delete_todo(self, todo_id: str) -> bool:
        if not self.is_enabled():
            return False
        try:
            self.db.collection(self.collections['todos']).document(todo_id).delete()
            return True
        except Exception as e:
            logger.error(f"Failed to delete todo {todo_id}: {e}")
            return False

    # ==================== TODO OPERATIONS ====================

    async def create_todo(self, todo_data: Dict[str, Any]) -> Optional[str]:
        """Create a new todo item."""
        if not self.is_enabled():
            return None

        try:
            todo_id = todo_data.get('id')
            todo_data['created_at'] = firestore.SERVER_TIMESTAMP
            todo_data['updated_at'] = firestore.SERVER_TIMESTAMP

            self.db.collection(self.collections['todos']).document(todo_id).set(todo_data)
            logger.info(f"Created todo: {todo_id}")
            return todo_id
        except Exception as e:
            logger.error(f"Failed to create todo: {e}")
            return None

    async def get_todos(self, project_id: Optional[str] = None, user_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get todos filtered by project or user."""
        if not self.is_enabled():
            return []

        try:
            query = self.db.collection(self.collections['todos'])

            if project_id:
                query = query.where(filter=FieldFilter('project_id', '==', project_id))
            if user_id:
                query = query.where(filter=FieldFilter('user_id', '==', user_id))

            query = query.order_by('created_at', direction=firestore.Query.DESCENDING)

            docs = query.stream()
            todos = []
            for doc in docs:
                data = doc.to_dict()
                data['id'] = doc.id
                todos.append(data)

            return todos
        except Exception as e:
            logger.error(f"Failed to get todos: {e}")
            return []

    async def update_todo(self, todo_id: str, updates: Dict[str, Any]) -> bool:
        """Update todo item."""
        if not self.is_enabled():
            return False

        try:
            updates['updated_at'] = firestore.SERVER_TIMESTAMP
            self.db.collection(self.collections['todos']).document(todo_id).update(updates)
            return True
        except Exception as e:
            logger.error(f"Failed to update todo {todo_id}: {e}")
            return False

    async def delete_todo(self, todo_id: str) -> bool:
        """Delete a todo item."""
        if not self.is_enabled():
            return False

        try:
            self.db.collection(self.collections['todos']).document(todo_id).delete()
            return True
        except Exception as e:
            logger.error(f"Failed to delete todo {todo_id}: {e}")
            return False

    # ==================== CHAT OPERATIONS ====================

    async def create_chat_message(self, message_data: Dict[str, Any]) -> Optional[str]:
        """Create a chat message."""
        if not self.is_enabled():
            return None

        try:
            message_id = message_data.get('id')
            message_data['created_at'] = firestore.SERVER_TIMESTAMP

            self.db.collection(self.collections['chat_messages']).document(message_id).set(message_data)
            return message_id
        except Exception as e:
            logger.error(f"Failed to create chat message: {e}")
            return None

    async def get_chat_history(self, user_id: str, project_id: Optional[str] = None, limit: int = 50) -> List[Dict[str, Any]]:
        """Get chat history for a user."""
        if not self.is_enabled():
            return []

        try:
            query = self.db.collection(self.collections['chat_messages']).where(
                filter=FieldFilter('user_id', '==', user_id)
            )

            if project_id:
                query = query.where(filter=FieldFilter('project_id', '==', project_id))

            query = query.order_by('created_at', direction=firestore.Query.DESCENDING).limit(limit)

            docs = query.stream()
            messages = []
            for doc in docs:
                data = doc.to_dict()
                data['id'] = doc.id
                messages.append(data)

            return list(reversed(messages))  # Return in chronological order
        except Exception as e:
            logger.error(f"Failed to get chat history: {e}")
            return []

    async def delete_chat_history(self, user_id: str, project_id: Optional[str] = None) -> bool:
        """Delete chat history."""
        if not self.is_enabled():
            return False

        try:
            query = self.db.collection(self.collections['chat_messages']).where(
                filter=FieldFilter('user_id', '==', user_id)
            )

            if project_id:
                query = query.where(filter=FieldFilter('project_id', '==', project_id))

            docs = query.stream()
            for doc in docs:
                doc.reference.delete()

            return True
        except Exception as e:
            logger.error(f"Failed to delete chat history: {e}")
            return False

    # ==================== BENCHMARK OPERATIONS ====================

    async def create_benchmark(self, benchmark_data: Dict[str, Any]) -> Optional[str]:
        """Create a benchmark record."""
        if not self.is_enabled():
            return None

        try:
            benchmark_id = benchmark_data.get('id')
            benchmark_data['created_at'] = firestore.SERVER_TIMESTAMP

            self.db.collection(self.collections['benchmarks']).document(benchmark_id).set(benchmark_data)
            return benchmark_id
        except Exception as e:
            logger.error(f"Failed to create benchmark: {e}")
            return None

    async def get_benchmarks(self, project_id: str, file_path: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get benchmarks for a project."""
        if not self.is_enabled():
            return []

        try:
            query = self.db.collection(self.collections['benchmarks']).where(
                filter=FieldFilter('project_id', '==', project_id)
            )

            if file_path:
                query = query.where(filter=FieldFilter('file_path', '==', file_path))

            query = query.order_by('created_at', direction=firestore.Query.DESCENDING)

            docs = query.stream()
            benchmarks = []
            for doc in docs:
                data = doc.to_dict()
                data['id'] = doc.id
                benchmarks.append(data)

            return benchmarks
        except Exception as e:
            logger.error(f"Failed to get benchmarks: {e}")
            return []

    # ==================== SKILL OPERATIONS ====================

    async def create_skill(self, skill_data: Dict[str, Any]) -> Optional[str]:
        """Create a skill record."""
        if not self.is_enabled():
            return None

        try:
            skill_id = skill_data.get('id')
            skill_data['created_at'] = firestore.SERVER_TIMESTAMP
            skill_data['updated_at'] = firestore.SERVER_TIMESTAMP

            self.db.collection(self.collections['skills']).document(skill_id).set(skill_data)
            return skill_id
        except Exception as e:
            logger.error(f"Failed to create skill: {e}")
            return None

    async def get_skills(self, project_id: str) -> List[Dict[str, Any]]:
        """Get skills for a project."""
        if not self.is_enabled():
            return []

        try:
            query = self.db.collection(self.collections['skills']).where(
                filter=FieldFilter('project_id', '==', project_id)
            ).order_by('proficiency_score', direction=firestore.Query.DESCENDING)

            docs = query.stream()
            skills = []
            for doc in docs:
                data = doc.to_dict()
                data['id'] = doc.id
                skills.append(data)

            return skills
        except Exception as e:
            logger.error(f"Failed to get skills: {e}")
            return []

    async def update_skill(self, skill_id: str, updates: Dict[str, Any]) -> bool:
        """Update skill data."""
        if not self.is_enabled():
            return False

        try:
            updates['updated_at'] = firestore.SERVER_TIMESTAMP
            self.db.collection(self.collections['skills']).document(skill_id).update(updates)
            return True
        except Exception as e:
            logger.error(f"Failed to update skill {skill_id}: {e}")
            return False

    # ==================== ARCHITECTURE OPERATIONS ====================

    async def create_architecture_node(self, node_data: Dict[str, Any]) -> Optional[str]:
        """Create an architecture node."""
        if not self.is_enabled():
            return None

        try:
            node_id = node_data.get('id')
            node_data['created_at'] = firestore.SERVER_TIMESTAMP
            node_data['updated_at'] = firestore.SERVER_TIMESTAMP

            self.db.collection(self.collections['architecture_nodes']).document(node_id).set(node_data)
            return node_id
        except Exception as e:
            logger.error(f"Failed to create architecture node: {e}")
            return None

    async def get_architecture_nodes(self, project_id: str) -> List[Dict[str, Any]]:
        """Get architecture nodes for a project."""
        if not self.is_enabled():
            return []

        try:
            query = self.db.collection(self.collections['architecture_nodes']).where(
                filter=FieldFilter('project_id', '==', project_id)
            )

            docs = query.stream()
            nodes = []
            for doc in docs:
                data = doc.to_dict()
                data['id'] = doc.id
                nodes.append(data)

            return nodes
        except Exception as e:
            logger.error(f"Failed to get architecture nodes: {e}")
            return []

    async def get_architecture_node(self, node_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific architecture node."""
        if not self.is_enabled():
            return None

        try:
            doc = self.db.collection(self.collections['architecture_nodes']).document(node_id).get()
            if doc.exists:
                data = doc.to_dict()
                data['id'] = doc.id
                return data
            return None
        except Exception as e:
            logger.error(f"Failed to get architecture node {node_id}: {e}")
            return None

    # ==================== NOTIFICATION OPERATIONS ====================

    async def create_notification(self, notification_data: Dict[str, Any]) -> Optional[str]:
        """Create a notification."""
        if not self.is_enabled():
            return None

        try:
            notification_id = notification_data.get('id')
            notification_data['created_at'] = firestore.SERVER_TIMESTAMP

            self.db.collection(self.collections['notifications']).document(notification_id).set(notification_data)
            return notification_id
        except Exception as e:
            logger.error(f"Failed to create notification: {e}")
            return None

    async def get_notifications(self, user_id: str, unread_only: bool = False, limit: int = 50) -> List[Dict[str, Any]]:
        """Get notifications for a user."""
        if not self.is_enabled():
            return []

        try:
            query = self.db.collection(self.collections['notifications']).where(
                filter=FieldFilter('user_id', '==', user_id)
            )

            if unread_only:
                query = query.where(filter=FieldFilter('is_read', '==', False))

            query = query.order_by('created_at', direction=firestore.Query.DESCENDING).limit(limit)

            docs = query.stream()
            notifications = []
            for doc in docs:
                data = doc.to_dict()
                data['id'] = doc.id
                notifications.append(data)

            return notifications
        except Exception as e:
            logger.error(f"Failed to get notifications: {e}")
            return []

    async def update_notification(self, notification_id: str, updates: Dict[str, Any]) -> bool:
        """Update notification."""
        if not self.is_enabled():
            return False

        try:
            self.db.collection(self.collections['notifications']).document(notification_id).update(updates)
            return True
        except Exception as e:
            logger.error(f"Failed to update notification {notification_id}: {e}")
            return False

    async def mark_all_notifications_read(self, user_id: str) -> bool:
        """Mark all notifications as read for a user."""
        if not self.is_enabled():
            return False

        try:
            query = self.db.collection(self.collections['notifications']).where(
                filter=FieldFilter('user_id', '==', user_id)
            ).where(filter=FieldFilter('is_read', '==', False))

            docs = query.stream()
            for doc in docs:
                doc.reference.update({'is_read': True})

            return True
        except Exception as e:
            logger.error(f"Failed to mark all notifications read: {e}")
            return False

    async def delete_notification(self, notification_id: str) -> bool:
        """Delete a notification."""
        if not self.is_enabled():
            return False

        try:
            self.db.collection(self.collections['notifications']).document(notification_id).delete()
            return True
        except Exception as e:
            logger.error(f"Failed to delete notification {notification_id}: {e}")
            return False

    # ==================== REFACTORING HISTORY OPERATIONS ====================

    async def store_refactoring(self, refactoring_data: Dict[str, Any]) -> Optional[str]:
        """Store a refactoring entry."""
        if not self.is_enabled():
            return None

        try:
            refactoring_data['created_at'] = firestore.SERVER_TIMESTAMP
            refactoring_data['timestamp'] = datetime.utcnow().isoformat()

            doc_ref = self.db.collection(self.collections['refactoring_history']).document()
            doc_ref.set(refactoring_data)

            doc_id = doc_ref.id
            logger.info(f"Stored refactoring: {doc_id}")
            return doc_id
        except Exception as e:
            logger.error(f"Failed to store refactoring: {e}")
            return None

    async def get_refactoring(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific refactoring entry."""
        if not self.is_enabled():
            return None

        try:
            doc = self.db.collection(self.collections['refactoring_history']).document(doc_id).get()
            if doc.exists:
                data = doc.to_dict()
                data['id'] = doc.id
                return data
            return None
        except Exception as e:
            logger.error(f"Failed to get refactoring {doc_id}: {e}")
            return None

    async def get_all_refactorings(
        self,
        limit: int = 100,
        language: Optional[str] = None,
        goal: Optional[str] = None,
        min_confidence: Optional[float] = None
    ) -> List[Dict[str, Any]]:
        """Get all refactoring entries with optional filters."""
        if not self.is_enabled():
            return []

        try:
            query = self.db.collection(self.collections['refactoring_history'])

            if language:
                query = query.where(filter=FieldFilter('metadata.language', '==', language))
            if goal:
                query = query.where(filter=FieldFilter('goal', '==', goal))
            if min_confidence is not None:
                query = query.where(filter=FieldFilter('scores.confidence', '>=', min_confidence))

            query = query.order_by('timestamp', direction=firestore.Query.DESCENDING).limit(limit)

            docs = query.stream()
            results = []
            for doc in docs:
                data = doc.to_dict()
                data['id'] = doc.id
                results.append(data)

            return results
        except Exception as e:
            logger.error(f"Failed to get refactorings: {e}")
            return []

    # =============== ADDITIONAL HISTORY AND UTILS ===============
    async def delete_refactoring(self, doc_id: str) -> bool:
        if not self.is_enabled():
            return False
        try:
            self.db.collection(self.collections['refactoring_history']).document(doc_id).delete()
            return True
        except Exception as e:
            logger.error(f"Failed to delete refactoring {doc_id}: {e}")
            return False

    async def get_refactorings_by_file(self, file_path: str, limit: int = 50) -> List[Dict[str, Any]]:
        if not self.is_enabled():
            return []
        try:
            query = self.db.collection(self.collections['refactoring_history']).where(
                filter=FieldFilter('file_path', '==', file_path)
            ).order_by('timestamp', direction=firestore.Query.DESCENDING).limit(limit)
            return [dict(doc.to_dict(), id=doc.id) for doc in query.stream()]
        except Exception as e:
            logger.error(f"Failed to get file history: {e}")
            return []

    async def get_statistics(self) -> Dict[str, Any]:
        if not self.is_enabled():
            return {'total_refactorings': 0, 'average_confidence': 0.0, 'languages': [], 'goals': {}}
        try:
            total = 0
            conf_sum = 0.0
            langs = set()
            goals: Dict[str, int] = {}
            for doc in self.db.collection(self.collections['refactoring_history']).stream():
                d = doc.to_dict()
                total += 1
                conf_sum += float((d.get('scores') or {}).get('confidence') or d.get('confidence_score') or 0.0)
                lang = (d.get('metadata') or {}).get('language') or d.get('language')
                if lang:
                    langs.add(lang)
                goal = d.get('goal')
                if goal:
                    goals[goal] = goals.get(goal, 0) + 1
            return {
                'total_refactorings': total,
                'average_confidence': round(conf_sum / total, 3) if total else 0.0,
                'languages': sorted(list(langs)),
                'goals': goals,
            }
        except Exception as e:
            logger.error(f"Failed to compute statistics: {e}")
            return {'total_refactorings': 0, 'average_confidence': 0.0, 'languages': [], 'goals': {}}

    async def search_by_code_similarity(self, code_snippet: str, limit: int = 10) -> List[Dict[str, Any]]:
        """TODO: Implement proper similarity via vector store or external search.
        Returns recent entries as placeholder.
        """
        if not self.is_enabled():
            return []
        try:
            q = self.db.collection(self.collections['refactoring_history']).order_by('timestamp', direction=firestore.Query.DESCENDING).limit(limit)
            return [dict(doc.to_dict(), id=doc.id) for doc in q.stream()]
        except Exception as e:
            logger.error(f"Failed to search by similarity: {e}")
            return []

    # ==================== BENCHMARK OPERATIONS ====================
    async def create_benchmark(self, data: Dict[str, Any]) -> Optional[str]:
        if not self.is_enabled():
            return None
        try:
            bid = data.get('id') or self.db.collection(self.collections['benchmarks']).document().id
            self.db.collection(self.collections['benchmarks']).document(bid).set({
                **data,
                'created_at': firestore.SERVER_TIMESTAMP
            })
            return bid
        except Exception as e:
            logger.error(f"Failed to create benchmark: {e}")
            return None

    async def get_benchmarks_for_projects(self, project_ids: List[str]) -> List[Dict[str, Any]]:
        if not self.is_enabled() or not project_ids:
            return []
        try:
            results: List[Dict[str, Any]] = []
            for i in range(0, len(project_ids), 10):
                batch = project_ids[i:i+10]
                q = self.db.collection(self.collections['benchmarks']).where(
                    filter=FieldFilter('project_id', 'in', batch)
                )
                for doc in q.stream():
                    d = doc.to_dict(); d['id'] = doc.id; results.append(d)
            return results
        except Exception as e:
            logger.error(f"Failed to list benchmarks: {e}")
            return []

    async def get_benchmarks_by_file(self, project_ids: List[str], file_path: str) -> List[Dict[str, Any]]:
        if not self.is_enabled() or not project_ids:
            return []
        try:
            results: List[Dict[str, Any]] = []
            for i in range(0, len(project_ids), 10):
                batch = project_ids[i:i+10]
                q = self.db.collection(self.collections['benchmarks']).where(
                    filter=FieldFilter('project_id', 'in', batch)
                ).where(filter=FieldFilter('file_path', '==', file_path))
                for doc in q.stream():
                    d = doc.to_dict(); d['id'] = doc.id; results.append(d)
            return results
        except Exception as e:
            logger.error(f"Failed to list benchmarks by file: {e}")
            return []

    # ==================== TODO OPERATIONS ====================
    async def create_todo(self, data: Dict[str, Any]) -> Optional[str]:
        if not self.is_enabled():
            return None
        try:
            tid = data.get('id') or self.db.collection(self.collections['todos']).document().id
            self.db.collection(self.collections['todos']).document(tid).set({
                **data,
                'created_at': firestore.SERVER_TIMESTAMP,
                'updated_at': firestore.SERVER_TIMESTAMP
            })
            return tid
        except Exception as e:
            logger.error(f"Failed to create todo: {e}")
            return None

    async def get_todos_for_user(self, user_id: str, project_id: Optional[str] = None) -> List[Dict[str, Any]]:
        if not self.is_enabled():
            return []
        try:
            q = self.db.collection(self.collections['todos']).where(
                filter=FieldFilter('user_id', '==', user_id)
            )
            if project_id:
                q = q.where(filter=FieldFilter('project_id', '==', project_id))
            return [dict(doc.to_dict(), id=doc.id) for doc in q.stream()]
        except Exception as e:
            logger.error(f"Failed to get todos: {e}")
            return []

    async def update_todo(self, todo_id: str, updates: Dict[str, Any]) -> bool:
        if not self.is_enabled():
            return False
        try:
            updates['updated_at'] = firestore.SERVER_TIMESTAMP
            self.db.collection(self.collections['todos']).document(todo_id).update(updates)
            return True
        except Exception as e:
            logger.error(f"Failed to update todo {todo_id}: {e}")
            return False

    async def delete_todo(self, todo_id: str) -> bool:
        if not self.is_enabled():
            return False
        try:
            self.db.collection(self.collections['todos']).document(todo_id).delete()
            return True
        except Exception as e:
            logger.error(f"Failed to delete todo {todo_id}: {e}")
            return False

    # ==================== CHAT OPERATIONS ====================
    async def create_chat_message(self, data: Dict[str, Any]) -> Optional[str]:
        if not self.is_enabled():
            return None
        try:
            mid = data.get('id') or self.db.collection(self.collections['chat_messages']).document().id
            self.db.collection(self.collections['chat_messages']).document(mid).set({
                **data,
                'created_at': firestore.SERVER_TIMESTAMP
            })
            return mid
        except Exception as e:
            logger.error(f"Failed to create chat message: {e}")
            return None

    async def get_chat_history(self, user_id: str, project_id: Optional[str] = None, limit: int = 50) -> List[Dict[str, Any]]:
        if not self.is_enabled():
            return []
        try:
            q = self.db.collection(self.collections['chat_messages']).where(
                filter=FieldFilter('user_id', '==', user_id)
            )
            if project_id:
                q = q.where(filter=FieldFilter('project_id', '==', project_id))
            try:
                q = q.order_by('created_at', direction=firestore.Query.DESCENDING).limit(limit)
            except Exception:
                q = q.limit(limit)
            return [dict(doc.to_dict(), id=doc.id) for doc in q.stream()]
        except Exception as e:
            logger.error(f"Failed to get chat history: {e}")
            return []

    async def clear_chat_history(self, user_id: str, project_id: Optional[str] = None) -> int:
        if not self.is_enabled():
            return 0
        try:
            q = self.db.collection(self.collections['chat_messages']).where(
                filter=FieldFilter('user_id', '==', user_id)
            )
            if project_id:
                q = q.where(filter=FieldFilter('project_id', '==', project_id))
            count = 0
            for doc in q.stream():
                doc.reference.delete(); count += 1
            return count
        except Exception as e:
            logger.error(f"Failed to clear chat history: {e}")
            return 0

    # ==================== ADMIN/COUNTS ====================
    async def count_collection(self, name: str) -> int:
        if not self.is_enabled():
            return 0
        try:
            return sum(1 for _ in self.db.collection(self.collections[name]).stream())
        except Exception:
            return 0

    # ==================== API KEYS ====================
    async def create_api_key(self, data: Dict[str, Any]) -> Optional[str]:
        if not self.is_enabled():
            return None
        try:
            kid = data.get('id') or self.db.collection(self.collections['api_keys']).document().id
            self.db.collection(self.collections['api_keys']).document(kid).set({
                **data,
                'created_at': firestore.SERVER_TIMESTAMP,
                'is_active': data.get('is_active', True)
            })
            return kid
        except Exception as e:
            logger.error(f"Failed to create API key: {e}")
            return None

    async def get_api_keys(self, user_id: str) -> List[Dict[str, Any]]:
        if not self.is_enabled():
            return []
        try:
            q = self.db.collection(self.collections['api_keys']).where(
                filter=FieldFilter('user_id', '==', user_id)
            )
            return [dict(doc.to_dict(), id=doc.id) for doc in q.stream()]
        except Exception as e:
            logger.error(f"Failed to get API keys: {e}")
            return []

    async def update_api_key(self, key_id: str, updates: Dict[str, Any]) -> bool:
        if not self.is_enabled():
            return False
        try:
            self.db.collection(self.collections['api_keys']).document(key_id).update(updates)
            return True
        except Exception as e:
            logger.error(f"Failed to update API key: {e}")
            return False

    async def delete_api_key(self, key_id: str) -> bool:
        if not self.is_enabled():
            return False
        try:
            self.db.collection(self.collections['api_keys']).document(key_id).delete()
            return True
        except Exception as e:
            logger.error(f"Failed to delete API key: {e}")
            return False


# Singleton instance
_firestore_service_instance = None


def get_firestore_service() -> FirestoreService:
    """Get or create Firestore service singleton instance."""
    global _firestore_service_instance
    if _firestore_service_instance is None:
        _firestore_service_instance = FirestoreService()
    return _firestore_service_instance
