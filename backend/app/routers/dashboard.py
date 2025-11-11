"""
Dashboard and Progress Tracking Router.

Handles dashboard data, todos, progress updates, and AI insights.
"""

import secrets
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

from app.database.database import get_db
from app.routers.auth import get_current_user_dep
from app.services.claude_service import ClaudeService
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)


# Request/Response Models
class DashboardDataResponse(BaseModel):
    total_projects: int
    active_project: Optional[dict]
    total_refactorings: int
    total_todos: int
    completed_todos: int
    pending_todos: int
    average_improvement: float
    recent_activity: List[dict]
    skill_summary: List[dict]


class UpdateProgressRequest(BaseModel):
    project_id: str
    progress_percentage: float


class CreateTodoRequest(BaseModel):
    title: str
    description: Optional[str] = None
    priority: str = "medium"  # low, medium, high
    project_id: str


class UpdateTodoRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None  # pending, in_progress, completed
    priority: Optional[str] = None


class TodoResponse(BaseModel):
    id: str
    title: str
    description: Optional[str]
    status: str
    priority: str
    project_id: str
    created_at: str
    updated_at: str
    completed_at: Optional[str]


class AIInsightRequest(BaseModel):
    project_id: str
    context: Optional[str] = None


@router.get("/", response_model=DashboardDataResponse)
async def get_dashboard_data(
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Get dashboard data for the current user."""
    try:
        # Firestore-backed aggregation (approximate)
        projects = await db.get_user_projects(current_user['id'])
        total_projects = len(projects)
        active = next((p for p in projects if p.get('is_active')), None)
        active_project_data = None
        if active:
            active_project_data = {
                'id': active.get('id'),
                'name': active.get('name'),
                'progress': active.get('progress_percentage', 0.0),
                'total_refactorings': active.get('total_refactorings', 0)
            }

        total_refactorings = sum(p.get('total_refactorings', 0) for p in projects)

        todos = await db.get_todos_for_user(current_user['id'])
        total_todos = len(todos)
        completed_todos = sum(1 for t in todos if t.get('status') == 'completed')
        pending_todos = total_todos - completed_todos

        # Average improvement
        benchmarks = await db.get_benchmarks_for_projects([p['id'] for p in projects])
        improvements = [b.get('performance_improvement') for b in benchmarks if b.get('performance_improvement') is not None]
        avg_improvement = sum(improvements) / len(improvements) if improvements else 0.0

        # Get recent activity (last 10 todos)
        recent_todos = db.query(TodoItem).filter(
            TodoItem.project_id.in_(project_ids)
        ).order_by(TodoItem.updated_at.desc()).limit(10).all()

        recent_activity = [
            {
                "type": "todo",
                "title": todo.title,
                "status": todo.status,
                "updated_at": todo.updated_at.isoformat()
            }
            for todo in recent_todos
        ]

        # Get skill summary
        if active_project:
            skills = db.query(Skill).filter(
                Skill.project_id == active_project.id
            ).order_by(Skill.proficiency_score.desc()).limit(5).all()

            skill_summary = [
                {
                    "name": skill.name,
                    "score": skill.proficiency_score,
                    "category": skill.category
                }
                for skill in skills
            ]
        else:
            skill_summary = []

        return DashboardDataResponse(
            total_projects=total_projects,
            active_project=active_project_data,
            total_refactorings=int(total_refactorings),
            total_todos=total_todos,
            completed_todos=completed_todos,
            pending_todos=pending_todos,
            average_improvement=avg_improvement,
            recent_activity=recent_activity,
            skill_summary=skill_summary
        )

    except Exception as e:
        logger.error(f"Error fetching dashboard data: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch dashboard data"
        )


@router.put("/progress")
async def update_progress(
    request: UpdateProgressRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Update project progress."""
    try:
        project = await db.get_project(request.project_id)

        if not project or project.get('owner_id') != current_user['id']:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        await db.update_project(request.project_id, {'progress_percentage': request.progress_percentage})

        logger.info(f"Updated progress for project {project.name} to {request.progress_percentage}%")

        return {"message": "Progress updated", "progress": request.progress_percentage}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating progress: {e}", exc_info=True)
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update progress"
        )


@router.get("/todos", response_model=List[TodoResponse])
async def get_todo_list(
    project_id: Optional[str] = None,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Get todo list."""
    try:
        todos = await db.get_todos_for_user(current_user['id'], project_id)

        return [
            TodoResponse(
                id=todo.id,
                title=todo.title,
                description=todo.description,
                status=todo.status,
                priority=todo.priority,
                project_id=todo.project_id,
                created_at=todo.created_at.isoformat(),
                updated_at=todo.updated_at.isoformat(),
                completed_at=todo.completed_at.isoformat() if todo.completed_at else None
            )
            for todo in todos
        ]

    except Exception as e:
        logger.error(f"Error fetching todos: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch todos"
        )


@router.post("/todos", response_model=TodoResponse, status_code=status.HTTP_201_CREATED)
async def add_todo_item(
    request: CreateTodoRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Add a new todo item."""
    try:
        # Verify project ownership
        project = await db.get_project(request.project_id)

        if not project or project.get('owner_id') != current_user['id']:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )

        todo_id = f"todo_{secrets.token_urlsafe(16)}"

        await db.create_todo({
            'id': todo_id,
            'title': request.title,
            'description': request.description,
            'priority': request.priority,
            'project_id': request.project_id,
            'user_id': current_user['id'],
            'status': 'pending'
        })
        todo = {'id': todo_id, 'title': request.title, 'description': request.description, 'status': 'pending', 'priority': request.priority, 'project_id': request.project_id, 'created_at': None, 'updated_at': None}

        logger.info(f"Created todo: {todo.title}")

        return TodoResponse(
            id=todo.id,
            title=todo.title,
            description=todo.description,
            status=todo.status,
            priority=todo.priority,
            project_id=todo.project_id,
            created_at=todo.created_at.isoformat(),
            updated_at=todo.updated_at.isoformat(),
            completed_at=None
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating todo: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create todo"
        )


@router.put("/todos/{todo_id}", response_model=TodoResponse)
async def update_todo_status(
    todo_id: str,
    request: UpdateTodoRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Update todo status."""
    try:
        updates: Dict[str, Any] = {}
        if request.title is not None:
            updates['title'] = request.title
        if request.description is not None:
            updates['description'] = request.description
        if request.status is not None:
            updates['status'] = request.status
            if request.status == 'completed':
                updates['completed_at'] = datetime.utcnow().isoformat()
        if request.priority is not None:
            updates['priority'] = request.priority

        ok = await db.update_todo(todo_id, updates)
        if not ok:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
        todo = {'id': todo_id, **updates}

        logger.info(f"Updated todo: {todo.title}")

        return TodoResponse(
            id=todo.id,
            title=todo.title,
            description=todo.description,
            status=todo.status,
            priority=todo.priority,
            project_id=todo.project_id,
            created_at=todo.created_at.isoformat(),
            updated_at=todo.updated_at.isoformat(),
            completed_at=todo.completed_at.isoformat() if todo.completed_at else None
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating todo: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update todo"
        )


@router.delete("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo_item(
    todo_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Delete a todo item."""
    try:
        ok = await db.delete_todo(todo_id)
        if not ok:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")

        logger.info(f"Deleted todo: {todo.title}")

        return None

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting todo: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete todo"
        )


@router.post("/insights")
async def generate_ai_insight(
    request: AIInsightRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Generate AI insights for a project."""
    try:
        project = await db.get_project(request.project_id)

        if not project or project.get('owner_id') != current_user['id']:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )

        # Get project stats
        todos = await db.get_todos_for_user(current_user['id'], project.get('id'))
        completed = len([t for t in todos if t.get('status') == 'completed'])
        pending = len(todos) - completed
        benchmarks = await db.get_benchmarks_for_projects([project.get('id')])
        improvements = [b.get('performance_improvement') for b in benchmarks if b.get('performance_improvement')]
        avg_improvement = sum(improvements) / len(improvements) if improvements else 0.0

        # Generate insight using Claude
        claude = ClaudeService()
        prompt = f"""
        Analyze this project and provide insights:

        Project: {project.get('name')}
        Language: {project.get('language') or 'Unknown'}
        Framework: {project.get('framework') or 'Unknown'}
        Progress: {project.get('progress_percentage', 0)}%
        Total Refactorings: {project.get('total_refactorings', 0)}
        Todos: {len(todos)} total ({completed} completed, {pending} pending)
        Average Performance Improvement: {avg_improvement:.1f}%

        {request.context or ''}

        Provide 3-5 actionable insights about the project's health and next steps.
        """

        insight = await claude.generate_text(prompt, max_tokens=500)

        return {
            "project_name": project.get('name'),
            "insight": insight,
            "stats": {
                "progress": project.get('progress_percentage', 0),
                "todos_completed": completed,
                "todos_pending": pending,
                "avg_improvement": avg_improvement
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating AI insight: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate AI insight"
        )
