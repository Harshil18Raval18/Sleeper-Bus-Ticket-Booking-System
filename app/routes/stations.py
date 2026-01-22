"""
Station API Routes
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.station_service import StationService
from typing import List, Optional
from pydantic import BaseModel
from datetime import time


router = APIRouter(prefix="/api/stations", tags=["stations"])


# Response models
class StationResponse(BaseModel):
    station_id: str
    name: str
    sequence_number: int
    distance_from_start: int
    estimated_arrival_time: str
    
    class Config:
        from_attributes = True


class StationValidationResponse(BaseModel):
    valid: bool
    distance: int
    error: Optional[str] = None
    from_station: Optional[str] = None
    to_station: Optional[str] = None


@router.get("", response_model=List[StationResponse])
def get_stations(db: Session = Depends(get_db)):
    """
    Get all stations on the route in sequential order
    """
    stations = StationService.get_all_stations(db)
    
    return [
        {
            "station_id": str(station.station_id),
            "name": station.name,
            "sequence_number": station.sequence_number,
            "distance_from_start": station.distance_from_start,
            "estimated_arrival_time": station.estimated_arrival_time.strftime("%H:%M")
        }
        for station in stations
    ]


@router.get("/validate", response_model=StationValidationResponse)
def validate_station_pair(
    from_id: str = Query(..., alias="from", description="Boarding station ID"),
    to_id: str = Query(..., alias="to", description="Alighting station ID"),
    db: Session = Depends(get_db)
):
    """
    Validate a station pair for booking
    """
    result = StationService.validate_station_pair(db, from_id, to_id)
    return result
