"""
Train Booking Confirmation Prediction Model

This script trains a machine learning model to predict booking confirmation
probability based on historical booking data.
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report, confusion_matrix
import joblib
import json


def load_training_data(filepath='data/training_data.csv'):
    """
    Load training data from CSV
    
    Args:
        filepath: Path to training data CSV file
        
    Returns:
        DataFrame with training data
    """
    df = pd.read_csv(filepath)
    print(f"Loaded {len(df)} records from {filepath}")
    return df


def prepare_features(df):
    """
    Prepare features and target for training
    
    Args:
        df: DataFrame with training data
        
    Returns:
        Tuple of (X, y) where X is features and y is target
    """
    feature_columns = [
        'days_until_departure', 'occupancy_rate', 'day_of_week',
        'month', 'segment_popularity', 'is_weekend', 'season'
    ]
    
    X = df[feature_columns]
    y = df['booking_confirmed']
    
    return X, y, feature_columns


def train_logistic_regression(X_train, y_train):
    """
    Train Logistic Regression model
    
    Args:
        X_train: Training features
        y_train: Training target
        
    Returns:
        Trained model
    """
    model = LogisticRegression(random_state=42, max_iter=1000)
    model.fit(X_train, y_train)
    return model


def train_random_forest(X_train, y_train):
    """
    Train Random Forest model
    
    Args:
        X_train: Training features
        y_train: Training target
        
    Returns:
        Trained model
    """
    model = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=10)
    model.fit(X_train, y_train)
    return model


def evaluate_model(model, X_test, y_test, model_name="Model"):
    """
    Evaluate model performance
    
    Args:
        model: Trained model
        X_test: Test features
        y_test: Test target
        model_name: Name of model for display
        
    Returns:
        Dict with evaluation metrics
    """
    y_pred = model.predict(X_test)
    y_pred_proba = model.predict_proba(X_test)[:, 1]
    
    metrics = {
        'accuracy': accuracy_score(y_test, y_pred),
        'precision': precision_score(y_test, y_pred),
        'recall': recall_score(y_test, y_pred),
        'f1_score': f1_score(y_test, y_pred)
    }
    
    print(f"\n{model_name} Performance:")
    print(f"Accuracy:  {metrics['accuracy']:.4f}")
    print(f"Precision: {metrics['precision']:.4f}")
    print(f"Recall:    {metrics['recall']:.4f}")
    print(f"F1 Score:  {metrics['f1_score']:.4f}")
    
    print(f"\nConfusion Matrix:")
    print(confusion_matrix(y_test, y_pred))
    
    print(f"\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Cancelled', 'Confirmed']))
    
    return metrics


def cross_validate_model(model, X, y, model_name="Model"):
    """
    Perform cross-validation
    
    Args:
        model: Model to validate
        X: Features
        y: Target
        model_name: Name of model for display
        
    Returns:
        Cross-validation scores
    """
    scores = cross_val_score(model, X, y, cv=5, scoring='accuracy')
    print(f"\n{model_name} Cross-Validation Scores:")
    print(f"Scores: {scores}")
    print(f"Mean: {scores.mean():.4f} (+/- {scores.std() * 2:.4f})")
    return scores


def save_model(model, feature_columns, metrics, filepath='models/booking_predictor.pkl'):
    """
    Save trained model and metadata
    
    Args:
        model: Trained model
        feature_columns: List of feature column names
        metrics: Dict of evaluation metrics
        filepath: Path to save model
    """
    # Save model
    joblib.dump(model, filepath)
    print(f"\nModel saved to {filepath}")
    
    # Save metadata
    metadata = {
        'feature_columns': feature_columns,
        'metrics': metrics,
        'model_type': type(model).__name__
    }
    
    metadata_path = filepath.replace('.pkl', '_metadata.json')
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=2)
    print(f"Metadata saved to {metadata_path}")


def main():
    """Train and evaluate booking confirmation prediction model"""
    print("=" * 60)
    print("Booking Confirmation Prediction Model Training")
    print("=" * 60)
    
    # Load data
    df = load_training_data()
    
    # Prepare features
    X, y, feature_columns = prepare_features(df)
    print(f"\nFeatures: {feature_columns}")
    print(f"Target distribution:")
    print(y.value_counts(normalize=True))
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"\nTraining set: {len(X_train)} samples")
    print(f"Test set: {len(X_test)} samples")
    
    # Train Logistic Regression
    print("\n" + "=" * 60)
    print("Training Logistic Regression Model")
    print("=" * 60)
    lr_model = train_logistic_regression(X_train, y_train)
    lr_metrics = evaluate_model(lr_model, X_test, y_test, "Logistic Regression")
    cross_validate_model(lr_model, X, y, "Logistic Regression")
    
    # Train Random Forest
    print("\n" + "=" * 60)
    print("Training Random Forest Model")
    print("=" * 60)
    rf_model = train_random_forest(X_train, y_train)
    rf_metrics = evaluate_model(rf_model, X_test, y_test, "Random Forest")
    cross_validate_model(rf_model, X, y, "Random Forest")
    
    # Feature importance for Random Forest
    if hasattr(rf_model, 'feature_importances_'):
        print("\nFeature Importances (Random Forest):")
        importances = pd.DataFrame({
            'feature': feature_columns,
            'importance': rf_model.feature_importances_
        }).sort_values('importance', ascending=False)
        print(importances)
    
    # Select best model (based on F1 score)
    if rf_metrics['f1_score'] > lr_metrics['f1_score']:
        best_model = rf_model
        best_metrics = rf_metrics
        best_name = "Random Forest"
    else:
        best_model = lr_model
        best_metrics = lr_metrics
        best_name = "Logistic Regression"
    
    print("\n" + "=" * 60)
    print(f"Best Model: {best_name}")
    print("=" * 60)
    
    # Save best model
    save_model(best_model, feature_columns, best_metrics)
    
    # Test prediction
    print("\n" + "=" * 60)
    print("Sample Predictions")
    print("=" * 60)
    
    # High probability scenario
    high_prob_features = pd.DataFrame([{
        'days_until_departure': 2,
        'occupancy_rate': 0.9,
        'day_of_week': 5,  # Saturday
        'month': 7,  # July (summer)
        'segment_popularity': 0.95,
        'is_weekend': 1,
        'season': 2  # Summer
    }])
    high_prob = best_model.predict_proba(high_prob_features)[0][1] * 100
    print(f"High probability scenario: {high_prob:.1f}%")
    print(f"  - 2 days until departure, 90% occupancy, weekend, summer")
    
    # Low probability scenario
    low_prob_features = pd.DataFrame([{
        'days_until_departure': 28,
        'occupancy_rate': 0.1,
        'day_of_week': 1,  # Tuesday
        'month': 1,  # January (winter)
        'segment_popularity': 0.4,
        'is_weekend': 0,
        'season': 0  # Winter
    }])
    low_prob = best_model.predict_proba(low_prob_features)[0][1] * 100
    print(f"Low probability scenario: {low_prob:.1f}%")
    print(f"  - 28 days until departure, 10% occupancy, weekday, winter")
    
    print("\n" + "=" * 60)
    print("Training Complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
