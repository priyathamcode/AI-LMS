# auth.py - Authentication API endpoints
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database import get_postgres_session, get_redis_client
from app.services.auth.auth_service import AuthenticationService, UserService
from app.services.auth.security import initialize_security, SecurityMiddleware
from app.models.auth_models import (
    UserRegistrationRequest, UserLoginRequest, PasswordChangeRequest,
    UserProfileUpdateRequest, TokenResponse, UserProfileResponse, 
    APIResponse, RefreshTokenRequest
)
from app.models.postgresql_models import User, UserRole
import logging

logger = logging.getLogger(__name__)

router = APIRouter()
security = HTTPBearer()

# Global service instances
auth_service: Optional[AuthenticationService] = None
user_service: Optional[UserService] = None

# Dependency to get security components
async def get_auth_service(redis_client = Depends(get_redis_client)) -> AuthenticationService:
    global auth_service
    if not auth_service:
        security_components = initialize_security(redis_client)
        auth_service = AuthenticationService(
            jwt_manager=security_components["jwt_manager"],
            rate_limiter=security_components["rate_limiter"]
        )
    return auth_service

async def get_user_service() -> UserService:
    global user_service
    if not user_service:
        user_service = UserService()
    return user_service

# Helper functions
def get_client_info(request: Request) -> tuple[str, str]:
    """Extract client IP and User-Agent from request"""
    ip_address = SecurityMiddleware.get_client_ip(request)
    user_agent = SecurityMiddleware.sanitize_user_agent(
        request.headers.get("User-Agent", "")
    )
    return ip_address, user_agent

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_postgres_session),
    auth_service: AuthenticationService = Depends(get_auth_service)
) -> User:
    """Get current authenticated user from JWT token"""
    try:
        token = credentials.credentials
        payload = auth_service.jwt_manager.verify_token(token, "access")
        
        if not payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        user_id = payload.get("sub")
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        return user
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in get_current_user: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication failed",
            headers={"WWW-Authenticate": "Bearer"},
        )

# Authentication Routes

@router.post("/register", response_model=APIResponse)
async def register(
    registration_data: UserRegistrationRequest,
    request: Request,
    db: Session = Depends(get_postgres_session),
    auth_service: AuthenticationService = Depends(get_auth_service)
):
    """Register a new user"""
    try:
        ip_address, user_agent = get_client_info(request)
        
        result = await auth_service.register_user(
            registration_data, db, ip_address, user_agent
        )
        
        if result.success:
            response_data = {
                "user_id": str(result.user.id),
                "message": result.message
            }
            
            if result.tokens:
                response_data["tokens"] = result.tokens
            
            return APIResponse(
                success=True,
                message=result.message,
                data=response_data
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result.message
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Registration error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed"
        )

@router.post("/login", response_model=TokenResponse)
async def login(
    login_data: UserLoginRequest,
    request: Request,
    db: Session = Depends(get_postgres_session),
    auth_service: AuthenticationService = Depends(get_auth_service)
):
    """Authenticate user and return JWT tokens"""
    try:
        ip_address, user_agent = get_client_info(request)
        
        result = await auth_service.authenticate_user(
            login_data, db, ip_address, user_agent
        )
        
        if not result.success:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=result.message
            )
        
        return TokenResponse(
            access_token=result.tokens["access_token"],
            refresh_token=result.tokens["refresh_token"],
            expires_in=30 * 60,  # 30 minutes
            user_id=str(result.user.id),
            role=result.user.role
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed"
        )

@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    refresh_data: RefreshTokenRequest,
    request: Request,
    db: Session = Depends(get_postgres_session),
    auth_service: AuthenticationService = Depends(get_auth_service)
):
    """Refresh access token"""
    try:
        ip_address, user_agent = get_client_info(request)
        
        result = await auth_service.refresh_token(
            refresh_data.refresh_token, db, ip_address, user_agent
        )
        
        if not result.success:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=result.message
            )
        
        return TokenResponse(
            access_token=result.tokens["access_token"],
            refresh_token=result.tokens["refresh_token"],
            expires_in=30 * 60,  # 30 minutes
            user_id=str(result.user.id),
            role=result.user.role
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Token refresh error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Token refresh failed"
        )

@router.post("/change-password", response_model=APIResponse)
async def change_password(
    password_data: PasswordChangeRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_postgres_session),
    auth_service: AuthenticationService = Depends(get_auth_service)
):
    """Change user password"""
    try:
        ip_address, user_agent = get_client_info(request)
        
        result = await auth_service.change_password(
            str(current_user.id), password_data, db, ip_address, user_agent
        )
        
        if result.success:
            return APIResponse(
                success=True,
                message=result.message
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result.message
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Password change error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Password change failed"
        )

# Profile Management Routes

@router.get("/profile", response_model=UserProfileResponse)
async def get_profile(
    current_user: User = Depends(get_current_user)
):
    """Get current user profile"""
    return UserProfileResponse.from_orm(current_user)

@router.put("/profile", response_model=APIResponse)
async def update_profile(
    profile_data: UserProfileUpdateRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_postgres_session),
    user_service: UserService = Depends(get_user_service)
):
    """Update user profile"""
    try:
        ip_address, _ = get_client_info(request)
        
        success, message, updated_user = await user_service.update_user_profile(
            str(current_user.id), profile_data, db, ip_address
        )
        
        if success:
            return APIResponse(
                success=True,
                message=message,
                data=UserProfileResponse.from_orm(updated_user)
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Profile update error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Profile update failed"
        )

@router.get("/me", response_model=UserProfileResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """Get current authenticated user information"""
    return UserProfileResponse.from_orm(current_user)