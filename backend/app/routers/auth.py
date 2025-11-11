"""
Authentication Router.

Handles user registration, login, logout, and profile management.
"""

from fastapi import APIRouter, Depends, HTTPException, Header, status
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
import os

from app.database.database import get_db
from app.services.auth_service import AuthService, get_current_user
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)


class UserContext(dict):
    """Dict wrapper that also supports attribute access."""

    def __getattr__(self, item):
        return self.get(item)


def _serialize_timestamp(value: Any) -> Optional[str]:
    """Convert Firestore timestamps/datetimes to ISO strings."""
    if isinstance(value, datetime):
        return value.isoformat()
    return str(value) if value is not None else None


# Request/Response Models
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


class UserProfileResponse(BaseModel):
    id: str
    username: str
    email: Optional[str]
    name: Optional[str]
    avatar_url: Optional[str]
    bio: Optional[str]
    theme: str
    created_at: str
    last_login: str


class UpdateProfileRequest(BaseModel):
    name: Optional[str] = None
    bio: Optional[str] = None


class ThemeToggleRequest(BaseModel):
    theme: str  # 'dark' or 'light'


class GitHubCallbackRequest(BaseModel):
    code: str


# Dependency to get current user
async def get_current_user_dep(
    authorization: Optional[str] = Header(None),
    db = Depends(get_db)
) -> UserContext:
    """Dependency to get current authenticated user."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid authorization header"
        )

    token = authorization.split("Bearer ")[1]
    # Firestore is the only database now. SQLAlchemy has been removed.
    # TODO: tighten typing to FirestoreService once pydantic models are adjusted
    user = await get_current_user(db, token)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )

    if not user.get("is_active", True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )

    return UserContext(user)



@router.get("/me", response_model=UserProfileResponse)
async def get_user_profile(
    current_user: Dict[str, Any] = Depends(get_current_user_dep)
):
    """Get current user profile."""
    return UserProfileResponse(
        id=current_user.get("id"),
        username=current_user.get("username"),
        email=current_user.get("email"),
        name=current_user.get("name"),
        avatar_url=current_user.get("avatar_url"),
        bio=current_user.get("bio"),
        theme=current_user.get("theme", "dark"),
        created_at=_serialize_timestamp(current_user.get("created_at")),
        last_login=_serialize_timestamp(current_user.get("last_login"))
    )


@router.put("/me", response_model=UserProfileResponse)
async def update_user_profile(
    request: UpdateProfileRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Update user profile."""
    try:
        # Firestore-backed profile update
        updates = {}
        if request.name is not None:
            updates["name"] = request.name
        if request.bio is not None:
            updates["bio"] = request.bio
        if updates:
            await db.update_user(current_user.get("id"), updates)
            current_user = await db.get_user(current_user.get("id")) or current_user

        logger.info(f"Updated profile for user: {current_user.get('username')}")

        return UserProfileResponse(
            id=current_user.get("id"),
            username=current_user.get("username"),
            email=current_user.get("email"),
            name=current_user.get("name"),
            avatar_url=current_user.get("avatar_url"),
            bio=current_user.get("bio"),
            theme=current_user.get("theme", "dark"),
            created_at=_serialize_timestamp(current_user.get("created_at")),
            last_login=_serialize_timestamp(current_user.get("last_login"))
        )

    except Exception as e:
        logger.error(f"Profile update error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update profile"
        )


@router.post("/theme", response_model=UserProfileResponse)
async def toggle_theme(
    request: ThemeToggleRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Toggle user theme preference."""
    try:
        if request.theme not in ['dark', 'light']:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Theme must be 'dark' or 'light'"
            )

        user = await AuthService.update_user_theme(db, current_user["id"], request.theme)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        return UserProfileResponse(
            id=user.get("id"),
            username=user.get("username"),
            email=user.get("email"),
            name=user.get("name"),
            avatar_url=user.get("avatar_url"),
            bio=user.get("bio"),
            theme=user.get("theme", "dark"),
            created_at=str(user.get("created_at")),
            last_login=str(user.get("last_login"))
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Theme toggle error: {e}", exc_info=True)
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update theme"
        )


@router.post("/logout")
async def logout_user(current_user: Dict[str, Any] = Depends(get_current_user_dep)):
    """
    Logout user.

    Note: With JWT tokens, logout is handled client-side by removing the token.
    This endpoint is mainly for logging purposes.
    """
    logger.info(f"User logged out: {current_user.get('username')}")

    return {"message": "Logged out successfully"}


@router.get("/github/login")
async def github_login():
    """
    Initiate GitHub OAuth flow.

    Redirects to GitHub's authorization page.
    """
    client_id = os.getenv("GITHUB_CLIENT_ID")
    redirect_uri = os.getenv("GITHUB_REDIRECT_URI", "http://localhost:3000/auth/callback")

    if not client_id:
        logger.error("GITHUB_CLIENT_ID not configured")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="GitHub OAuth not configured"
        )

    # GitHub OAuth authorization URL
    github_auth_url = (
        f"https://github.com/login/oauth/authorize"
        f"?client_id={client_id}"
        f"&redirect_uri={redirect_uri}"
        f"&scope=read:user user:email"
    )

    logger.info(f"Initiating GitHub OAuth flow, redirecting to: {github_auth_url}")
    return RedirectResponse(url=github_auth_url)


@router.post("/github/callback", response_model=TokenResponse)
async def github_callback(
    request: GitHubCallbackRequest,
    db = Depends(get_db)
):
    """
    Handle GitHub OAuth callback.

    Exchanges the authorization code for an access token,
    fetches user data from GitHub, and creates/updates the user in our database.
    """
    try:
        logger.info(f"GitHub callback received with code: {request.code[:10]}...")

        # Exchange code for GitHub access token
        github_token = await AuthService.exchange_github_code(request.code)
        logger.info("Successfully exchanged GitHub code for access token")

        # Get user data from GitHub
        github_user_data = await AuthService.get_github_user(github_token)
        logger.info(f"Retrieved GitHub user data for: {github_user_data.get('login')}")

        # Create or update user in our database
        user = await AuthService.create_or_update_github_user(db, github_user_data)
        logger.info(f"User created/updated in database: {user.get('username')}")

        # Create JWT token for our application
        access_token = AuthService.create_access_token(data={"sub": user["id"]})

        logger.info(f"GitHub OAuth successful for user: {user.get('username')}")

        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user=user
        )

    except HTTPException:
        raise
    except Exception as e:
        error_msg = str(e)
        logger.error(f"GitHub OAuth callback error: {error_msg}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_msg
        )
