from fastapi import APIRouter, HTTPException, status
from app.schemas.ml_schema import (
    NYCPredictRequest,
    NYCPredictResponse,
    BMCPredictRequest,
    BMCPredictResponse
)
from app.services.ml_service import ml_service

router = APIRouter(prefix="/ml", tags=["Machine Learning Predictions"])

@router.post("/predict/nyc", response_model=NYCPredictResponse, status_code=status.HTTP_200_OK)
def predict_nyc(payload: NYCPredictRequest):
    """
    Predict standardized category for a complaint description using the NYC text classifier model.
    """
    if not ml_service.nyc_loaded:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="NYC model service is currently unavailable or artifacts are missing."
        )
    
    try:
        result = ml_service.predict_nyc(payload.description)
        return NYCPredictResponse(
            predicted_category=result["predicted_category"],
            confidence=result["confidence"]
        )
    except ValueError as ve:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(ve)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred during NYC prediction: {str(e)}"
        )

@router.post("/predict/bmc", response_model=BMCPredictResponse, status_code=status.HTTP_200_OK)
def predict_bmc(payload: BMCPredictRequest):
    """
    Predict standardized category for structured civic data using the BMC structured classifier model.
    """
    if not ml_service.bmc_loaded:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="BMC model service is currently unavailable or artifacts are missing."
        )
    
    try:
        features_dict = payload.model_dump()
        result = ml_service.predict_bmc(features_dict)
        return BMCPredictResponse(
            predicted_category=result["predicted_category"],
            confidence=result["confidence"]
        )
    except ValueError as ve:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(ve)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred during BMC prediction: {str(e)}"
        )
