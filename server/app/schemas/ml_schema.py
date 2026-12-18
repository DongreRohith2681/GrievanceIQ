from pydantic import BaseModel, Field
from typing import Optional, Any, Dict

class NYCPredictRequest(BaseModel):
    description: str = Field(..., description="Complaint description text for NYC classifier", json_schema_extra={"example": "Pothole on main street causing traffic hazard"})

class NYCPredictResponse(BaseModel):
    predicted_category: str = Field(..., description="Predicted standard complaint category")
    confidence: Optional[float] = Field(None, description="Prediction probability confidence score")

class BMCPredictRequest(BaseModel):
    year: Optional[int] = Field(2024, description="Year of complaint")
    month: Optional[int] = Field(6, description="Month of complaint (1-12)")
    is_monsoon_season: Optional[int] = Field(0, description="1 if monsoon season, 0 otherwise")
    complaint_time_of_day: Optional[str] = Field("Morning", description="Time of day (Morning, Afternoon, Evening, Night)")
    ward_code: Optional[str] = Field("W01", description="Ward code")
    ward_area: Optional[str] = Field("Colaba", description="Ward area name")
    zone: Optional[str] = Field("Zone 1", description="Zone name")
    ward_type: Optional[str] = Field("Urban", description="Ward type (Urban, Suburban, etc.)")
    population_density: Optional[float] = Field(15000.0, description="Population density")
    ward_slum_percentage: Optional[float] = Field(10.0, description="Slum percentage in ward")
    complaint_channel: Optional[str] = Field("Mobile App", description="Channel through which complaint was filed")
    severity: Optional[str] = Field("Medium", description="Complaint severity (Low, Medium, High, Critical)")
    has_photo_evidence: Optional[int] = Field(1, description="1 if photo attached, 0 otherwise")
    has_gps_location: Optional[int] = Field(1, description="1 if GPS provided, 0 otherwise")
    media_attention: Optional[int] = Field(0, description="1 if media attention, 0 otherwise")
    politically_sensitive: Optional[int] = Field(0, description="1 if politically sensitive, 0 otherwise")
    complainant_type: Optional[str] = Field("Citizen", description="Type of complainant")
    property_type: Optional[str] = Field("Residential", description="Property type")
    repeat_complainant: Optional[int] = Field(0, description="1 if repeat complainant, 0 otherwise")
    prior_complaints_count: Optional[int] = Field(0, description="Count of prior complaints")
    contractor_category: Optional[str] = Field("Internal", description="Contractor category")
    infrastructure_age_years: Optional[float] = Field(5.0, description="Infrastructure age in years")
    months_since_last_maintained: Optional[float] = Field(12.0, description="Months since last maintained")

class BMCPredictResponse(BaseModel):
    predicted_category: str = Field(..., description="Predicted standard complaint category")
    confidence: Optional[float] = Field(None, description="Prediction probability confidence score")
