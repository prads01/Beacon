"""
Architecture Visualization Router.

Handles project structure analysis and architecture graph generation using Claude AI.
"""

import secrets
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

from app.database.database import get_db
from app.services.firestore_service import FirestoreService
from app.routers.auth import get_current_user_dep
from app.services.claude_service import ClaudeService
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)

# Initialize Claude service
claude_service = ClaudeService()


# Request/Response Models
class AnalyzeProjectRequest(BaseModel):
    project_id: str
    code_samples: Optional[List[Dict[str, str]]] = None  # [{"path": "...", "code": "..."}]
    file_structure: Optional[Dict[str, Any]] = None


class NodeResponse(BaseModel):
    id: str
    name: str
    type: str
    path: str
    complexity: float
    lines_of_code: int
    dependencies_count: int
    dependencies: List[str]
    dependents: List[str]


class ArchitectureGraphResponse(BaseModel):
    nodes: List[NodeResponse]
    total_nodes: int
    max_complexity: float
    average_complexity: float
    suggested_refactorings: List[str]


@router.post("/analyze")
async def analyze_project_structure(
    request: AnalyzeProjectRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """
    Analyze project structure using Claude AI.
    Extracts architecture patterns, dependencies, and complexity.
    """
    try:
        # Verify project ownership
        # Firestore verification
        project = await db.get_project(request.project_id)

        if not project or project.get('owner_id') != current_user['id']:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )

        # Prepare data for Claude analysis
        code_samples_text = ""
        if request.code_samples:
            code_samples_text = "\n\n".join([
                f"File: {sample['path']}\n```\n{sample['code'][:500]}...\n```"
                for sample in request.code_samples[:10]
            ])

        file_structure_text = str(request.file_structure) if request.file_structure else "Not provided"

        # Generate architecture analysis using Claude
        prompt = f"""
        Analyze this project's architecture and structure:

        Project: {project.get('name')}
        Language: {project.get('language') or 'Unknown'}
        Framework: {project.get('framework') or 'Unknown'}

        File Structure:
        {file_structure_text}

        Code Samples:
        {code_samples_text}

        Provide a detailed analysis:
        1. Architecture Pattern: Identify the architectural pattern (MVC, Microservices, Layered, etc.)
        2. Key Components: List main modules/components and their purposes
        3. Dependencies: Identify major dependencies between components
        4. Complexity Hotspots: Files or modules with high complexity
        5. Recommendations: Suggestions for improving architecture
        6. Scalability: Assessment of current scalability
        7. Maintainability: Areas that might be hard to maintain

        Be specific and actionable.
        """

        analysis = await claude_service.generate_text(prompt, max_tokens=1000)

        # Generate node structure using Claude
        nodes_prompt = f"""
        Based on this project structure, create a dependency graph:

        {file_structure_text}

        For each major component/module, provide:
        - Name
        - Type (file/class/module)
        - Path
        - Estimated complexity (0-100)
        - Dependencies (what it imports/uses)

        Format as:
        Component: [name] | Type: [type] | Path: [path] | Complexity: [0-100] | Depends on: [list]
        """

        nodes_analysis = await claude_service.generate_text(nodes_prompt, max_tokens=600)

        # Parse and create architecture nodes
        # (Simplified parser - in production, you'd want more robust parsing)
        created_nodes = []
        for line in nodes_analysis.split('\n'):
            if 'Component:' in line:
                try:
                    parts = line.split('|')
                    name = parts[0].split(':')[1].strip()
                    node_type = parts[1].split(':')[1].strip() if len(parts) > 1 else 'module'
                    path = parts[2].split(':')[1].strip() if len(parts) > 2 else name
                    complexity = float(parts[3].split(':')[1].strip()) if len(parts) > 3 else 50.0

                    node_id = f"node_{secrets.token_urlsafe(16)}"
                    await db.create_architecture_node({
                        'id': node_id,
                        'project_id': request.project_id,
                        'name': name,
                        'type': node_type,
                        'path': path,
                        'complexity': complexity,
                        'lines_of_code': 0,
                        'dependencies_count': 0,
                        'dependencies': [],
                        'dependents': []
                    })
                    created_nodes.append(name)
                except (ValueError, IndexError) as e:
                    logger.warning(f"Failed to parse node: {line}, error: {e}")
                    continue


        return {
            "project_id": request.project_id,
            "analysis": analysis,
            "nodes_created": len(created_nodes),
            "nodes": created_nodes,
            "analyzed_at": datetime.utcnow().isoformat()
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing project structure: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to analyze project structure"
        )


@router.get("/graph/{project_id}", response_model=ArchitectureGraphResponse)
async def get_architecture_graph(
    project_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Get architecture graph for a project."""
    try:
        # Verify project ownership
        project = await db.get_project(project_id)

        if not project or project.get('owner_id') != current_user['id']:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )

        # Get nodes
        nodes = await db.get_architecture_nodes(project_id)

        if not nodes:
            return ArchitectureGraphResponse(
                nodes=[],
                total_nodes=0,
                max_complexity=0.0,
                average_complexity=0.0,
                suggested_refactorings=[]
            )

        # Calculate statistics
        complexities = [n.get('complexity', 0.0) for n in nodes]
        max_complexity = max(complexities)
        avg_complexity = sum(complexities) / len(complexities)

        # Find high-complexity nodes for refactoring suggestions
        high_complexity_nodes = [n for n in nodes if n.get('complexity', 0.0) > 70]

        suggested_refactorings = [
            f"Refactor {n.get('name')} - complexity: {n.get('complexity', 0.0):.1f}"
            for n in high_complexity_nodes[:5]
        ]

        return ArchitectureGraphResponse(
            nodes=[
                NodeResponse(
                    id=n.get('id'),
                    name=n.get('name'),
                    type=n.get('type'),
                    path=n.get('path'),
                    complexity=n.get('complexity', 0.0),
                    lines_of_code=n.get('lines_of_code', 0),
                    dependencies_count=n.get('dependencies_count', 0),
                    dependencies=n.get('dependencies') or [],
                    dependents=n.get('dependents') or []
                )
                for n in nodes
            ],
            total_nodes=len(nodes),
            max_complexity=max_complexity,
            average_complexity=avg_complexity,
            suggested_refactorings=suggested_refactorings
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting architecture graph: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get architecture graph"
        )


@router.get("/node/{node_id}", response_model=NodeResponse)
async def get_node_details(
    node_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Get details for a specific architecture node."""
    try:
        node = await db.get_architecture_node(node_id)
        if node:
            project = await db.get_project(node.get('project_id'))
            if not project or project.get('owner_id') != current_user['id']:
                node = None

        if not node:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Node not found"
            )

        return NodeResponse(
            id=node.get('id'),
            name=node.get('name'),
            type=node.get('type'),
            path=node.get('path'),
            complexity=node.get('complexity', 0.0),
            lines_of_code=node.get('lines_of_code', 0),
            dependencies_count=node.get('dependencies_count', 0),
            dependencies=node.get('dependencies') or [],
            dependents=node.get('dependents') or []
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting node details: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get node details"
        )


@router.post("/summary")
async def generate_architecture_summary(
    project_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Generate AI-powered architecture summary using Claude."""
    try:
        # Verify project ownership
        project = await db.get_project(project_id)

        if not project or project.get('owner_id') != current_user['id']:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )

        # Get nodes
        nodes = await db.get_architecture_nodes(project_id)

        if not nodes:
            return {
                "summary": "No architecture data available. Analyze your project structure first!",
                "recommendations": []
            }

        # Prepare data for Claude
        nodes_summary = "\n".join([
            f"- {n.get('name')} ({n.get('type')}): complexity {n.get('complexity', 0.0):.1f}, {n.get('dependencies_count', 0)} dependencies"
            for n in nodes
        ])

        high_complexity = [n for n in nodes if n.get('complexity', 0.0) > 70]
        highly_connected = [n for n in nodes if n.get('dependencies_count', 0) > 5]

        # Generate summary using Claude
        prompt = f"""
        Provide an executive summary of this project's architecture:

        Project: {project.get('name')}
        Language: {project.get('language') or 'Unknown'}
        Framework: {project.get('framework') or 'Unknown'}
        Components: {len(nodes)}
        Average Complexity: {sum(n.get('complexity', 0.0) for n in nodes) / len(nodes):.1f}

        Architecture Components:
        {nodes_summary}

        High Complexity Components ({len(high_complexity)}):
        {chr(10).join([f"- {n.get('name')}: {n.get('complexity', 0.0):.1f}" for n in high_complexity[:5]])}

        Highly Connected Components ({len(highly_connected)}):
        {chr(10).join([f"- {n.get('name')}: {n.get('dependencies_count', 0)} dependencies" for n in highly_connected[:5]])}

        Provide:
        1. Architecture Overview: High-level description of the structure
        2. Design Patterns: Identified architectural patterns
        3. Strengths: What's well-designed
        4. Weaknesses: Areas of concern
        5. Refactoring Priorities: Top 3-5 components to refactor
        6. Scalability Assessment: How well it will scale
        """

        summary = await claude_service.generate_text(prompt, max_tokens=800)

        return {
            "project_name": project.get('name'),
            "summary": summary,
            "stats": {
                "total_components": len(nodes),
                "average_complexity": (sum(n.get('complexity', 0.0) for n in nodes) / len(nodes)) if nodes else 0.0,
                "high_complexity_count": len(high_complexity),
                "highly_connected_count": len(highly_connected)
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating architecture summary: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate architecture summary"
        )
