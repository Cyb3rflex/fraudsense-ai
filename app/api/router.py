from fastapi import APIRouter
from app.api.endpoints import predict, health

api_router = APIRouter()
api_router.include_router(predict.router, tags=["predict"])
api_router.include_router(health.router, tags=["health"])

