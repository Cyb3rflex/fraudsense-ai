import joblib
import logging
import pandas as pd
from typing import Optional, Any
from app.core.config import settings
from app.schemas.transaction import TransactionRequest, PredictionResponse

logger = logging.getLogger(__name__)

class PredictionService:
    def __init__(self):
        self.model: Optional[Any] = None
        self.load_model()

    def load_model(self):
        """Loads the machine learning model from the designated path."""
        try:
            self.model = joblib.load(settings.MODEL_ARTIFACT_PATH)
            logger.info(f"Successfully loaded model from {settings.MODEL_ARTIFACT_PATH}")
        except FileNotFoundError:
            logger.warning(f"Model not found at {settings.MODEL_ARTIFACT_PATH}. Predictions will fail until a model is trained.")
            self.model = None
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            self.model = None

    def _determine_risk_level(self, probability: float) -> str:
        """Determines the risk level based on configured thresholds."""
        if probability >= settings.HIGH_RISK_THRESHOLD:
            return "high"
        elif probability >= settings.MEDIUM_RISK_THRESHOLD:
            return "medium"
        return "low"
        
    def _preprocess_input(self, transaction: TransactionRequest) -> pd.DataFrame:
        """Convert the request into a dataframe format expected by the model pipeline."""
        # Typically, the model pipeline handles dropping unused columns (like ID)
        # or encoding categorical columns. We pass it exactly as a dict.
        data = transaction.model_dump()
        return pd.DataFrame([data])

    def predict(self, transaction: TransactionRequest) -> PredictionResponse:
        """Runs inference on the transaction and returns a prediction."""
        if self.model is None:
            # Fallback or error logic depending on your preference.
            # In a real system you might return an error or try to reload.
            raise RuntimeError("Model is not loaded. Cannot perform prediction.")
            
        try:
            df = self._preprocess_input(transaction)
            # The pipeline should output predict_proba for class 1 (fraud)
            prob_array = self.model.predict_proba(df)
            
            # Binary classification, assume index 1 is positive class
            fraud_probability = float(prob_array[0][1])
            
            risk_level = self._determine_risk_level(fraud_probability)
            
            # Simple logging of predictions
            logger.info(f"Prediction for {transaction.transaction_id}: prob={fraud_probability:.4f}, risk={risk_level}")
            
            return PredictionResponse(
                transaction_id=transaction.transaction_id,
                fraud_probability=fraud_probability,
                risk_level=risk_level
            )
        except Exception as e:
            logger.error(f"Error during prediction for transaction {transaction.transaction_id}: {e}")
            raise

prediction_service = PredictionService()
