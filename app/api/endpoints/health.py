from fastapi import APIRouter
from app.services.prediction_service import prediction_service

router = APIRouter()

@router.get("/health", description="Check the health of the service.")
async def health_check():
    model_loaded = prediction_service.model is not None
    return {
        "status": "ok",
        "model_loaded": model_loaded
    }
