"""
Error Response Schemas

This module contains Pydantic models for error responses.
"""

from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field


class ErrorDetail(BaseModel):
    """Individual error detail"""
    field: str = Field(..., description="Field that caused the error")
    message: str = Field(..., description="Error message for the field")


class ErrorResponse(BaseModel):
    """Standard error response format"""
    code: str = Field(..., description="Error code")
    message: str = Field(..., description="Human-readable error message")
    details: Optional[List[ErrorDetail]] = Field(
        default=None,
        description="Detailed error information"
    )
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="Error timestamp"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "code": "VALIDATION_ERROR",
                "message": "Invalid booking request",
                "details": [
                    {
                        "field": "email",
                        "message": "Invalid email format"
                    },
                    {
                        "field": "travelDate",
                        "message": "Travel date must be in the future"
                    }
                ],
                "timestamp": "2026-01-20T10:30:00Z"
            }
        }
