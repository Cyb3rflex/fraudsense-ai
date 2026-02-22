import joblib
import os
import logging
from typing import Tuple
import pandas as pd

from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from xgboost import XGBClassifier

from ml.features.engineering import FeatureEngineer
from ml.evaluation.metrics import evaluate_model
from app.core.config import settings

logger = logging.getLogger(__name__)

class ModelTrainer:
    def __init__(self, artifact_path: str = settings.MODEL_ARTIFACT_PATH):
        self.artifact_path = artifact_path
        # Define categorical and numerical columns based on expected generated data features
        self.categorical_features = ['merchant_category', 'location_country']
        # 'ip_address' is high cardinality, usually requires specialized embeddings.
        # Dropping it for this baseline.
        self.drop_features = ['ip_address'] 

    def build_pipeline(self) -> Pipeline:
        """Constructs the full ML pipeline."""
        
        # Preprocessor: scales numerical columns and One-Hot encodes categorical
        # Since FeatureEngineer runs first, any new columns need to be designated
        numeric_features = ['amount', 'log_amount', 'velocity_amount_interaction', 'time_since_last_txn', 'velocity_24h']
        
        preprocessor = ColumnTransformer(
            transformers=[
                ('num', StandardScaler(), numeric_features),
                ('cat', OneHotEncoder(handle_unknown='ignore'), self.categorical_features),
                ('drop', 'drop', self.drop_features)
            ],
            remainder='passthrough' # Shouldn't be anything else left, but just in case
        )

        # Scale_pos_weight is standard for handling class imbalance in XGBoost
        # We estimate it on training data dynamically, or set a high static one.
        # Here we let XGBClassifier manage it dynamically if possible, or set a conservative scalar.
        model = XGBClassifier(
            n_estimators=100,
            max_depth=5,
            learning_rate=0.1,
            scale_pos_weight=10, # Give higher weight to minority (fraud) class
            random_state=42,
            eval_metric="auc",
            use_label_encoder=False
        )

        pipeline = Pipeline(steps=[
            ('engineer', FeatureEngineer()),
            ('preprocessor', preprocessor),
            ('classifier', model)
        ])
        
        return pipeline

    def calculate_scale_pos_weight(self, y: pd.Series) -> float:
        """Calculates scale_pos_weight for handling imbalance."""
        # weight = neg_samples / pos_samples
        counts = y.value_counts()
        if 1 in counts and counts[1] > 0:
             return counts[0] / counts[1]
        return 1.0


    def train(self, X_train: pd.DataFrame, y_train: pd.Series, X_test: pd.DataFrame, y_test: pd.Series):
        """Trains the pipeline and evaluates it."""
        logger.info("Initializing modeling pipeline...")
        pipeline = self.build_pipeline()
        
        # Adjust class weights dynamically based on training split
        scale_weight = self.calculate_scale_pos_weight(y_train)
        pipeline.set_params(classifier__scale_pos_weight=scale_weight)
        
        logger.info(f"Training XGBoost model (scale_pos_weight={scale_weight:.2f})")
        pipeline.fit(X_train, y_train)
        
        logger.info("Evaluating model on test set...")
        y_pred = pipeline.predict(X_test)
        y_prob = pipeline.predict_proba(X_test)[:, 1]
        
        metrics = evaluate_model(y_test, y_pred, y_prob)
        logger.info(f"Evaluation Metrics: {metrics}")
        
        self.save_model(pipeline)
        return metrics

    def save_model(self, pipeline: Pipeline):
        """Saves the fitted pipeline to the configure path."""
        os.makedirs(os.path.dirname(self.artifact_path), exist_ok=True)
        joblib.dump(pipeline, self.artifact_path)
        logger.info(f"Model saved locally at {self.artifact_path}")
