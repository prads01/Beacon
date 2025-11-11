"""
Project Management Router.

Handles project CRUD operations and project switching.
"""

import secrets
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

from app.database.database import get_db
from app.routers.auth import get_current_user_dep
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)


# Request/Response Models
class CreateProjectRequest(BaseModel):
    name: str
    description: Optional[str] = None
    repository_url: Optional[str] = None
    language: Optional[str] = None
    framework: Optional[str] = None


class UpdateProjectRequest(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    repository_url: Optional[str] = None
    language: Optional[str] = None
    framework: Optional[str] = None
    progress_percentage: Optional[float] = None


class ProjectResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    repository_url: Optional[str]
    language: Optional[str]
    framework: Optional[str]
    is_active: bool
    progress_percentage: float
    total_refactorings: int
    total_files: int
    lines_of_code: int
    created_at: str
    updated_at: str
    last_activity: str
    owner_id: str


@router.post("/", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    request: CreateProjectRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Create a new project."""
    try:
        project_id = f"proj_{secrets.token_urlsafe(16)}"

        project_data = {
            'id': project_id,
            'name': request.name,
            'description': request.description,
            'repository_url': request.repository_url,
            'language': request.language,
            'framework': request.framework,
            'owner_id': current_user['id'],
            'is_active': False,
            'progress_percentage': 0.0,
            'total_refactorings': 0,
            'total_files': 0,
            'lines_of_code': 0,
        }

        await db.create_project(project_data)
        project = await db.get_project(project_id)

        logger.info(f"Created project: {project.name} for user: {current_user.username}")

        return ProjectResponse(
            id=project['id'],
            name=project.get('name'),
            description=project.get('description'),
            repository_url=project.get('repository_url'),
            language=project.get('language'),
            framework=project.get('framework'),
            is_active=project.get('is_active', False),
            progress_percentage=project.get('progress_percentage', 0.0),
            total_refactorings=project.get('total_refactorings', 0),
            total_files=project.get('total_files', 0),
            lines_of_code=project.get('lines_of_code', 0),
            created_at=str(project.get('created_at')),
            updated_at=str(project.get('updated_at')),
            last_activity=str(project.get('last_activity')),
            owner_id=project.get('owner_id')
        )

    except Exception as e:
        logger.error(f"Error creating project: {e}", exc_info=True)
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create project"
        )


@router.get("/", response_model=List[ProjectResponse])
async def get_projects_by_user(
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Get all projects for the current user."""
    try:
        projects = await db.get_user_projects(current_user['id'])

        return [
            ProjectResponse(
                id=p['id'],
                name=p.get('name'),
                description=p.get('description'),
                repository_url=p.get('repository_url'),
                language=p.get('language'),
                framework=p.get('framework'),
                is_active=p.get('is_active', False),
                progress_percentage=p.get('progress_percentage', 0.0),
                total_refactorings=p.get('total_refactorings', 0),
                total_files=p.get('total_files', 0),
                lines_of_code=p.get('lines_of_code', 0),
                created_at=str(p.get('created_at')),
                updated_at=str(p.get('updated_at')),
                last_activity=str(p.get('last_activity')),
                owner_id=p.get('owner_id')
            )
            for p in projects
        ]

    except Exception as e:
        logger.error(f"Error fetching projects: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch projects"
        )


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Get a specific project."""
    project = await db.get_project(project_id)
    if not project or project.get('owner_id') != current_user['id']:
        project = None

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    return ProjectResponse(
        id=project['id'],
        name=project.get('name'),
        description=project.get('description'),
        repository_url=project.get('repository_url'),
        language=project.get('language'),
        framework=project.get('framework'),
        is_active=project.get('is_active', False),
        progress_percentage=project.get('progress_percentage', 0.0),
        total_refactorings=project.get('total_refactorings', 0),
        total_files=project.get('total_files', 0),
        lines_of_code=project.get('lines_of_code', 0),
        created_at=str(project.get('created_at')),
        updated_at=str(project.get('updated_at')),
        last_activity=str(project.get('last_activity')),
        owner_id=project.get('owner_id')
    )


@router.put("/{project_id}", response_model=ProjectResponse)
async def update_project_details(
    project_id: str,
    request: UpdateProjectRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Update project details."""
    try:
        project = await db.get_project(project_id)
        if not project or project.get('owner_id') != current_user['id']:
            project = None

        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )

        # Update fields
        if request.name is not None:
            project.name = request.name
        if request.description is not None:
            project.description = request.description
        if request.repository_url is not None:
            project.repository_url = request.repository_url
        if request.language is not None:
            project.language = request.language
        if request.framework is not None:
            project.framework = request.framework
        if request.progress_percentage is not None:
            project.progress_percentage = request.progress_percentage

        updates = {}
        if request.name is not None:
            updates['name'] = request.name
        if request.description is not None:
            updates['description'] = request.description
        if request.repository_url is not None:
            updates['repository_url'] = request.repository_url
        if request.language is not None:
            updates['language'] = request.language
        if request.framework is not None:
            updates['framework'] = request.framework
        if request.progress_percentage is not None:
            updates['progress_percentage'] = request.progress_percentage

        await db.update_project(project_id, updates)
        project = await db.get_project(project_id)

        logger.info(f"Updated project: {project.name}")

        return ProjectResponse(
            id=project['id'],
            name=project.get('name'),
            description=project.get('description'),
            repository_url=project.get('repository_url'),
            language=project.get('language'),
            framework=project.get('framework'),
            is_active=project.get('is_active', False),
            progress_percentage=project.get('progress_percentage', 0.0),
            total_refactorings=project.get('total_refactorings', 0),
            total_files=project.get('total_files', 0),
            lines_of_code=project.get('lines_of_code', 0),
            created_at=str(project.get('created_at')),
            updated_at=str(project.get('updated_at')),
            last_activity=str(project.get('last_activity')),
            owner_id=project.get('owner_id')
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating project: {e}", exc_info=True)
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update project"
        )


@router.post("/{project_id}/switch", response_model=ProjectResponse)
async def switch_project(
    project_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Switch to a project (set as active)."""
    try:
        ok = await db.set_active_project(current_user['id'], project_id)
        project = await db.get_project(project_id)

        if not ok or not project or project.get('owner_id') != current_user['id']:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )

        logger.info(f"Switched to project: {project.name}")

        return ProjectResponse(
            id=project['id'],
            name=project.get('name'),
            description=project.get('description'),
            repository_url=project.get('repository_url'),
            language=project.get('language'),
            framework=project.get('framework'),
            is_active=project.get('is_active', False),
            progress_percentage=project.get('progress_percentage', 0.0),
            total_refactorings=project.get('total_refactorings', 0),
            total_files=project.get('total_files', 0),
            lines_of_code=project.get('lines_of_code', 0),
            created_at=str(project.get('created_at')),
            updated_at=str(project.get('updated_at')),
            last_activity=str(project.get('last_activity')),
            owner_id=project.get('owner_id')
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error switching project: {e}", exc_info=True)
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to switch project"
        )


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    project_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Delete a project."""
    try:
        project = await db.get_project(project_id)
        if not project or project.get('owner_id') != current_user['id']:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        await db.delete_project(project_id)

        logger.info(f"Deleted project: {project.name}")

        return None

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting project: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete project"
        )
