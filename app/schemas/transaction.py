from pydantic import BaseModel, Field, condecimal, constr
from typing import Literal, Optional


class TransactionRequest(BaseModel):
    transaction_id: str = Field(..., description="Unique identifier for the transaction")
    user_id: str = Field(..., description="Unique identifier for the user")
    amount: float = Field(..., gt=0, description="Transaction amount in USD")
    merchant_category: str = Field(..., description="Category of the merchant")
    device_id: str = Field(..., description="Unique identifier for the device used")
    ip_address: str = Field(..., description="IP address of the user")
    location_country: str = Field(..., min_length=2, max_length=2, description="ISO 3166-1 alpha-2 country code")
    
    # Behavioral features
    time_since_last_txn: float = Field(..., ge=0, description="Time in seconds since last transaction by this user")
    velocity_24h: int = Field(..., ge=0, description="Number of transactions by this user in the last 24 hours")
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "transaction_id": "txn_123456789",
                "user_id": "user_987654",
                "amount": 150.00,
                "merchant_category": "electronics",
                "device_id": "dev_abc123",
                "ip_address": "192.168.1.1",
                "location_country": "US",
                "time_since_last_txn": 86400.0,
                "velocity_24h": 2
            }
        }
    }


class PredictionResponse(BaseModel):
    transaction_id: str = Field(..., description="Transaction ID from the request")
    fraud_probability: float = Field(..., ge=0.0, le=1.0, description="Probability of the transaction being fraudulent [0, 1]")
    risk_level: Literal["low", "medium", "high"] = Field(..., description="Risk tier based on thresholds")
