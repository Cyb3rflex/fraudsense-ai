import pytest
import pandas as pd
import numpy as np
from ml.data.generator import generate_mock_data
from ml.features.engineering import FeatureEngineer
from ml.evaluation.metrics import evaluate_model

def test_mock_data_generation():
    df = generate_mock_data(n_samples=100)
    assert len(df) == 100
    assert 'is_fraud' in df.columns
    # Probabilistic so might be 0 fraud in 100 samples sometimes, 
    # but structure should be correct
    assert not df.isnull().any().any()

def test_feature_engineer():
    df = pd.DataFrame({
        'transaction_id': ['t1'],
        'user_id': ['u1'],
        'device_id': ['d1'],
        'amount': [100.0],
        'velocity_24h': [2],
        'other': ['val']
    })
    
    fe = FeatureEngineer()
    fe.fit(df)
    transformed = fe.transform(df)
    
    # Should drop identifiers
    assert 'transaction_id' not in transformed.columns
    assert 'user_id' not in transformed.columns
    assert 'device_id' not in transformed.columns
    
    # Should add derived features
    assert 'log_amount' in transformed.columns
    assert 'velocity_amount_interaction' in transformed.columns
    assert 'other' in transformed.columns

def test_metrics_evaluation():
    # True labels: 0, 0, 1, 1
    y_true = pd.Series([0, 0, 1, 1])
    
    # Perfect predictions
    y_pred = np.array([0, 0, 1, 1])
    y_prob = np.array([0.1, 0.2, 0.8, 0.9])
    
    metrics = evaluate_model(y_true, y_pred, y_prob)
    
    assert metrics['accuracy'] == 1.0
    assert metrics['precision'] == 1.0
    assert metrics['recall'] == 1.0
    assert metrics['f1_score'] == 1.0
    assert metrics['roc_auc'] == 1.0 
