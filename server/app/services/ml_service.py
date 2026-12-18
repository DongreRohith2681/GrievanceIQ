from pathlib import Path
import logging
import joblib
from typing import Any, Dict, Optional
import pandas as pd

logger = logging.getLogger(__name__)

class MLService:
    def __init__(self):
        self.nyc_model_path = Path(__file__).parents[1] / "ml/models/nyc_text_classifier.joblib"
        self.bmc_model_path = Path(__file__).parents[1] / "ml/models/bmc_structured_classifier.joblib"
        
        self.nyc_artifact: Optional[Dict[str, Any]] = None
        self.bmc_artifact: Optional[Dict[str, Any]] = None
        self.nyc_loaded = False
        self.bmc_loaded = False

    def load_models(self) -> None:
        """Load both ML model artifacts once into memory."""
        # Load NYC model
        try:
            if self.nyc_model_path.exists():
                self.nyc_artifact = joblib.load(self.nyc_model_path)
                self.nyc_loaded = True
                logger.info(f"Successfully loaded NYC model artifact from {self.nyc_model_path}")
            else:
                logger.warning(f"NYC model artifact not found at {self.nyc_model_path}")
        except Exception as e:
            logger.error(f"Failed to load NYC model artifact: {e}")
            self.nyc_artifact = None
            self.nyc_loaded = False

        # Load BMC model
        try:
            if self.bmc_model_path.exists():
                self.bmc_artifact = joblib.load(self.bmc_model_path)
                self.bmc_loaded = True
                logger.info(f"Successfully loaded BMC model artifact from {self.bmc_model_path}")
            else:
                logger.warning(f"BMC model artifact not found at {self.bmc_model_path}")
        except Exception as e:
            logger.error(f"Failed to load BMC model artifact: {e}")
            self.bmc_artifact = None
            self.bmc_loaded = False

    def predict_nyc(self, description: str) -> Dict[str, Any]:
        if not self.nyc_loaded or not self.nyc_artifact:
            raise RuntimeError("NYC model service is unavailable or artifact not loaded.")
        
        try:
            vectorizer = self.nyc_artifact["vectorizer"]
            model = self.nyc_artifact["model"]
            
            # Preprocess text exactly as during training:
            # fillna("").astype(str).str.lower().str.replace(r"\s+", " ", regex=True).str.strip()
            cleaned_text = str(description or "").lower()
            import re
            cleaned_text = re.sub(r"\s+", " ", cleaned_text).strip()
            
            X = vectorizer.transform([cleaned_text])
            prediction = model.predict(X)[0]
            
            confidence = None
            if hasattr(model, "predict_proba"):
                probas = model.predict_proba(X)[0]
                confidence = float(max(probas))
                
            return {
                "predicted_category": str(prediction),
                "confidence": confidence
            }
        except Exception as e:
            logger.error(f"Error during NYC prediction: {e}")
            raise ValueError(f"NYC prediction failed: {str(e)}")

    def predict_bmc(self, features_dict: Dict[str, Any]) -> Dict[str, Any]:
        if not self.bmc_loaded or not self.bmc_artifact:
            raise RuntimeError("BMC model service is unavailable or artifact not loaded.")
        
        try:
            pipeline = self.bmc_artifact["pipeline"]
            expected_features = self.bmc_artifact["features"]
            
            # Build DataFrame from incoming features
            df = pd.DataFrame([features_dict])
            
            # Ensure all expected columns are present (fill missing with None/NaN)
            for col in expected_features:
                if col not in df.columns:
                    df[col] = None
                    
            # Reorder columns to match training feature list exactly
            df = df[expected_features]
            
            prediction = pipeline.predict(df)[0]
            
            confidence = None
            if hasattr(pipeline, "predict_proba"):
                probas = pipeline.predict_proba(df)[0]
                confidence = float(max(probas))
                
            return {
                "predicted_category": str(prediction),
                "confidence": confidence
            }
        except Exception as e:
            logger.error(f"Error during BMC prediction: {e}")
            raise ValueError(f"BMC prediction failed: {str(e)}")

# Singleton instance
ml_service = MLService()
