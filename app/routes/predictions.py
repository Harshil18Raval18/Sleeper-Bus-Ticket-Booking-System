"""
Prediction API Routes

Endpoints for booking confirmation probability predictions.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from datetime import date
from typing import Dict, Any

from app.services.prediction_service import get_prediction_service, PredictionService
from app.logging_config import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/predictions", tags=["predictions"])


class PredictionRequest(BaseModel):
    """Request schema for prediction"""
    boarding_station_id: str = Field(..., description="UUID of boarding station")
    alighting_station_id: str = Field(..., description="UUID of alighting station")
    travel_date: date = Field(..., description="Date of travel")
    current_occupancy: int = Field(..., ge=0, description="Number of currently booked seats")
    total_seats: int = Field(..., gt=0, description="Total number of seats")
    days_until_departure: int = Field(None, ge=0, description="Days until departure (optional)")


class PredictionResponse(BaseModel):
    """Response schema for prediction"""
    confirmation_probability: float = Field(..., description="Confirmation probability (0-100)")
    confidence: float = Field(..., description="Model confidence score")
    factors: Dict[str, Any] = Field(..., description="Factors influencing prediction")


@router.post("/confirmation", response_model=PredictionResponse)
def predict_confirmation(
    request: PredictionRequest,
    prediction_service: PredictionService = Depends(get_prediction_service)
):
    """
    Predict booking confirmation probability
    
    This endpoint uses a trained machine learning model to predict the likelihood
    of a booking being confirmed based on:
    - Days until departure
    - Current occupancy rate
    - Day of week and season
    - Route segment popularity
    
    Args:
        request: Prediction request with booking context
        prediction_service: Prediction service instance
        
    Returns:
        Prediction with probability percentage (0-100) and confidence score
        
    Raises:
        400: Invalid request parameters
        500: Prediction service error
    """
    try:
        result = prediction_service.predict_confirmation_probability(
            boarding_station_id=request.boarding_station_id,
            alighting_station_id=request.alighting_station_id,
            travel_date=request.travel_date,
            current_occupancy=request.current_occupancy,
            total_seats=request.total_seats,
            days_until_departure=request.days_until_departure
        )
        
        return PredictionResponse(**result)
        
    except Exception as e:
        logger.error(f"Error in prediction endpoint: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "PREDICTION_ERROR", "message": "Failed to generate prediction"}
        )
