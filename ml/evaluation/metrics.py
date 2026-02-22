from sklearn.metrics import precision_score, recall_score, f1_score, roc_auc_score, accuracy_score
import pandas as pd
import numpy as np
from typing import Dict, Any

def evaluate_model(y_true: pd.Series, y_pred: np.ndarray, y_prob: np.ndarray) -> Dict[str, Any]:
    """
    Computes standard evaluation metrics for a binary classification model.
    """
    metrics = {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "f1_score": float(f1_score(y_true, y_pred, zero_division=0))
    }
    
    # Not all models support predict_proba, but ours does.
    if y_prob is not None:
        try:
             metrics["roc_auc"] = float(roc_auc_score(y_true, y_prob))
        except ValueError:
             # In case only one class is present in y_true during quick testing
             metrics["roc_auc"] = None
             
    return metrics
