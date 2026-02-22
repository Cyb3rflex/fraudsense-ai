import logging
import argparse
from ml.data.generator import get_train_test_split
from ml.training.trainer import ModelTrainer
from app.core.config import settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def main():
    parser = argparse.ArgumentParser(description="Train the fraud detection XGBoost model.")
    parser.add_argument("--samples", type=int, default=10000, help="Number of mock samples to generate.")
    args = parser.parse_args()

    logger.info(f"Generating {args.samples} mock transactions for training/testing...")
    # Generator handles train/test splitting implicitly, but we can override if needed
    train_df, test_df = get_train_test_split(test_size=0.2)
    
    # Target variable
    y_train = train_df.pop('is_fraud')
    y_test = test_df.pop('is_fraud')
    
    X_train = train_df
    X_test = test_df

    logger.info("Initializing trainer...")
    trainer = ModelTrainer(artifact_path=settings.MODEL_ARTIFACT_PATH)
    
    logger.info("Starting training process...")
    trainer.train(X_train, y_train, X_test, y_test)
    
    logger.info("Training complete.")

if __name__ == "__main__":
    main()
