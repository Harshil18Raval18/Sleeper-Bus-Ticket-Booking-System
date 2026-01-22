"""
Station Service
Handles station-related business logic
"""
from sqlalchemy.orm import Session
from app.models import Station
from typing import List, Dict, Optional
from fastapi import HTTPException


class StationService:
    """Service for station operations"""
    
    @staticmethod
    def get_all_stations(db: Session) -> List[Station]:
        """
        Get all stations ordered by sequence number
        """
        return db.query(Station).order_by(Station.sequence_number).all()
    
    @staticmethod
    def validate_station_pair(db: Session, from_station_id: str, to_station_id: str) -> Dict:
        """
        Validate that a station pair is valid for booking
        Returns: {valid: bool, distance: int, error: str}
        """
        # Get stations
        from_station = db.query(Station).filter(Station.station_id == from_station_id).first()
        to_station = db.query(Station).filter(Station.station_id == to_station_id).first()
        
        # Check if stations exist
        if not from_station:
            return {"valid": False, "distance": 0, "error": "Boarding station not found"}
        
        if not to_station:
            return {"valid": False, "distance": 0, "error": "Alighting station not found"}
        
        # Check if alighting comes after boarding
        if to_station.sequence_number <= from_station.sequence_number:
            return {
                "valid": False,
                "distance": 0,
                "error": "Alighting station must come after boarding station"
            }
        
        # Calculate distance
        distance = to_station.distance_from_start - from_station.distance_from_start
        
        return {
            "valid": True,
            "distance": distance,
            "error": None,
            "from_station": from_station.name,
            "to_station": to_station.name
        }
    
    @staticmethod
    def get_station_by_id(db: Session, station_id: str) -> Optional[Station]:
        """Get a station by ID"""
        return db.query(Station).filter(Station.station_id == station_id).first()
