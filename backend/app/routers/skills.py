"""
Skill Mapping Router.

Handles skill tracking, scoring, and AI-powered skill insights.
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

# Initialize Claude service
claude_service = ClaudeService()


# Request/Response Models
class SkillResponse(BaseModel):
    id: str
    name: str
    category: str
    proficiency_score: float
    usage_count: int
    improvement_rate: float
    last_used: Optional[str]


class SkillMapResponse(BaseModel):
    skills: List[SkillResponse]
    total_skills: int
    average_proficiency: float
    top_skills: List[Dict[str, Any]]
    areas_for_improvement: List[Dict[str, Any]]


class UpdateSkillRequest(BaseModel):
    proficiency_score: Optional[float] = None
    usage_count: Optional[int] = None


@router.get("/", response_model=SkillMapResponse)
async def get_skill_map(
    project_id: Optional[str] = None,
    current_user = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Get skill map for user's projects."""
    try:
        # TODO: Implement skills collection in Firestore and compute map
        # For now, return empty structure using Firestore as the single DB
        skills: List[Dict[str, Any]] = []

        if not skills:
            return SkillMapResponse(
                skills=[],
                total_skills=0,
                average_proficiency=0.0,
                top_skills=[],
                areas_for_improvement=[]
            )

        # Calculate statistics
        avg_proficiency = 0.0

        # Top 5 skills
        top_skills: List[Dict[str, Any]] = []

        # Areas for improvement (skills with score < 50)
        areas_for_improvement: List[Dict[str, Any]] = []

        return SkillMapResponse(
            skills=[],  # TODO: populate from Firestore 'skills' collection
            total_skills=0,
            average_proficiency=avg_proficiency,
            top_skills=top_skills,
            areas_for_improvement=areas_for_improvement
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting skill map: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get skill map"
        )


@router.put("/{skill_id}", response_model=SkillResponse)
async def update_skill_map(
    skill_id: str,
    request: UpdateSkillRequest,
    current_user = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Update skill scores."""
    try:
        # Get skill and verify ownership
        skill = db.query(Skill).join(Project).filter(
            Skill.id == skill_id,
            Project.owner_id == current_user.id
        ).first()

        if not skill:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Skill not found"
            )

        if request.proficiency_score is not None:
            old_score = skill.proficiency_score
            skill.proficiency_score = request.proficiency_score

            # Calculate improvement rate
            if old_score > 0:
                skill.improvement_rate = (
                    (skill.proficiency_score - old_score) / old_score * 100
                )

        if request.usage_count is not None:
            skill.usage_count = request.usage_count

        skill.last_used = datetime.utcnow()
        skill.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(skill)

        logger.info(f"Updated skill: {skill.name}")

        return SkillResponse(
            id=skill.id,
            name=skill.name,
            category=skill.category,
            proficiency_score=skill.proficiency_score,
            usage_count=skill.usage_count,
            improvement_rate=skill.improvement_rate,
            last_used=skill.last_used.isoformat() if skill.last_used else None
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating skill: {e}", exc_info=True)
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update skill"
        )


@router.post("/insights")
async def generate_skill_insights(
    project_id: str,
    current_user = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Generate AI insights about skill development using Claude."""
    try:
        # Verify project ownership
        project = db.query(Project).filter(
            Project.id == project_id,
            Project.owner_id == current_user.id
        ).first()

        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )

        # Get skills
        skills = db.query(Skill).filter(
            Skill.project_id == project_id
        ).order_by(Skill.proficiency_score.desc()).all()

        if not skills:
            return {
                "insight": "Start working on your project to build your skill profile!",
                "recommendations": []
            }

        # Prepare data for Claude
        top_skills = skills[:5]
        weak_skills = [s for s in skills if s.proficiency_score < 50]

        skills_summary = "\n".join([
            f"- {s.name} ({s.category}): {s.proficiency_score:.1f}/100, used {s.usage_count} times"
            for s in skills
        ])

        # Generate insight using Claude
        prompt = f"""
        Analyze this developer's skill profile and provide career development insights:

        Project: {project.name}
        Language: {project.language or 'Multiple'}
        Framework: {project.framework or 'Various'}

        Skills Profile:
        {skills_summary}

        Top Skills:
        {chr(10).join([f"- {s.name}: {s.proficiency_score:.1f}/100" for s in top_skills])}

        Areas for Improvement ({len(weak_skills)} skills below 50):
        {chr(10).join([f"- {s.name}: {s.proficiency_score:.1f}/100" for s in weak_skills[:5]])}

        Provide:
        1. Skill Assessment: Overall evaluation of current skills
        2. Strengths: What the developer excels at
        3. Growth Areas: Specific skills to improve
        4. Learning Path: Recommended next steps for skill development
        5. Career Advice: How these skills align with career goals
        """

        insight = await claude_service.generate_text(prompt, max_tokens=700)

        # Generate specific recommendations
        recommendations_prompt = f"""
        Based on this skill profile, suggest 5 specific, actionable learning resources or projects:

        Top Skills: {', '.join([s.name for s in top_skills])}
        Weak Skills: {', '.join([s.name for s in weak_skills[:5]])}
        Project Type: {project.language} {project.framework or ''}

        Format each recommendation as:
        - [Skill to improve]: [Specific resource or project idea]
        """

        recommendations_text = await claude_service.generate_text(
            recommendations_prompt,
            max_tokens=400
        )

        # Parse recommendations (simple split)
        recommendations = [
            line.strip() for line in recommendations_text.split('\n')
            if line.strip() and line.strip().startswith('-')
        ]

        return {
            "project_name": project.name,
            "insight": insight,
            "recommendations": recommendations,
            "stats": {
                "total_skills": len(skills),
                "average_proficiency": sum(s.proficiency_score for s in skills) / len(skills),
                "top_skill": top_skills[0].name if top_skills else None,
                "skills_to_improve": len(weak_skills)
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating skill insights: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate insights"
        )


@router.post("/calculate/{project_id}")
async def calculate_skill_scores(
    project_id: str,
    current_user = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """
    Automatically calculate skill scores based on project activity.
    Uses Claude to analyze code patterns and infer skill levels.
    """
    try:
        # Verify project ownership
        project = db.query(Project).filter(
            Project.id == project_id,
            Project.owner_id == current_user.id
        ).first()

        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )

        # Get project data
        benchmarks = db.query(Benchmark).filter(
            Benchmark.project_id == project_id
        ).all()

        # Use Claude to analyze and suggest skills
        prompt = f"""
        Based on this project data, identify and score the developer's skills:

        Project: {project.name}
        Language: {project.language or 'Unknown'}
        Framework: {project.framework or 'Unknown'}
        Total Refactorings: {project.total_refactorings}
        Files: {project.total_files}
        Lines of Code: {project.lines_of_code}
        Benchmarks: {len(benchmarks)}

        Identify relevant skills and provide scores (0-100) based on:
        - Code volume and complexity
        - Performance improvements
        - Technology stack

        Return a JSON-like format:
        Skill: Score (Reason)

        Example:
        Python: 85 (Extensive use, {project.total_refactorings} refactorings)
        FastAPI: 70 (Primary framework)
        Performance Optimization: 80 (Average {sum([b.performance_improvement or 0 for b in benchmarks])/len(benchmarks) if benchmarks else 0:.1f}% improvement)
        """

        analysis = await claude_service.generate_text(prompt, max_tokens=500)

        # Parse Claude's response and create/update skills
        # This is a simplified parser - you might want to make it more robust
        lines = analysis.split('\n')
        skills_created = []

        for line in lines:
            if ':' in line and '(' in line:
                try:
                    # Parse line like "Python: 85 (Reason)"
                    parts = line.split(':')
                    skill_name = parts[0].strip().strip('-').strip()
                    score_part = parts[1].split('(')[0].strip()
                    score = float(score_part)

                    # Determine category
                    category = 'language' if skill_name.lower() in ['python', 'javascript', 'java', 'go', 'rust'] else \
                               'framework' if skill_name.lower() in ['fastapi', 'react', 'django', 'express'] else \
                               'skill'

                    # Check if skill exists
                    existing_skill = db.query(Skill).filter(
                        Skill.project_id == project_id,
                        Skill.name == skill_name
                    ).first()

                    if existing_skill:
                        existing_skill.proficiency_score = score
                        existing_skill.usage_count += 1
                        existing_skill.updated_at = datetime.utcnow()
                        skills_created.append(skill_name)
                    else:
                        skill_id = f"skill_{secrets.token_urlsafe(16)}"
                        new_skill = Skill(
                            id=skill_id,
                            project_id=project_id,
                            name=skill_name,
                            category=category,
                            proficiency_score=score,
                            usage_count=1
                        )
                        db.add(new_skill)
                        skills_created.append(skill_name)

                except (ValueError, IndexError):
                    continue

        db.commit()

        logger.info(f"Calculated skills for project {project.name}: {skills_created}")

        return {
            "project_id": project_id,
            "skills_calculated": len(skills_created),
            "skills": skills_created,
            "analysis": analysis
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error calculating skill scores: {e}", exc_info=True)
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to calculate skill scores"
        )
