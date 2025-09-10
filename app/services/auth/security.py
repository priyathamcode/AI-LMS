# security.py - Security utilities for authentication
import hashlib
import secrets
import jwt
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from passlib.context import CryptContext
import logging
import os
import redis
import time

logger = logging.getLogger(__name__)

# Password hashing configuration
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT Configuration
class JWTConfig:
    SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-super-secret-jwt-key-change-in-production")
    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))

class PasswordManager:
    """Password hashing and verification utilities"""
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password using bcrypt"""
        return pwd_context.hash(password)
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash"""
        try:
            return pwd_context.verify(plain_password, hashed_password)
        except Exception as e:
            logger.error(f"Password verification error: {e}")
            return False
    
    @staticmethod
    def generate_random_password(length: int = 16) -> str:
        """Generate a secure random password"""
        alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*"
        return ''.join(secrets.choice(alphabet) for _ in range(length))

class JWTManager:
    """JWT token management utilities"""
    
    def __init__(self, redis_client: Optional[redis.Redis] = None):
        self.redis_client = redis_client
        self.config = JWTConfig()
    
    def create_access_token(self, user_data: Dict[str, Any]) -> str:
        """Create JWT access token"""
        now = datetime.utcnow()
        expires = now + timedelta(minutes=self.config.ACCESS_TOKEN_EXPIRE_MINUTES)
        
        payload = {
            "sub": str(user_data["id"]),
            "email": user_data["email"],
            "username": user_data["username"],
            "role": user_data["role"],
            "exp": expires.timestamp(),
            "iat": now.timestamp(),
            "jti": secrets.token_urlsafe(32),
            "token_type": "access"
        }
        
        return jwt.encode(payload, self.config.SECRET_KEY, algorithm=self.config.ALGORITHM)
    
    def create_refresh_token(self, user_data: Dict[str, Any]) -> str:
        """Create JWT refresh token"""
        now = datetime.utcnow()
        expires = now + timedelta(days=self.config.REFRESH_TOKEN_EXPIRE_DAYS)
        
        payload = {
            "sub": str(user_data["id"]),
            "email": user_data["email"],
            "username": user_data["username"],
            "role": user_data["role"],
            "exp": expires.timestamp(),
            "iat": now.timestamp(),
            "jti": secrets.token_urlsafe(32),
            "token_type": "refresh"
        }
        
        return jwt.encode(payload, self.config.SECRET_KEY, algorithm=self.config.ALGORITHM)
    
    def verify_token(self, token: str, token_type: str = "access") -> Optional[Dict[str, Any]]:
        """Verify and decode JWT token"""
        try:
            # Check if token is blacklisted
            if self.is_token_blacklisted(token):
                return None
            
            payload = jwt.decode(
                token, 
                self.config.SECRET_KEY, 
                algorithms=[self.config.ALGORITHM]
            )
            
            # Verify token type
            if token_type and payload.get("token_type") != token_type:
                return None
            
            # Check expiration
            if payload.get("exp", 0) < datetime.utcnow().timestamp():
                return None
            
            return payload
            
        except jwt.ExpiredSignatureError:
            logger.warning("Token expired")
            return None
        except jwt.InvalidTokenError as e:
            logger.warning(f"Invalid token: {e}")
            return None
        except Exception as e:
            logger.error(f"Token verification error: {e}")
            return None
    
    def blacklist_token(self, token: str, expires_in: Optional[int] = None):
        """Add token to blacklist"""
        if not self.redis_client:
            return
        
        try:
            # Extract JTI from token
            payload = jwt.decode(
                token, 
                self.config.SECRET_KEY, 
                algorithms=[self.config.ALGORITHM],
                options={"verify_exp": False}
            )
            
            jti = payload.get("jti")
            if jti:
                # Use token expiration if not provided
                if expires_in is None:
                    exp = payload.get("exp", 0)
                    expires_in = max(0, int(exp - datetime.utcnow().timestamp()))
                
                self.redis_client.setex(f"blacklist:token:{jti}", expires_in, "1")
                
        except Exception as e:
            logger.error(f"Error blacklisting token: {e}")
    
    def is_token_blacklisted(self, token: str) -> bool:
        """Check if token is blacklisted"""
        if not self.redis_client:
            return False
        
        try:
            payload = jwt.decode(
                token, 
                self.config.SECRET_KEY, 
                algorithms=[self.config.ALGORITHM],
                options={"verify_exp": False}
            )
            
            jti = payload.get("jti")
            if jti:
                return self.redis_client.exists(f"blacklist:token:{jti}")
            
        except Exception as e:
            logger.error(f"Error checking token blacklist: {e}")
        
        return False

class RateLimiter:
    """Rate limiting utilities"""
    
    def __init__(self, redis_client: redis.Redis):
        self.redis_client = redis_client
    
    def is_rate_limited(self, key: str, limit: int, window_seconds: int) -> Dict[str, Any]:
        """Check if key is rate limited using sliding window"""
        now = time.time()
        pipeline = self.redis_client.pipeline()
        
        # Remove expired entries
        pipeline.zremrangebyscore(key, 0, now - window_seconds)
        
        # Count current requests
        pipeline.zcard(key)
        
        # Add current request
        pipeline.zadd(key, {str(now): now})
        
        # Set expiration
        pipeline.expire(key, window_seconds)
        
        results = pipeline.execute()
        current_requests = results[1]
        
        return {
            "allowed": current_requests < limit,
            "limit": limit,
            "remaining": max(0, limit - current_requests - 1),
            "reset_time": int(now + window_seconds),
            "retry_after": window_seconds if current_requests >= limit else None
        }

class SecurityMiddleware:
    """Security middleware utilities"""
    
    @staticmethod
    def get_client_ip(request) -> str:
        """Extract client IP address from request"""
        # Check for forwarded headers (behind proxy/load balancer)
        forwarded_for = request.headers.get('X-Forwarded-For')
        if forwarded_for:
            return forwarded_for.split(',')[0].strip()
        
        real_ip = request.headers.get('X-Real-IP')
        if real_ip:
            return real_ip
        
        return request.client.host if request.client else "unknown"
    
    @staticmethod
    def sanitize_user_agent(user_agent: str) -> str:
        """Sanitize user agent string"""
        if not user_agent:
            return "unknown"
        
        # Truncate if too long
        if len(user_agent) > 500:
            user_agent = user_agent[:500]
        
        # Remove potentially dangerous characters
        dangerous_chars = ['<', '>', '"', "'", '&', '\n', '\r', '\t']
        for char in dangerous_chars:
            user_agent = user_agent.replace(char, '')
        
        return user_agent

# Initialize security components
def initialize_security(redis_client: Optional[redis.Redis] = None) -> Dict[str, Any]:
    """Initialize security components"""
    
    jwt_manager = JWTManager(redis_client)
    rate_limiter = RateLimiter(redis_client) if redis_client else None
    
    return {
        "jwt_manager": jwt_manager,
        "rate_limiter": rate_limiter,
        "password_manager": PasswordManager()
    }