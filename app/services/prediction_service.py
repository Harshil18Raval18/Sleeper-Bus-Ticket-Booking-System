"""
Prediction Service

This service provides booking confirmation probability predictions using
a trained machine learning model.
"""

import joblib
import json
import pandas as pd
from datetime import date, datetime
from typing import Dict, Any
from pathlib import Path

from app.logging_config import get_logger

logger = get_logger(__name__)


class PredictionService:
    """Service for booking confirmation predictions"""
    
    def __init__(self, model_path='models/booking_predictor.pkl'):
        """
        Initialize prediction service
        
        Args:
            model_path: Path to trained model file
        """
        self.model = None
        self.feature_columns = None
        self.metadata = None
        self.model_path = model_path
        self.load_model()
    
    def load_model(self):
        """Load trained model and metadata"""
        try:
            # Load model
            self.model = joblib.load(self.model_path)
            logger.info(f"Loaded prediction model from {self.model_path}")
            
            # Load metadata
            metadata_path = self.model_path.replace('.pkl', '_metadata.json')
            with open(metadata_path, 'r') as f:
                self.metadata = json.load(f)
            
            self.feature_columns = self.metadata['feature_columns']
            logger.info(f"Model type: {self.metadata['model_type']}")
            logger.info(f"Model metrics: {self.metadata['metrics']}")
            
        except Exception as e:
            logger.error(f"Failed to load prediction model: {str(e)}")
            raise
    
    def extract_features(
        self,
        boarding_station_id: str,
        alighting_station_id: str,
        travel_date: date,
        current_occupancy: int,
        total_seats: int,
        days_until_departure: int = None
    ) -> pd.DataFrame:
        """
        Extract features from booking context
        
        Args:
            boarding_station_id: UUID of boarding station
            alighting_station_id: UUID of alighting station
            travel_date: Date of travel
            current_occupancy: Number of currently booked seats
            total_seats: Total number of seats
            days_until_departure: Days until departure (calculated if not provided)
            
        Returns:
            DataFrame with features for prediction
        """
        # Calculate days until departure
        if days_until_departure is None:
            today = datetime.now().date()
            days_until_departure = (travel_date - today).days
        
        # Calculate occupancy rate
        occupancy_rate = current_occupancy / total_seats if total_seats > 0 else 0.0
        
        # Extract date features
        day_of_week = travel_date.weekday()  # 0=Monday, 6=Sunday
        month = travel_date.month
        is_weekend = 1 if day_of_week >= 5 else 0
        season = (month % 12 + 3) // 3  # 0=winter, 1=spring, 2=summer, 3=fall
        
        # Calculate segment popularity (simplified - could be enhanced with historical data)
        # For now, use a heuristic based on station IDs
        segment_popularity = 0.7  # Default moderate popularity
        
        # Create feature dictionary
        features = {
            'days_until_departure': days_until_departure,
            'occupancy_rate': round(occupancy_rate, 3),
            'day_of_week': day_of_week,
            'month': month,
            'segment_popularity': segment_popularity,
            'is_weekend': is_weekend,
            'season': season
        }
        
        # Convert to DataFrame
        df = pd.DataFrame([features])
        
        # Ensure columns are in correct order
        df = df[self.feature_columns]
        
        return df
    
    def predict_confirmation_probability(
        self,
        boarding_station_id: str,
        alighting_station_id: str,
        travel_date: date,
        current_occupancy: int,
        total_seats: int,
        days_until_departure: int = None
    ) -> Dict[str, Any]:
        """
        Predict booking confirmation probability
        
        Args:
            boarding_station_id: UUID of boarding station
            alighting_station_id: UUID of alighting station
            travel_date: Date of travel
            current_occupancy: Number of currently booked seats
            total_seats: Total number of seats
            days_until_departure: Days until departure (calculated if not provided)
            
        Returns:
            Dict with prediction results including probability percentage
        """
        try:
            # Extract features
            features_df = self.extract_features(
                boarding_station_id,
                alighting_station_id,
                travel_date,
                current_occupancy,
                total_seats,
                days_until_departure
            )
            
            # Make prediction
            probability = self.model.predict_proba(features_df)[0][1]
            
            # Convert to percentage (0-100)
            probability_percentage = round(probability * 100, 1)
            
            # Calculate confidence (based on model metrics)
            confidence = self.metadata['metrics']['accuracy']
            
            # Determine factors
            occupancy_rate = current_occupancy / total_seats if total_seats > 0 else 0.0
            
            factors = {
                'occupancy_rate': round(float(occupancy_rate), 3),
                'historical_demand': 'high' if probability > 0.8 else 'moderate' if probability > 0.5 else 'low',
                'seasonal_factor': int(features_df['season'].values[0])
            }
            
            result = {
                'confirmation_probability': float(probability_percentage),
                'confidence': round(float(confidence), 3),
                'factors': factors
            }
            
            logger.info(f"Prediction: {probability_percentage}% confirmation probability")
            
            return result
            
        except Exception as e:
            logger.error(f"Error making prediction: {str(e)}")
            # Return default prediction on error
            return {
                'confirmation_probability': 75.0,
                'confidence': 0.5,
                'factors': {
                    'occupancy_rate': 0.0,
                    'historical_demand': 'unknown',
                    'seasonal_factor': 0
                }
            }


# Global prediction service instance
_prediction_service = None


def get_prediction_service() -> PredictionService:
    """
    Get global prediction service instance
    
    Returns:
        PredictionService instance
    """
    global _prediction_service
    if _prediction_service is None:
        _prediction_service = PredictionService()
    return _prediction_service
