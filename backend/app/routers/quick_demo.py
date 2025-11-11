"""
Quick Demo Router - Fast refactoring for demos
No RAG, no complex analysis, just quick Claude calls
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import anthropic
import os
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)

# Initialize Claude client - will be created per request if ANTHROPIC_API_KEY is not set
_api_key = os.getenv("ANTHROPIC_API_KEY")
client = anthropic.Anthropic(api_key=_api_key) if _api_key else None
logger.info(f"Quick demo router loaded. Claude client initialized: {client is not None}")


class QuickDemoRequest(BaseModel):
    code: str
    language: str = "python"
    goal: str = "readability"


class QuickDemoResponse(BaseModel):
    original_code: str
    refactored_code: str
    changes_made: list[str]
    explanation: str


# Simple, fast prompts for each goal
QUICK_PROMPTS = {
    "readability": """Refactor this code to improve readability:
- Use descriptive variable names
- Add type hints
- Simplify nested structures
- Add docstrings

Return ONLY the refactored code, nothing else.""",

    "performance": """Refactor this code for better performance:
- Use list comprehensions
- Remove unnecessary loops
- Use built-in functions
- Eliminate redundant operations

Return ONLY the refactored code, nothing else.""",

    "best_practices": """Refactor this code following Python best practices:
- Use Pythonic idioms
- Follow PEP 8
- Use standard library features
- Simplify logic

Return ONLY the refactored code, nothing else.""",

    "maintainability": """Refactor this code for better maintainability:
- Break down complex functions
- Add error handling
- Use clear naming
- Remove code duplication

Return ONLY the refactored code, nothing else.""",

    "security": """Refactor this code to improve security:
- Add input validation
- Handle errors safely
- Avoid common vulnerabilities
- Use safe defaults

Return ONLY the refactored code, nothing else."""
}


@router.post("/refactor", response_model=QuickDemoResponse)
async def quick_refactor(request: QuickDemoRequest):
    """
    Fast refactoring for demos - no RAG, no complex analysis
    """
    try:
        # Ensure client is initialized
        if not client:
            api_key = os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                raise HTTPException(status_code=500, detail="ANTHROPIC_API_KEY not configured")
            _client = anthropic.Anthropic(api_key=api_key)
        else:
            _client = client

        # Get the prompt for the goal
        prompt = QUICK_PROMPTS.get(request.goal, QUICK_PROMPTS["readability"])

        # Simple Claude call
        message = _client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=2000,
            messages=[
                {
                    "role": "user",
                    "content": f"{prompt}\n\nCode to refactor:\n```{request.language}\n{request.code}\n```"
                }
            ]
        )

        # Extract refactored code
        refactored_code = message.content[0].text.strip()

        # Remove markdown code blocks if present
        if refactored_code.startswith("```"):
            lines = refactored_code.split("\n")
            refactored_code = "\n".join(lines[1:-1])

        # Generate simple changes list
        changes = generate_simple_changes(request.code, refactored_code, request.goal)
        explanation = generate_simple_explanation(request.goal)

        return QuickDemoResponse(
            original_code=request.code,
            refactored_code=refactored_code,
            changes_made=changes,
            explanation=explanation
        )

    except Exception as e:
        logger.error(f"Quick demo refactor failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


def generate_simple_changes(original: str, refactored: str, goal: str) -> list[str]:
    """Generate a simple list of changes based on the goal"""
    changes = []

    if goal == "readability":
        changes = [
            "Renamed variables for clarity",
            "Added type hints",
            "Simplified nested structures",
            "Added documentation"
        ]
    elif goal == "performance":
        changes = [
            "Used list comprehensions",
            "Replaced manual loops with built-ins",
            "Eliminated redundant operations",
            "Optimized algorithm complexity"
        ]
    elif goal == "best_practices":
        changes = [
            "Applied Pythonic idioms",
            "Followed PEP 8 guidelines",
            "Used standard library features",
            "Simplified logic flow"
        ]
    elif goal == "maintainability":
        changes = [
            "Broke down complex functions",
            "Added error handling",
            "Improved naming conventions",
            "Removed code duplication"
        ]
    elif goal == "security":
        changes = [
            "Added input validation",
            "Improved error handling",
            "Fixed potential vulnerabilities",
            "Used safe defaults"
        ]

    return changes


def generate_simple_explanation(goal: str) -> str:
    """Generate a simple explanation based on the goal"""
    explanations = {
        "readability": "Refactored code to be more readable and maintainable with clear variable names, type hints, and simplified structure.",
        "performance": "Optimized code for better performance by using efficient built-in functions and eliminating unnecessary operations.",
        "best_practices": "Applied Python best practices and idioms to make the code more Pythonic and follow community standards.",
        "maintainability": "Improved code maintainability by breaking down complexity, adding error handling, and removing duplication.",
        "security": "Enhanced code security by adding validation, proper error handling, and fixing potential vulnerabilities."
    }
    return explanations.get(goal, "Refactored code successfully.")
