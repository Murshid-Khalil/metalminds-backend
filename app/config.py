"""
Global configuration for MetalMinds API
"""
from pathlib import Path
from typing import Dict, List
import os

# Base paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"

# Ensure directories exist
DATA_DIR.mkdir(exist_ok=True)
MODELS_DIR.mkdir(exist_ok=True)

# Module-specific directories
MODULE1_DATA = DATA_DIR / "module1"
MODULE2_DATA = DATA_DIR / "module2"
MODULE3_DATA = DATA_DIR / "module3"
MODULE4_DATA = DATA_DIR / "module4"

MODULE1_MODELS = MODELS_DIR / "module1"
MODULE2_MODELS = MODELS_DIR / "module2"
MODULE3_MODELS = MODELS_DIR / "module3"
MODULE4_MODELS = MODELS_DIR / "module4"

for directory in [MODULE1_DATA, MODULE2_DATA, MODULE3_DATA, MODULE4_DATA,
                  MODULE1_MODELS, MODULE2_MODELS, MODULE3_MODELS, MODULE4_MODELS]:
    directory.mkdir(exist_ok=True, parents=True)

# API Configuration
API_VERSION = "2.0.0"
API_TITLE = "MetalMinds API"

# Module 2 Configuration
M2_QUALITY_GRADES = ["Premium", "Standard", "Substandard"]
M2_QUALITY_ORDER = ["Substandard", "Standard", "Premium"]
M2_INDEX_TO_GRADE = {0: "Substandard", 1: "Standard", 2: "Premium"}
M2_GRADE_TO_INDEX = {"Substandard": 0, "Standard": 1, "Premium": 2}

M2_CORE_NUMERIC_FEATURES = [
    "wt_C", "wt_Mn", "wt_Si", "wt_Cr", "wt_Ni", "wt_Mo", "wt_V",
    "process_temp_c", "rolling_reduction_pct", "cooling_rate"
]

M2_ENGINEERED_FEATURES = [
    "mn_c_ratio", "cr_equivalent", "ni_equivalent", "hardenability_index",
    "composition_balance_score", "defect_sensitivity_index",
    "process_severity_index", "alloying_intensity", "carbon_equivalent",
    "temperature_reduction_interaction"
]

M2_ALL_SERVING_FEATURES = M2_CORE_NUMERIC_FEATURES + M2_ENGINEERED_FEATURES + ["any_outlier_flag"]

# Module 3 Configuration
M3_FAILURE_MODES = ["ductile", "brittle", "mixed"]
M3_MECHANICAL_PROPERTIES = [
    "yield_strength", "UTS", "elongation", "hardness",
    "strain_rate", "test_temperature"
]

# Module 4 Configuration (Future)
M4_ANOMALY_THRESHOLD = 0.75
M4_MONITORING_INTERVAL = 1  # seconds

# CORS origins (update for production)
ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:3001",
    "https://metalminds.vercel.app",
]

# Model file patterns
MODEL_FILES = {
    "module2": {
        "kmeans": "m2_kmeans.joblib",
        "classifier": "m2_xgboost_classifier.joblib",
        "regressor": "m2_xgboost_regressor.joblib",
        "scaler": "m2_scaler.pkl",
        "preprocessor": "m2_preprocessor.pkl",
        "metadata": "m2_model_metadata.json"
    },
    "module3": {
        "failure_classifier": "m3_failure_classifier.joblib",
        "uts_regressor": "m3_uts_regressor.joblib",
        "metadata": "m3_model_metadata.json"
    }
}

# Environment variables
ENV = os.getenv("ENVIRONMENT", "development")
DEBUG = ENV == "development"
