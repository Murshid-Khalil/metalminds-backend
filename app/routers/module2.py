"""
Module 2: Alloy Composition & Manufacturing Analytics
API Router - Adapted from existing Module 2 implementation
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
import numpy as np
import json
from pathlib import Path

router = APIRouter()

# Pydantic Models
class AlloyInput(BaseModel):
    """Input for alloy composition analysis"""
    wt_C: float = Field(..., ge=0, le=2.0, description="Carbon weight %")
    wt_Mn: float = Field(..., ge=0, le=5.0, description="Manganese weight %")
    wt_Si: float = Field(..., ge=0, le=3.0, description="Silicon weight %")
    wt_Cr: float = Field(..., ge=0, le=10.0, description="Chromium weight %")
    wt_Ni: float = Field(..., ge=0, le=10.0, description="Nickel weight %")
    wt_Mo: float = Field(..., ge=0, le=2.0, description="Molybdenum weight %")
    wt_V: float = Field(..., ge=0, le=1.0, description="Vanadium weight %")
    process_temp_c: float = Field(..., ge=600, le=1200, description="Process temperature (°C)")
    rolling_reduction_pct: float = Field(..., ge=0, le=80, description="Rolling reduction %")
    cooling_rate: float = Field(..., ge=0, le=100, description="Cooling rate (°C/s)")
    alloy_family: Optional[str] = Field("Steel", description="Alloy family")

class AlloyPrediction(BaseModel):
    """Response for alloy quality prediction"""
    quality_grade: str = Field(..., description="Predicted quality grade")
    grade_probabilities: Dict[str, float] = Field(..., description="Probability for each grade")
    defect_probability: float = Field(..., description="Probability of defects (0-1)")
    cluster_assignment: int = Field(..., description="Cluster ID")
    top_risk_features: List[str] = Field(..., description="Top 3 risk contributing features")
    engineered_features: Dict[str, float] = Field(..., description="Calculated feature values")
    recommendations: List[str] = Field(..., description="Optimization recommendations")

# Feature Engineering Functions
def engineer_alloy_features(data: AlloyInput) -> Dict[str, float]:
    """Calculate engineered features from raw inputs"""
    features = {}
    
    # Compositional ratios
    features['mn_c_ratio'] = data.wt_Mn / (data.wt_C + 0.001)
    features['cr_equivalent'] = data.wt_Cr + data.wt_Mo + 1.5 * data.wt_Si + 0.5 * data.wt_V
    features['ni_equivalent'] = data.wt_Ni + 30 * data.wt_C + 0.5 * data.wt_Mn
    features['carbon_equivalent'] = (data.wt_C + data.wt_Mn/6 + 
                                    (data.wt_Cr + data.wt_Mo + data.wt_V)/5 + 
                                    (data.wt_Ni)/15)
    
    # Hardenability
    features['hardenability_index'] = (
        data.wt_C * 4 + data.wt_Mn * 0.6 + data.wt_Cr * 0.8 + 
        data.wt_Ni * 0.5 + data.wt_Mo * 2.5
    )
    
    # Balance scores
    total_alloying = (data.wt_Cr + data.wt_Ni + data.wt_Mo + data.wt_V + data.wt_Si)
    features['composition_balance_score'] = 1 / (1 + abs(total_alloying - 3.0))
    features['alloying_intensity'] = total_alloying
    
    # Process interactions
    features['temperature_reduction_interaction'] = (
        data.process_temp_c * data.rolling_reduction_pct / 100
    )
    features['process_severity_index'] = (
        (data.process_temp_c / 1000) * (data.rolling_reduction_pct / 50) * 
        (data.cooling_rate / 20)
    )
    
    # Defect sensitivity
    features['defect_sensitivity_index'] = (
        abs(data.wt_C - 0.18) * 2 + abs(data.wt_Mn - 0.95) + 
        abs(data.cooling_rate - 15) / 10
    )
    
    # Outlier flag (simplified)
    features['any_outlier_flag'] = 0
    if (data.wt_C > 1.5 or data.process_temp_c > 1100 or 
        data.cooling_rate > 80 or total_alloying > 15):
        features['any_outlier_flag'] = 1
    
    return features

def predict_quality_grade_simple(data: AlloyInput, features: Dict[str, float]) -> tuple:
    """Simplified quality prediction without ML model"""
    # Quality scoring based on rules
    score = 50  # base score
    
    # Carbon content scoring
    if 0.15 <= data.wt_C <= 0.25:
        score += 15
    elif 0.1 <= data.wt_C <= 0.4:
        score += 10
    else:
        score += 0
    
    # Hardenability scoring
    if 2.0 <= features['hardenability_index'] <= 5.0:
        score += 15
    elif 1.0 <= features['hardenability_index'] <= 6.0:
        score += 10
    else:
        score += 5
    
    # Process parameters
    if 850 <= data.process_temp_c <= 950:
        score += 10
    if 10 <= data.cooling_rate <= 25:
        score += 10
    
    # Defect sensitivity
    if features['defect_sensitivity_index'] < 1.5:
        score += 10
    
    # Determine grade
    if score >= 75:
        grade = "Premium"
        probs = {"Premium": 0.70, "Standard": 0.25, "Substandard": 0.05}
    elif score >= 55:
        grade = "Standard"
        probs = {"Premium": 0.20, "Standard": 0.65, "Substandard": 0.15}
    else:
        grade = "Substandard"
        probs = {"Premium": 0.05, "Standard": 0.25, "Substandard": 0.70}
    
    return grade, probs

def estimate_defect_probability(data: AlloyInput, features: Dict[str, float]) -> float:
    """Estimate defect probability"""
    defect_score = 0.0
    
    # High carbon increases defects
    if data.wt_C > 0.4:
        defect_score += 0.2
    
    # Extreme cooling rates
    if data.cooling_rate > 50 or data.cooling_rate < 5:
        defect_score += 0.15
    
    # Process severity
    if features['process_severity_index'] > 20:
        defect_score += 0.1
    
    # Compositional imbalance
    if features['composition_balance_score'] < 0.5:
        defect_score += 0.15
    
    # Defect sensitivity
    defect_score += features['defect_sensitivity_index'] * 0.1
    
    return min(max(defect_score, 0.0), 1.0)

def assign_cluster_simple(features: Dict[str, float]) -> int:
    """Simple rule-based cluster assignment"""
    hardness_level = features['hardenability_index']
    alloy_intensity = features['alloying_intensity']
    
    if hardness_level > 4 and alloy_intensity > 5:
        return 0  # High-performance cluster
    elif hardness_level > 2.5:
        return 1  # Medium-performance cluster
    else:
        return 2  # Standard cluster

def identify_risk_features(data: AlloyInput, features: Dict[str, float]) -> List[str]:
    """Identify top risk contributing features"""
    risks = {}
    
    # Check deviations from optimal values
    risks['wt_C'] = abs(data.wt_C - 0.18) * 5
    risks['wt_Mn'] = abs(data.wt_Mn - 0.95) * 2
    risks['cooling_rate'] = abs(data.cooling_rate - 15) * 0.5
    risks['process_temp_c'] = abs(data.process_temp_c - 900) / 50
    risks['defect_sensitivity_index'] = features['defect_sensitivity_index']
    risks['process_severity_index'] = features['process_severity_index'] / 10
    
    # Sort and get top 3
    sorted_risks = sorted(risks.items(), key=lambda x: x[1], reverse=True)
    return [feat for feat, _ in sorted_risks[:3]]

def generate_recommendations(data: AlloyInput, grade: str, defect_prob: float) -> List[str]:
    """Generate optimization recommendations"""
    recommendations = []
    
    if defect_prob > 0.5:
        recommendations.append("High defect probability detected. Review composition and process parameters.")
    
    if data.wt_C > 0.3:
        recommendations.append("Consider reducing carbon content to improve ductility and weldability.")
    
    if data.cooling_rate > 40:
        recommendations.append("Very high cooling rate may cause residual stresses. Consider controlled cooling.")
    elif data.cooling_rate < 8:
        recommendations.append("Low cooling rate may result in coarse microstructure. Increase cooling rate.")
    
    if data.process_temp_c > 1000:
        recommendations.append("High processing temperature may lead to grain growth. Optimize temperature.")
    
    if grade == "Substandard":
        recommendations.append("Quality grade is substandard. Review entire manufacturing process.")
    
    if not recommendations:
        recommendations.append("Process parameters appear optimal. Continue current practices.")
    
    return recommendations

# Endpoints
@router.get("/health")
def module2_health():
    """Health check for Module 2"""
    return {
        "status": "operational",
        "module": "Module 2: Alloy Composition & Manufacturing Analytics",
        "models_loaded": False,
        "message": "Using rule-based prediction system"
    }

@router.post("/predict/alloy", response_model=AlloyPrediction)
def predict_alloy_quality(data: AlloyInput):
    """
    Predict alloy quality grade and defect probability
    
    This endpoint analyzes alloy composition and manufacturing parameters to predict:
    - Quality grade (Premium, Standard, Substandard)
    - Defect probability
    - Cluster assignment
    - Risk factors
    - Optimization recommendations
    """
    try:
        # Engineer features
        features = engineer_alloy_features(data)
        
        # Make predictions
        grade, grade_probs = predict_quality_grade_simple(data, features)
        defect_prob = estimate_defect_probability(data, features)
        cluster = assign_cluster_simple(features)
        risk_features = identify_risk_features(data, features)
        recommendations = generate_recommendations(data, grade, defect_prob)
        
        return AlloyPrediction(
            quality_grade=grade,
            grade_probabilities=grade_probs,
            defect_probability=round(defect_prob, 4),
            cluster_assignment=cluster,
            top_risk_features=risk_features,
            engineered_features=features,
            recommendations=recommendations
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

@router.get("/info")
def module2_info():
    """Get information about Module 2 capabilities"""
    return {
        "module": "Module 2: Alloy Composition & Manufacturing Analytics",
        "capabilities": [
            "Alloy quality grade prediction",
            "Defect probability estimation",
            "Cluster assignment",
            "Feature engineering",
            "Risk factor identification",
            "Process optimization recommendations"
        ],
        "quality_grades": ["Premium", "Standard", "Substandard"],
        "input_features": [
            "Composition: C, Mn, Si, Cr, Ni, Mo, V",
            "Process: Temperature, Rolling reduction, Cooling rate"
        ],
        "engineered_features": [
            "Hardenability index",
            "Carbon equivalent",
            "Defect sensitivity",
            "Process severity"
        ],
        "status": "operational"
    }

@router.get("/composition/limits")
def get_composition_limits():
    """Get valid composition ranges for each element"""
    return {
        "elements": {
            "C": {"min": 0.0, "max": 2.0, "optimal": 0.18, "unit": "wt%"},
            "Mn": {"min": 0.0, "max": 5.0, "optimal": 0.95, "unit": "wt%"},
            "Si": {"min": 0.0, "max": 3.0, "optimal": 0.25, "unit": "wt%"},
            "Cr": {"min": 0.0, "max": 10.0, "optimal": 0.60, "unit": "wt%"},
            "Ni": {"min": 0.0, "max": 10.0, "optimal": 0.35, "unit": "wt%"},
            "Mo": {"min": 0.0, "max": 2.0, "optimal": 0.08, "unit": "wt%"},
            "V": {"min": 0.0, "max": 1.0, "optimal": 0.04, "unit": "wt%"}
        },
        "process_parameters": {
            "process_temp_c": {"min": 600, "max": 1200, "optimal": 900, "unit": "°C"},
            "rolling_reduction_pct": {"min": 0, "max": 80, "optimal": 30, "unit": "%"},
            "cooling_rate": {"min": 0, "max": 100, "optimal": 15, "unit": "°C/s"}
        }
    }
