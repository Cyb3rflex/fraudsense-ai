import pandas as pd
import numpy as np
from typing import Tuple

def generate_mock_data(n_samples: int = 5000) -> pd.DataFrame:
    """
    Generates synthetic transaction data for training the fraud detection model.
    Includes intentional class imbalance (fraud is rare).
    """
    np.random.seed(42)

    data = {
        'transaction_id': [f'txn_{i}' for i in range(n_samples)],
        'user_id': [f'user_{np.random.randint(1000, 1500)}' for _ in range(n_samples)],
        'amount': np.random.exponential(scale=100, size=n_samples),
        'merchant_category': np.random.choice(
            ['retail', 'electronics', 'travel', 'food', 'gaming'], 
            size=n_samples, p=[0.4, 0.2, 0.1, 0.2, 0.1]
        ),
        'device_id': [f'dev_{np.random.randint(100, 500)}' for _ in range(n_samples)],
        'ip_address': [f'{np.random.randint(1, 255)}.{np.random.randint(1, 255)}.1.1' for _ in range(n_samples)],
        'location_country': np.random.choice(['US', 'UK', 'CA', 'DE', 'FR', 'NG', 'RU'], size=n_samples, p=[0.6, 0.1, 0.1, 0.05, 0.05, 0.05, 0.05]),
        'time_since_last_txn': np.random.exponential(scale=3600*24, size=n_samples), # seconds
        'velocity_24h': np.random.poisson(lam=2, size=n_samples)
    }

    df = pd.DataFrame(data)

    # Generate labels (is_fraud) based on some heuristics to make the model learnable
    # High velocity, specific countries, and high amounts increase fraud probability
    fraud_prob = np.zeros(n_samples)
    
    # Base probability
    fraud_prob += 0.01 
    
    # Heuristics
    fraud_prob[df['velocity_24h'] > 10] += 0.3
    fraud_prob[df['amount'] > 500] += 0.2
    fraud_prob[df['location_country'].isin(['NG', 'RU'])] += 0.2
    fraud_prob[df['merchant_category'] == 'gaming'] += 0.1
    fraud_prob[df['time_since_last_txn'] < 60] += 0.2
    
    # Cap at 0.95 to maintain some randomness
    fraud_prob = np.clip(fraud_prob, 0, 0.95)
    
    # Generate binary labels based on probabilities
    df['is_fraud'] = np.random.binomial(1, fraud_prob)

    return df

def get_train_test_split(test_size: float = 0.2) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Generates mock data and splits it into train/test."""
    from sklearn.model_selection import train_test_split
    df = generate_mock_data()
    train, test = train_test_split(df, test_size=test_size, random_state=42, stratify=df['is_fraud'])
    return train, test
