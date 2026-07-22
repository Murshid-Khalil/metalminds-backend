"""
Module 3: Destructive Testing & Failure Analytics
API Router
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
import numpy as np

router = APIRouter()

# Pydantic Models
class MechanicalTestInput(BaseModel):
    """Input for mechanical testing and failure prediction"""
    yield_strength: float = Field(..., ge=100, le=2000, description="Yield strength (MPa)")
    UTS: float = Field(..., ge=200, le=3000, description="Ultimate tensile strength (MPa)")
    elongation: float = Field(..., ge=0, le=100, description="Elongation at break (%)")
    hardness: float = Field(..., ge=50, le=1000, description="Hardness (HV)")
    strain_rate: float = Field(0.01, ge=0.0001, le=1.0, description="Strain rate (1/s)")
    test_temperature: float = Field(25.0, ge=-50, le=600, description="Test temperature (°C)")
    cross_section_area: Optional[float] = Field(100.0, description="Cross-section area (mm²)")
    sample_geometry: Optional[str] = Field("round", description="Sample geometry type")

class FailurePrediction(BaseModel):
    """Response for failure mode prediction"""
    predicted_failure_mode: str = Field(..., description="Predicted failure mode")
    failure_probabilities: Dict[str, float] = Field(..., description="Probability for each failure mode")
    ductility_index: float = Field(..., description="Ductility index (0-1)")
    brittleness_index: float = Field(..., description="Brittleness index (0-1)")
    toughness_estimate: float = Field(..., description="Estimated toughness (J/cm²)")
    confidence: float = Field(..., description="Prediction confidence (0-1)")
    risk_factors: List[str] = Field(..., description="Identified risk factors")
    recommendations: List[str] = Field(..., description="Testing and usage recommendations")

class FractureAnalysisInput(BaseModel):
    """Input for fracture surface analysis"""
    dimple_density: Optional[float] = Field(None, description="Dimple density (per mm²)")
    cleavage_facets: Optional[int] = Field(None, description="Number of cleavage facets")
    crack_length: Optional[float] = Field(None, description="Crack length (mm)")
    fracture_surface_roughness: Optional[float] = Field(None, description="Surface roughness (μm)")

class StressStrainInput(BaseModel):
    """Input for stress-strain curve analysis"""
    stress_values: List[float] = Field(..., description="Stress values (MPa)")
    strain_values: List[float] = Field(..., description="Strain values (dimensionless)")

class StressStrainAnalysis(BaseModel):
    """Response for stress-strain analysis"""
    elastic_modulus: float = Field(..., description="Young's modulus (GPa)")
    yield_point: float = Field(..., description="Yield point (MPa)")
    ultimate_strength: float = Field(..., description="Ultimate strength (MPa)")
    toughness: float = Field(..., description="Toughness (MJ/m³)")
    necking_strain: Optional[float] = Field(None, description="Strain at necking")
    work_hardening_exponent: float = Field(..., description="Work hardening exponent n")

# Helper Functions
def calculate_ductility_index(elongation: float, UTS: float, yield_strength: float) -> float:
    """Calculate ductility index"""
    strain_hardening_ratio = UTS / yield_strength
    return min((elongation / 100) * (strain_hardening_ratio / 1.5), 1.0)

def calculate_brittleness_index(hardness: float, elongation: float, UTS: float) -> float:
    """Calculate brittleness index"""
    hardness_factor = min(hardness / 500, 1.0)
    ductility_factor = max(0, 1 - elongation / 50)
    strength_factor = min(UTS / 1500, 1.0)
    return (hardness_factor * 0.4 + ductility_factor * 0.4 + strength_factor * 0.2)

def predict_failure_mode(test_data: MechanicalTestInput) -> tuple:
    """Predict failure mode based on mechanical properties"""
    ductility_idx = calculate_ductility_index(
        test_data.elongation, test_data.UTS, test_data.yield_strength
    )
    brittleness_idx = calculate_brittleness_index(
        test_data.hardness, test_data.elongation, test_data.UTS
    )
    
    # Temperature effects
    temp_factor = 1.0
    if test_data.test_temperature < 0:
        temp_factor = 1.3  # Low temp increases brittleness
    elif test_data.test_temperature > 300:
        temp_factor = 0.7  # High temp increases ductility
    
    brittleness_idx *= temp_factor
    ductility_idx /= temp_factor
    
    # Determine failure mode
    if brittleness_idx > 0.6:
        mode = "brittle"
        probs = {
            "brittle": 0.70,
            "mixed": 0.25,
            "ductile": 0.05
        }
    elif ductility_idx > 0.6:
        mode = "ductile"
        probs = {
            "ductile": 0.75,
            "mixed": 0.20,
            "brittle": 0.05
        }
    else:
        mode = "mixed"
        probs = {
            "mixed": 0.60,
            "ductile": 0.25,
            "brittle": 0.15
        }
    
    return mode, probs, ductility_idx, brittleness_idx

def estimate_toughness(UTS: float, elongation: float, yield_strength: float) -> float:
    """Estimate fracture toughness"""
    # Simplified toughness estimation (J/cm²)
    toughness = (UTS + yield_strength) / 2 * (elongation / 100) * 0.5
    return round(toughness, 2)

def identify_risk_factors(test_data: MechanicalTestInput, failure_mode: str) -> List[str]:
    """Identify risk factors based on test data"""
    risks = []
    
    if test_data.elongation < 5:
        risks.append("Very low elongation - high brittleness risk")
    
    if test_data.hardness > 600:
        risks.append("Extremely high hardness - brittle failure risk")
    
    if test_data.test_temperature < -20:
        risks.append("Low temperature testing - increased brittleness")
    
    if test_data.strain_rate > 0.1:
        risks.append("High strain rate - potential for premature failure")
    
    if test_data.UTS / test_data.yield_strength < 1.1:
        risks.append("Low strain hardening capacity")
    
    if failure_mode == "brittle":
        risks.append("Brittle failure mode - catastrophic fracture risk")
    
    if not risks:
        risks.append("No significant risk factors identified")
    
    return risks

def generate_failure_recommendations(
    test_data: MechanicalTestInput,
    failure_mode: str,
    ductility_idx: float
) -> List[str]:
    """Generate recommendations based on failure analysis"""
    recommendations = []
    
    if failure_mode == "brittle":
        recommendations.append("Not recommended for applications with impact loading")
        recommendations.append("Consider post-fracture analysis to identify crack initiation sites")
        recommendations.append("Tempering treatment may improve ductility")
    elif failure_mode == "ductile":
        recommendations.append("Suitable for applications requiring high energy absorption")
        recommendations.append("Monitor for necking in tensile applications")
    else:
        recommendations.append("Mixed mode indicates transition region - careful load analysis required")
    
    if test_data.elongation < 10:
        recommendations.append("Low elongation: Consider annealing to improve ductility")
    
    if test_data.hardness > 500:
        recommendations.append("High hardness may be reduced through tempering")
    
    if ductility_idx < 0.3:
        recommendations.append("Low ductility index: Avoid shock loading applications")
    
    return recommendations

# Endpoints
@router.get("/health")
def module3_health():
    """Health check for Module 3"""
    return {
        "status": "operational",
        "module": "Module 3: Destructive Testing & Failure Analytics",
        "models_loaded": False,
        "message": "Ready for failure analysis"
    }

@router.post("/predict/failure", response_model=FailurePrediction)
def predict_failure_mode_endpoint(data: MechanicalTestInput):
    """
    Predict failure mode from mechanical test data
    
    This endpoint analyzes destructive test results to predict:
    - Failure mode (ductile, brittle, mixed)
    - Ductility and brittleness indices
    - Fracture toughness estimate
    - Risk factors
    - Usage recommendations
    """
    try:
        # Predict failure mode
        mode, probs, ductility, brittleness = predict_failure_mode(data)
        
        # Calculate toughness
        toughness = estimate_toughness(data.UTS, data.elongation, data.yield_strength)
        
        # Identify risks and generate recommendations
        risks = identify_risk_factors(data, mode)
        recommendations = generate_failure_recommendations(data, mode, ductility)
        
        # Calculate confidence based on data quality
        confidence = 0.85
        if data.elongation < 2 or data.elongation > 60:
            confidence -= 0.1
        if data.test_temperature < -40 or data.test_temperature > 500:
            confidence -= 0.1
        
        return FailurePrediction(
            predicted_failure_mode=mode,
            failure_probabilities=probs,
            ductility_index=round(ductility, 3),
            brittleness_index=round(brittleness, 3),
            toughness_estimate=toughness,
            confidence=max(confidence, 0.5),
            risk_factors=risks,
            recommendations=recommendations
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failure prediction failed: {str(e)}")

@router.post("/analyze/stress-strain", response_model=StressStrainAnalysis)
def analyze_stress_strain(data: StressStrainInput):
    """
    Analyze stress-strain curve
    
    Calculates mechanical properties from stress-strain data:
    - Elastic modulus
    - Yield point
    - Ultimate strength
    - Toughness
    - Work hardening exponent
    """
    try:
        if len(data.stress_values) != len(data.strain_values):
            raise ValueError("Stress and strain arrays must have same length")
        
        if len(data.stress_values) < 10:
            raise ValueError("Need at least 10 data points for analysis")
        
        stress = np.array(data.stress_values)
        strain = np.array(data.strain_values)
        
        # Elastic modulus (from initial linear region)
        elastic_region = strain < 0.002
        if np.sum(elastic_region) >= 2:
            elastic_modulus = np.polyfit(
                strain[elastic_region], stress[elastic_region], 1
            )[0] / 1000  # Convert to GPa
        else:
            elastic_modulus = (stress[1] - stress[0]) / (strain[1] - strain[0]) / 1000
        
        # Yield point (0.2% offset method)
        yield_point = float(np.max(stress[strain <= 0.002])) if np.any(strain <= 0.002) else stress[0]
        
        # Ultimate strength
        ultimate_strength = float(np.max(stress))
        uts_index = np.argmax(stress)
        
        # Toughness (area under curve)
        _trapz = getattr(np, "trapezoid", None) or np.trapz
        toughness = float(_trapz(stress, strain))
        
        # Necking strain
        necking_strain = float(strain[uts_index]) if uts_index < len(strain) else None
        
        # Work hardening exponent (Hollomon equation: σ = K * ε^n)
        plastic_region = (strain > 0.002) & (strain < strain[uts_index])
        if np.sum(plastic_region) >= 3:
            log_stress = np.log(stress[plastic_region])
            log_strain = np.log(strain[plastic_region])
            n_exponent = np.polyfit(log_strain, log_stress, 1)[0]
        else:
            n_exponent = 0.2  # typical value
        
        return StressStrainAnalysis(
            elastic_modulus=round(float(elastic_modulus), 2),
            yield_point=round(yield_point, 2),
            ultimate_strength=round(ultimate_strength, 2),
            toughness=round(toughness, 2),
            necking_strain=round(necking_strain, 4) if necking_strain else None,
            work_hardening_exponent=round(float(n_exponent), 3)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Stress-strain analysis failed: {str(e)}")

@router.get("/info")
def module3_info():
    """Get information about Module 3 capabilities"""
    return {
        "module": "Module 3: Destructive Testing & Failure Analytics",
        "capabilities": [
            "Failure mode prediction (ductile/brittle/mixed)",
            "Ductility and brittleness assessment",
            "Fracture toughness estimation",
            "Stress-strain curve analysis",
            "Risk factor identification",
            "Testing recommendations"
        ],
        "failure_modes": ["ductile", "brittle", "mixed"],
        "analysis_types": [
            "Tensile testing",
            "Hardness testing",
            "Impact testing",
            "Fracture mechanics"
        ],
        "status": "operational"
    }

@router.get("/standards")
def get_testing_standards():
    """Get common testing standards reference"""
    return {
        "tensile_testing": {
            "ASTM_E8": "Standard Test Methods for Tension Testing of Metallic Materials",
            "ISO_6892": "Metallic materials - Tensile testing",
            "temperature_range": "-196°C to 1200°C"
        },
        "hardness_testing": {
            "ASTM_E18": "Rockwell Hardness Testing",
            "ASTM_E92": "Vickers Hardness Testing",
            "ISO_6507": "Vickers hardness test"
        },
        "impact_testing": {
            "ASTM_E23": "Charpy Impact Testing",
            "ISO_148": "Charpy impact test"
        },
        "typical_values": {
            "mild_steel": {
                "yield_strength": "250-400 MPa",
                "UTS": "400-550 MPa",
                "elongation": "15-25%",
                "failure_mode": "ductile"
            },
            "high_strength_steel": {
                "yield_strength": "700-1200 MPa",
                "UTS": "800-1400 MPa",
                "elongation": "5-15%",
                "failure_mode": "mixed"
            },
            "cast_iron": {
                "yield_strength": "200-300 MPa",
                "UTS": "300-450 MPa",
                "elongation": "0-2%",
                "failure_mode": "brittle"
            }
        }
    }
