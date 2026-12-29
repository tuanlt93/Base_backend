from fastapi import APIRouter, Depends

from . import auth, users
from .deps import limit_rate

api_router = APIRouter(dependencies=[Depends(limit_rate)])
api_router.include_router(auth.router)
api_router.include_router(users.router)
