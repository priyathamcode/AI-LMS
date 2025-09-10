from fastapi import APIRouter
from .auth import router as auth_router
from .users import router as users_router
from .courses import router as courses_router
from .ai import router as ai_router

api_router = APIRouter()

api_router.include_router(auth_router, prefix="/auth", tags=["authentication"])
api_router.include_router(users_router, prefix="/users", tags=["users"])
api_router.include_router(courses_router, prefix="/courses", tags=["courses"])
api_router.include_router(ai_router, prefix="/ai", tags=["ai"])