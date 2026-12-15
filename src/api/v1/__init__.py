from fastapi import APIRouter

from .auth import router as auth_router
from .health import router as health_router
from .hotels import router as hotels_router
from .rooms import router as rooms_router
from .users import router as users_router

router = APIRouter(prefix='/api/v1')
router.include_router(health_router)
router.include_router(auth_router)
router.include_router(users_router)
router.include_router(hotels_router)
router.include_router(rooms_router)
