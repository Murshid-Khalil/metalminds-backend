"""
Test script for MetalMinds API
Run this after starting the server to verify all endpoints work correctly
"""
import requests
import json
from typing import Dict, Any

API_BASE = "http://localhost:8000"

def print_response(endpoint: str, response: requests.Response):
    """Pretty print API response"""
    print(f"\n{'='*80}")
    print(f"Endpoint: {endpoint}")
    print(f"Status Code: {response.status_code}")
    print(f"Response:")
    print(json.dumps(response.json(), indent=2))
    print('='*80)

def test_root():
    """Test root endpoint"""
    print("\n🧪 Testing Root Endpoint...")
    response = requests.get(f"{API_BASE}/")
    print_response("GET /", response)
    assert response.status_code == 200, "Root endpoint failed"
    print("✅ Root endpoint test passed")

def test_health():
    """Test health check"""
    print("\n🧪 Testing Health Endpoint...")
    response = requests.get(f"{API_BASE}/health")
    print_response("GET /health", response)
    assert response.status_code == 200, "Health check failed"
    print("✅ Health check test passed")

def test_module1():
    """Test Module 1 endpoints"""
    print("\n🧪 Testing Module 1: Predictive Maintenance...")
    
    # Test maintenance prediction
    maintenance_data = {
        "temperature": 85.5,
        "vibration": 4.2,
        "pressure": 150,
        "runtime_hours": 5200,
        "load_factor": 0.75
    }
    
    response = requests.post(
        f"{API_BASE}/api/v1/module1/predict/maintenance",
        json=maintenance_data
    )
    print_response("POST /api/v1/module1/predict/maintenance", response)
    assert response.status_code == 200, "Maintenance prediction failed"
    
    result = response.json()
    assert "failure_probability" in result
    assert "remaining_useful_life" in result
    assert "risk_level" in result
    print("✅ Maintenance prediction test passed")
    
    # Test microstructure analysis
    microstructure_data = {
        "grain_size": 25.5,
        "phase_fraction": 65.0,
        "hardness": 280,
        "treatment_temp": 850,
        "cooling_rate": 15.0
    }
    
    response = requests.post(
        f"{API_BASE}/api/v1/module1/analyze/microstructure",
        json=microstructure_data
    )
    print_response("POST /api/v1/module1/analyze/microstructure", response)
    assert response.status_code == 200, "Microstructure analysis failed"
    
    result = response.json()
    assert "microstructure_type" in result
    assert "quality_score" in result
    print("✅ Microstructure analysis test passed")

def test_module2():
    """Test Module 2 endpoints"""
    print("\n🧪 Testing Module 2: Alloy Analytics...")
    
    # Test alloy prediction
    alloy_data = {
        "wt_C": 0.18,
        "wt_Mn": 0.95,
        "wt_Si": 0.25,
        "wt_Cr": 0.60,
        "wt_Ni": 0.35,
        "wt_Mo": 0.08,
        "wt_V": 0.04,
        "process_temp_c": 910,
        "rolling_reduction_pct": 30,
        "cooling_rate": 15
    }
    
    response = requests.post(
        f"{API_BASE}/api/v1/module2/predict/alloy",
        json=alloy_data
    )
    print_response("POST /api/v1/module2/predict/alloy", response)
    assert response.status_code == 200, "Alloy prediction failed"
    
    result = response.json()
    assert "quality_grade" in result
    assert "defect_probability" in result
    assert "cluster_assignment" in result
    assert "top_risk_features" in result
    assert "engineered_features" in result
    assert result["quality_grade"] in ["Premium", "Standard", "Substandard"]
    print("✅ Alloy prediction test passed")
    
    # Test composition limits
    response = requests.get(f"{API_BASE}/api/v1/module2/composition/limits")
    print_response("GET /api/v1/module2/composition/limits", response)
    assert response.status_code == 200, "Composition limits failed"
    print("✅ Composition limits test passed")

def test_module3():
    """Test Module 3 endpoints"""
    print("\n🧪 Testing Module 3: Failure Analytics...")
    
    # Test failure prediction
    mechanical_data = {
        "yield_strength": 450,
        "UTS": 650,
        "elongation": 18,
        "hardness": 220,
        "strain_rate": 0.01,
        "test_temperature": 25
    }
    
    response = requests.post(
        f"{API_BASE}/api/v1/module3/predict/failure",
        json=mechanical_data
    )
    print_response("POST /api/v1/module3/predict/failure", response)
    assert response.status_code == 200, "Failure prediction failed"
    
    result = response.json()
    assert "predicted_failure_mode" in result
    assert "ductility_index" in result
    assert "brittleness_index" in result
    assert "toughness_estimate" in result
    assert result["predicted_failure_mode"] in ["ductile", "brittle", "mixed"]
    print("✅ Failure prediction test passed")
    
    # Test stress-strain analysis
    stress_strain_data = {
        "stress_values": [0, 100, 200, 300, 400, 500, 550, 600, 620, 630, 620, 600],
        "strain_values": [0, 0.001, 0.002, 0.003, 0.005, 0.008, 0.012, 0.018, 0.025, 0.035, 0.050, 0.070]
    }
    
    response = requests.post(
        f"{API_BASE}/api/v1/module3/analyze/stress-strain",
        json=stress_strain_data
    )
    print_response("POST /api/v1/module3/analyze/stress-strain", response)
    assert response.status_code == 200, "Stress-strain analysis failed"
    
    result = response.json()
    assert "elastic_modulus" in result
    assert "yield_point" in result
    assert "ultimate_strength" in result
    print("✅ Stress-strain analysis test passed")
    
    # Test standards endpoint
    response = requests.get(f"{API_BASE}/api/v1/module3/standards")
    print_response("GET /api/v1/module3/standards", response)
    assert response.status_code == 200, "Standards endpoint failed"
    print("✅ Standards endpoint test passed")

def test_module4():
    """Test Module 4 endpoints (placeholder)"""
    print("\n🧪 Testing Module 4: Anomaly Detection (Coming Soon)...")
    
    response = requests.get(f"{API_BASE}/api/v1/module4/health")
    print_response("GET /api/v1/module4/health", response)
    assert response.status_code == 200, "Module 4 health check failed"
    
    result = response.json()
    assert result["status"] == "coming_soon"
    print("✅ Module 4 placeholder test passed")

def run_all_tests():
    """Run all API tests"""
    print("\n" + "="*80)
    print("MetalMinds API Test Suite")
    print("="*80)
    
    try:
        # Check if server is running
        print("\n🔍 Checking if server is running...")
        response = requests.get(f"{API_BASE}/", timeout=5)
        print("✅ Server is running")
    except requests.exceptions.ConnectionError:
        print("❌ ERROR: Server is not running!")
        print("Please start the server with: uvicorn app.main:app --reload")
        return
    
    # Run all tests
    tests = [
        ("Root Endpoint", test_root),
        ("Health Check", test_health),
        ("Module 1", test_module1),
        ("Module 2", test_module2),
        ("Module 3", test_module3),
        ("Module 4", test_module4)
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        try:
            test_func()
            passed += 1
        except Exception as e:
            print(f"❌ {test_name} test failed: {str(e)}")
            failed += 1
    
    # Summary
    print("\n" + "="*80)
    print("Test Summary")
    print("="*80)
    print(f"✅ Passed: {passed}/{len(tests)}")
    print(f"❌ Failed: {failed}/{len(tests)}")
    
    if failed == 0:
        print("\n🎉 All tests passed! Your API is working correctly.")
        print("\n📝 Next Steps:")
        print("   1. View API docs at: http://localhost:8000/docs")
        print("   2. Copy BOLT_PROMPT.md to Bolt.new to generate frontend")
        print("   3. Connect frontend to this backend")
        print("   4. Deploy to Vercel")
    else:
        print("\n⚠️ Some tests failed. Please check the error messages above.")
    
    print("="*80 + "\n")

if __name__ == "__main__":
    run_all_tests()
