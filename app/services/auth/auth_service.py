# auth_service.py - Authentication Service Layer
from typing import Optional, Dict, Any, Tuple
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status
import uuid
import logging
from dataclasses import dataclass

# Import our models and utilities
from app.models.postgresql_models import User, UserRole
from app.models.auth_models import (
    UserRegistrationRequest, UserLoginRequest, PasswordChangeRequest, 
    UserProfileUpdateRequest
)
from .security import PasswordManager, JWTManager, RateLimiter

logger = logging.getLogger(__name__)

@dataclass
class AuthResult:
    """Authentication result data structure"""
    success: bool
    user: Optional[User] = None
    tokens: Optional[Dict[str, str]] = None
    message: Optional[str] = None
    error_code: Optional[str] = None

class AuthenticationService:
    """Core authentication service"""
    
    def __init__(
        self,
        jwt_manager: JWTManager,
        rate_limiter: Optional[RateLimiter] = None
    ):
        self.jwt_manager = jwt_manager
        self.rate_limiter = rate_limiter
        self.password_manager = PasswordManager()
    
    async def register_user(
        self,
        registration_data: UserRegistrationRequest,
        db: Session,
        ip_address: str,
        user_agent: str
    ) -> AuthResult:
        """Register a new user"""
        try:
            # Check rate limiting
            if self.rate_limiter:
                rate_limit_result = self.rate_limiter.is_rate_limited(
                    f"register:{ip_address}", 
                    limit=5, 
                    window_seconds=3600
                )
                if not rate_limit_result["allowed"]:
                    return AuthResult(
                        success=False,
                        message="Too many registration attempts. Please try again later.",
                        error_code="RATE_LIMIT_EXCEEDED"
                    )
            
            # Check if email already exists
            existing_user = db.query(User).filter(User.email == registration_data.email).first()
            if existing_user:
                return AuthResult(
                    success=False,
                    message="Email address is already registered",
                    error_code="EMAIL_EXISTS"
                )
            
            # Check if username already exists
            existing_username = db.query(User).filter(User.username == registration_data.username).first()
            if existing_username:
                return AuthResult(
                    success=False,
                    message="Username is already taken",
                    error_code="USERNAME_EXISTS"
                )
            
            # Hash password
            hashed_password = self.password_manager.hash_password(registration_data.password)
            
            # Create user
            new_user = User(
                id=uuid.uuid4(),
                email=registration_data.email,
                username=registration_data.username,
                password_hash=hashed_password,
                first_name=registration_data.first_name,
                last_name=registration_data.last_name,
                role=registration_data.role,
                bio=registration_data.bio,
                timezone=registration_data.timezone,
                language_preference=registration_data.language_preference,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
                is_active=True,
                email_verified=True  # For now, skip email verification
            )
            
            db.add(new_user)
            db.commit()
            db.refresh(new_user)
            
            # Generate tokens
            user_data = {
                "id": str(new_user.id),
                "email": new_user.email,
                "username": new_user.username,
                "role": new_user.role.value
            }
            
            access_token = self.jwt_manager.create_access_token(user_data)
            refresh_token = self.jwt_manager.create_refresh_token(user_data)
            
            tokens = {
                "access_token": access_token,
                "refresh_token": refresh_token
            }
            
            return AuthResult(
                success=True,
                user=new_user,
                tokens=tokens,
                message="Registration successful"
            )
            
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Database integrity error during registration: {e}")
            return AuthResult(
                success=False,
                message="Registration failed due to data conflict",
                error_code="INTEGRITY_ERROR"
            )
        except Exception as e:
            db.rollback()
            logger.error(f"Unexpected error during registration: {e}")
            return AuthResult(
                success=False,
                message="Registration failed due to server error",
                error_code="INTERNAL_ERROR"
            )
    
    async def authenticate_user(
        self,
        login_data: UserLoginRequest,
        db: Session,
        ip_address: str,
        user_agent: str
    ) -> AuthResult:
        """Authenticate user login"""
        try:
            # Check rate limiting
            if self.rate_limiter:
                rate_limit_result = self.rate_limiter.is_rate_limited(
                    f"login:{login_data.email_or_username}",
                    limit=5,
                    window_seconds=900  # 15 minutes
                )
                if not rate_limit_result["allowed"]:
                    return AuthResult(
                        success=False,
                        message="Too many login attempts. Please try again later.",
                        error_code="RATE_LIMIT_EXCEEDED"
                    )
            
            # Find user by email or username
            user = db.query(User).filter(
                (User.email == login_data.email_or_username) |
                (User.username == login_data.email_or_username)
            ).first()
            
            if not user:
                return AuthResult(
                    success=False,
                    message="Invalid credentials",
                    error_code="INVALID_CREDENTIALS"
                )
            
            # Check if user is active
            if not user.is_active:
                return AuthResult(
                    success=False,
                    message="Account is deactivated",
                    error_code="ACCOUNT_INACTIVE"
                )
            
            # Verify password
            if not self.password_manager.verify_password(login_data.password, user.password_hash):
                return AuthResult(
                    success=False,
                    message="Invalid credentials",
                    error_code="INVALID_CREDENTIALS"
                )
            
            # Generate tokens
            user_data = {
                "id": str(user.id),
                "email": user.email,
                "username": user.username,
                "role": user.role.value
            }
            
            access_token = self.jwt_manager.create_access_token(user_data)
            refresh_token = self.jwt_manager.create_refresh_token(user_data)
            
            tokens = {
                "access_token": access_token,
                "refresh_token": refresh_token
            }
            
            # Update last login
            user.last_login = datetime.utcnow()
            db.commit()
            
            return AuthResult(
                success=True,
                user=user,
                tokens=tokens,
                message="Login successful"
            )
            
        except Exception as e:
            logger.error(f"Unexpected error during authentication: {e}")
            return AuthResult(
                success=False,
                message="Authentication failed due to server error",
                error_code="INTERNAL_ERROR"
            )
    
    async def refresh_token(
        self,
        refresh_token: str,
        db: Session,
        ip_address: str,
        user_agent: str
    ) -> AuthResult:
        """Refresh access token using refresh token"""
        try:
            # Verify refresh token
            payload = self.jwt_manager.verify_token(refresh_token, "refresh")
            if not payload:
                return AuthResult(
                    success=False,
                    message="Invalid or expired refresh token",
                    error_code="INVALID_REFRESH_TOKEN"
                )
            
            user_id = payload.get("sub")
            user = db.query(User).filter(User.id == user_id).first()
            
            if not user or not user.is_active:
                return AuthResult(
                    success=False,
                    message="User not found or inactive",
                    error_code="USER_INACTIVE"
                )
            
            # Generate new tokens
            user_data = {
                "id": str(user.id),
                "email": user.email,
                "username": user.username,
                "role": user.role.value
            }
            
            access_token = self.jwt_manager.create_access_token(user_data)
            new_refresh_token = self.jwt_manager.create_refresh_token(user_data)
            
            # Blacklist old refresh token
            self.jwt_manager.blacklist_token(refresh_token)
            
            tokens = {
                "access_token": access_token,
                "refresh_token": new_refresh_token
            }
            
            return AuthResult(
                success=True,
                user=user,
                tokens=tokens,
                message="Token refreshed successfully"
            )
            
        except Exception as e:
            logger.error(f"Error during token refresh: {e}")
            return AuthResult(
                success=False,
                message="Token refresh failed",
                error_code="INTERNAL_ERROR"
            )
    
    async def change_password(
        self,
        user_id: str,
        password_change_data: PasswordChangeRequest,
        db: Session,
        ip_address: str,
        user_agent: str
    ) -> AuthResult:
        """Change user password"""
        try:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return AuthResult(
                    success=False,
                    message="User not found",
                    error_code="USER_NOT_FOUND"
                )
            
            # Verify current password
            if not self.password_manager.verify_password(
                password_change_data.current_password, 
                user.password_hash
            ):
                return AuthResult(
                    success=False,
                    message="Current password is incorrect",
                    error_code="INVALID_CURRENT_PASSWORD"
                )
            
            # Check if new password is different
            if self.password_manager.verify_password(
                password_change_data.new_password, 
                user.password_hash
            ):
                return AuthResult(
                    success=False,
                    message="New password must be different from current password",
                    error_code="SAME_PASSWORD"
                )
            
            # Hash new password
            new_password_hash = self.password_manager.hash_password(
                password_change_data.new_password
            )
            
            # Update password
            user.password_hash = new_password_hash
            user.updated_at = datetime.utcnow()
            db.commit()
            
            return AuthResult(
                success=True,
                message="Password changed successfully"
            )
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error during password change: {e}")
            return AuthResult(
                success=False,
                message="Password change failed",
                error_code="INTERNAL_ERROR"
            )

class UserService:
    """User management service"""
    
    def __init__(self):
        self.password_manager = PasswordManager()
    
    async def get_user_profile(self, user_id: str, db: Session) -> Optional[User]:
        """Get user profile by ID"""
        return db.query(User).filter(User.id == user_id).first()
    
    async def update_user_profile(
        self,
        user_id: str,
        profile_data: UserProfileUpdateRequest,
        db: Session,
        ip_address: str
    ) -> Tuple[bool, str, Optional[User]]:
        """Update user profile"""
        try:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return False, "User not found", None
            
            # Update fields if provided
            if profile_data.first_name is not None:
                user.first_name = profile_data.first_name
            
            if profile_data.last_name is not None:
                user.last_name = profile_data.last_name
            
            if profile_data.bio is not None:
                user.bio = profile_data.bio
            
            if profile_data.avatar_url is not None:
                user.avatar_url = profile_data.avatar_url
            
            if profile_data.timezone is not None:
                user.timezone = profile_data.timezone
            
            if profile_data.language_preference is not None:
                user.language_preference = profile_data.language_preference
            
            if profile_data.learning_style is not None:
                user.learning_style = profile_data.learning_style
            
            if profile_data.preferred_difficulty is not None:
                user.preferred_difficulty = profile_data.preferred_difficulty
            
            if profile_data.learning_goals is not None:
                user.learning_goals = profile_data.learning_goals
            
            user.updated_at = datetime.utcnow()
            db.commit()
            db.refresh(user)
            
            return True, "Profile updated successfully", user
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating user profile: {e}")
            return False, "Profile update failed", None
    
    async def check_username_availability(self, username: str, db: Session) -> bool:
        """Check if username is available"""
        existing_user = db.query(User).filter(User.username == username.lower()).first()
        return existing_user is None
    
    async def check_email_availability(self, email: str, db: Session) -> bool:
        """Check if email is available"""
        existing_user = db.query(User).filter(User.email == email).first()
        return existing_user is None