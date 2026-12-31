from fastapi import APIRouter

from sdc.api.routes import breaks, health, lookups

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(breaks.router, prefix="/breaks", tags=["breaks"])
api_router.include_router(lookups.router, tags=["lookups"])
