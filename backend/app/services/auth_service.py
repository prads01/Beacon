"""
Authentication Service with GitHub OAuth.

Handles user registration, login, JWT tokens, and password hashing.
Now uses Firebase Firestore for user storage.
"""

import os
import secrets
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import httpx
from jose import JWTError, jwt
from passlib.context import CryptContext

from app.services.firestore_service import FirestoreService
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT settings
SECRET_KEY = os.getenv("JWT_SECRET_KEY", secrets.token_urlsafe(32))
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days

# GitHub OAuth
GITHUB_CLIENT_ID = os.getenv("GITHUB_CLIENT_ID")
GITHUB_CLIENT_SECRET = os.getenv("GITHUB_CLIENT_SECRET")
GITHUB_REDIRECT_URI = os.getenv("GITHUB_REDIRECT_URI", "http://localhost:3000/auth/callback")


class AuthService:
    """Authentication service."""

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password."""
        return pwd_context.hash(password)

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a password against a hash."""
        return pwd_context.verify(plain_password, hashed_password)

    @staticmethod
    def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
        """Create JWT access token."""
        to_encode = data.copy()

        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

        return encoded_jwt

    @staticmethod
    def verify_token(token: str) -> Optional[Dict[str, Any]]:
        """Verify and decode JWT token."""
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            return payload
        except JWTError as e:
            logger.error(f"JWT verification failed: {e}")
            return None

    @staticmethod
    async def exchange_github_code(code: str) -> str:
        """
        Exchange GitHub authorization code for access token.

        Args:
            code: The authorization code from GitHub

        Returns:
            GitHub access token

        Raises:
            Exception: If the code exchange fails
        """
        if not GITHUB_CLIENT_ID or not GITHUB_CLIENT_SECRET:
            raise Exception("GitHub OAuth credentials not configured")

        token_url = "https://github.com/login/oauth/access_token"

        data = {
            "client_id": GITHUB_CLIENT_ID,
            "client_secret": GITHUB_CLIENT_SECRET,
            "code": code,
            "redirect_uri": GITHUB_REDIRECT_URI,
        }

        headers = {
            "Accept": "application/json",
        }

        try:
            async with httpx.AsyncClient() as client:
                logger.info(f"Exchanging GitHub code for token at: {token_url}")
                response = await client.post(token_url, data=data, headers=headers, timeout=10.0)

                logger.info(f"GitHub token exchange status: {response.status_code}")
                logger.info(f"GitHub token exchange response: {response.text[:500]}")

                if response.status_code != 200:
                    logger.error(f"GitHub token exchange failed: {response.text}")
                    raise Exception(f"Failed to exchange code: HTTP {response.status_code}")

                result = response.json()
                logger.info(f"GitHub token exchange response keys: {list(result.keys())}")

                if "error" in result:
                    error_msg = result.get("error_description", result.get("error"))
                    error_type = result.get("error", "unknown")
                    logger.error(f"GitHub OAuth error ({error_type}): {error_msg}")
                    logger.error(f"Full GitHub error response: {result}")
                    raise Exception(f"{error_msg}")

                access_token = result.get("access_token")
                if not access_token:
                    logger.error(f"No access token in response: {result}")
                    raise Exception("No access token received from GitHub")

                logger.info("Successfully received GitHub access token")
                return access_token

        except httpx.TimeoutException:
            logger.error("GitHub token exchange timed out")
            raise Exception("GitHub authentication timed out")
        except httpx.RequestError as e:
            logger.error(f"GitHub token exchange request error: {e}")
            raise Exception(f"Failed to connect to GitHub: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error during token exchange: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_github_user(access_token: str) -> Dict[str, Any]:
        """
        Fetch user data from GitHub API.

        Args:
            access_token: GitHub access token

        Returns:
            Dictionary containing GitHub user data

        Raises:
            Exception: If fetching user data fails
        """
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Accept": "application/vnd.github.v3+json",
        }

        try:
            async with httpx.AsyncClient() as client:
                # Get user profile
                logger.info("Fetching GitHub user profile")
                user_response = await client.get(
                    "https://api.github.com/user",
                    headers=headers,
                    timeout=10.0
                )

                if user_response.status_code != 200:
                    logger.error(f"Failed to fetch GitHub user: {user_response.status_code} - {user_response.text}")
                    raise Exception(f"Failed to fetch GitHub user data: HTTP {user_response.status_code}")

                user_data = user_response.json()
                logger.info(f"Retrieved GitHub user: {user_data.get('login')}")

                # Get user emails (primary email might be private)
                logger.info("Fetching GitHub user emails")
                emails_response = await client.get(
                    "https://api.github.com/user/emails",
                    headers=headers,
                    timeout=10.0
                )

                primary_email = user_data.get("email")

                if emails_response.status_code == 200:
                    emails = emails_response.json()
                    # Find primary verified email
                    for email_obj in emails:
                        if email_obj.get("primary") and email_obj.get("verified"):
                            primary_email = email_obj.get("email")
                            break
                    logger.info(f"Found primary email: {primary_email}")

                user_data["email"] = primary_email
                return user_data

        except httpx.TimeoutException:
            logger.error("GitHub user fetch timed out")
            raise Exception("GitHub user data fetch timed out")
        except httpx.RequestError as e:
            logger.error(f"GitHub user fetch request error: {e}")
            raise Exception(f"Failed to connect to GitHub API: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error fetching GitHub user: {e}", exc_info=True)
            raise

    @staticmethod
    async def create_or_update_github_user(db: FirestoreService, github_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create or update a user from GitHub OAuth data.

        Args:
            db: Database service
            github_data: User data from GitHub API

        Returns:
            User dictionary

        Raises:
            Exception: If user creation/update fails
        """
        try:
            github_id = str(github_data.get("id"))
            username = github_data.get("login")
            email = github_data.get("email")
            name = github_data.get("name") or username
            avatar_url = github_data.get("avatar_url")
            bio = github_data.get("bio")

            if not github_id or not username:
                logger.error(f"Invalid GitHub data: missing id or login - {github_data}")
                raise Exception("Invalid GitHub user data: missing required fields")

            logger.info(f"Creating/updating user for GitHub ID: {github_id}, username: {username}")

            # Check if user already exists by GitHub ID
            existing_user = await db.get_user_by_github_id(github_id)

            if existing_user:
                # Update existing user
                logger.info(f"Updating existing user: {existing_user.get('id')}")
                updates = {
                    "username": username,
                    "email": email,
                    "name": name,
                    "avatar_url": avatar_url,
                    "bio": bio,
                    "last_login": datetime.utcnow(),
                }
                await db.update_user(existing_user["id"], updates)
                user = await db.get_user(existing_user["id"])
                logger.info(f"User updated successfully: {user.get('username')}")
                return user
            else:
                # Create new user
                logger.info(f"Creating new user for GitHub username: {username}")
                user_data = {
                    "github_id": github_id,
                    "username": username,
                    "email": email,
                    "name": name,
                    "avatar_url": avatar_url,
                    "bio": bio,
                    "theme": "dark",
                    "is_active": True,
                    "created_at": datetime.utcnow(),
                    "last_login": datetime.utcnow(),
                }
                user_id = await db.create_user(user_data)
                user = await db.get_user(user_id)
                logger.info(f"User created successfully: {user.get('username')}")
                return user

        except Exception as e:
            logger.error(f"Error creating/updating GitHub user: {e}", exc_info=True)
            raise Exception(f"Failed to create/update user: {str(e)}")


    @staticmethod
    async def get_user_by_id(db: FirestoreService, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user by ID."""
        return await db.get_user(user_id)

    @staticmethod
    async def update_user_theme(db: FirestoreService, user_id: str, theme: str) -> Optional[Dict[str, Any]]:
        """Update user theme preference."""
        user = await db.get_user(user_id)

        if user:
            await db.update_user(user_id, {'theme': theme})
            user = await db.get_user(user_id)
            logger.info(f"Updated theme for user {user.get('username')} to {theme}")

        return user


# Helper function to get current user from token
async def get_current_user(db: FirestoreService, token: str) -> Optional[Dict[str, Any]]:
    """Get current user from JWT token."""
    payload = AuthService.verify_token(token)

    if not payload:
        return None

    user_id = payload.get("sub")
    if not user_id:
        return None

    return await AuthService.get_user_by_id(db, user_id)
