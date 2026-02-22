from fastapi import APIRouter, HTTPException, status
from app.schemas.transaction import TransactionRequest, PredictionResponse
from app.services.prediction_service import prediction_service
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post(
    "/predict", 
    response_model=PredictionResponse,
    description="Analyze a transaction for fraud indicators and return a risk level."
)
async def predict_fraud(transaction: TransactionRequest):
    try:
        # In a high-throughput env, you'd likely use a queue here,
        # but for this synchronous direct-API example, we call it directly.
        response = prediction_service.predict(transaction)
        return response
    except RuntimeError as e:
        logger.error(f"RuntimeError in /predict endpoint: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unhandled error in /predict endpoint: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while processing the prediction."
        )
