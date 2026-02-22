# FraudSense AI

A production-ready machine learning system and REST API for real-time online transaction fraud detection.

## Architecture Overview

* **Machine Learning Pipeline (`ml/`)**: Generates mock transactional data (to simulate a real environment), engineers behavioral and transactional features, and trains an XGBoost classifier handling high class imbalance via robust scaling weights. 
* **Model Service (`app/`)**: A modular FastAPI application that dynamically loads the trained artifact, validates incoming JSON payloads via Pydantic, and returns a fraud probability alongside a risk tier (`low`, `medium`, `high`).
* **Deployment**: Fully containerized using Docker and Docker Compose for easy scaling and environment reproducibility.

## Folder Structure

```
fraudsense-ai/
├── app/
│   ├── api/          # FastAPI Routers
│   ├── core/         # Configuration & Settings
│   ├── schemas/      # Pydantic validation schemas
│   └── services/     # Model prediction & loading logic
├── ml/
│   ├── data/         # Data generation & splitting
│   ├── features/     # Scikit-learn Feature Engineering
│   ├── training/     # Training pipeline (XGBoost)
│   ├── evaluation/   # Model metrics 
│   └── models/       # Saved joblib artifacts
├── scripts/
│   └── train.py      # Entry point for training models
├── tests/            # Pytest test suite
├── Dockerfile        # API container build instructions
├── docker-compose.yml 
└── requirements.txt  # Dependencies
```

## Quick Start (Docker)

The easiest way to run the service is using Docker.

1. **Clone the repository**:
   ```bash
   git clone <repo-url>
   cd fraudsense-ai
   ```

2. **Train the initial model**:
   Before the API can serve predictions, it needs a trained model.
   ```bash
   # Install dependencies locally to run the training script
   pip install -r requirements.txt
   
   # Train the model (artifacts saved to ml/models/)
   python scripts/train.py --samples 50000
   ```

3. **Start the API service**:
   ```bash
   docker compose up --build -d
   ```

4. **Verify Health**:
   ```bash
   curl http://localhost:8000/api/v1/health
   ```
   *Expected Response:*
   `{"status":"ok","model_loaded":true}`

## Local Development Setup

If you wish to develop or run tests locally without Docker:

```bash
# Set up a virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run tests
pytest tests/ -v

# Start the API server locally
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API Usage Example

The API exposes a `POST /api/v1/predict` endpoint. It expects a JSON payload matching the `TransactionRequest` schema.

**Request:**
```bash
curl -X 'POST' \
  'http://localhost:8000/api/v1/predict' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "transaction_id": "txn_abc123",
  "user_id": "user_456",
  "amount": 850.50,
  "merchant_category": "electronics",
  "device_id": "dev_789",
  "ip_address": "192.168.1.100",
  "location_country": "US",
  "time_since_last_txn": 30.5,
  "velocity_24h": 5
}'
```

**Response:**
```json
{
  "transaction_id": "txn_abc123",
  "fraud_probability": 0.824,
  "risk_level": "high"
}
```

## Configuration

You can configure the application via environment variables or a `.env` file in the root directory:

* `LOG_LEVEL`: Default is `INFO`.
* `MODEL_ARTIFACT_PATH`: Change where the app looks for the model (default: `ml/models/latest_model.joblib`).
* `HIGH_RISK_THRESHOLD`: Threshold to classify as `high` risk (default `0.8`).
* `MEDIUM_RISK_THRESHOLD`: Threshold to classify as `medium` risk (default `0.4`).
