from sklearn.base import BaseEstimator, TransformerMixin
import pandas as pd
import numpy as np

class FeatureEngineer(BaseEstimator, TransformerMixin):
    def __init__(self):
        # Columns that we don't want to use as features
        self.drop_cols = ['transaction_id', 'user_id', 'device_id']
        
    def fit(self, X: pd.DataFrame, y=None):
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        df = X.copy()
        
        # We can add derived features here.
        # Example: Log transform of amount for heavy tails
        if 'amount' in df.columns:
            df['log_amount'] = np.log1p(df['amount'])
            
        # Example: Velocity interaction
        if 'amount' in df.columns and 'velocity_24h' in df.columns:
             df['velocity_amount_interaction'] = df['amount'] * df['velocity_24h']
             
        # Drop identifiers
        cols_to_drop = [c for c in self.drop_cols if c in df.columns]
        df = df.drop(columns=cols_to_drop)
        
        return df
