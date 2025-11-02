#!/usr/bin/env python3
"""
Simple test script for HealthCare AI Application
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test if all modules can be imported"""
    try:
        from ml_model import DiseasePredictor
        from recommendations import HealthRecommendations
        from hospital_finder import HospitalFinder
        # Skip database models for import test since they need Flask app context
        print("All modules imported successfully")
        return True
    except ImportError as e:
        print(f"Import error: {e}")
        return False

def test_ml_model():
    """Test ML model functionality"""
    try:
        from ml_model import DiseasePredictor
        predictor = DiseasePredictor()
        
        # Test prediction
        symptoms = ['headache', 'fever', 'cough']
        result = predictor.predict(symptoms, 6)
        
        print(f"ML Model test passed")
        print(f"   Predicted disease: {result['disease']}")
        print(f"   Confidence: {result['confidence']:.2f}")
        return True
    except Exception as e:
        print(f"ML Model test failed: {e}")
        return False

def test_recommendations():
    """Test recommendations system"""
    try:
        from recommendations import HealthRecommendations
        recommendations = HealthRecommendations()
        
        # Test recommendations
        recs = recommendations.get_recommendations('Common Cold', 5)
        
        print(f"Recommendations test passed")
        print(f"   Diet recommendations: {len(recs.get('diet', []))}")
        print(f"   Exercise recommendations: {len(recs.get('exercise', []))}")
        return True
    except Exception as e:
        print(f"Recommendations test failed: {e}")
        return False

def test_hospital_finder():
    """Test hospital finder"""
    try:
        from hospital_finder import HospitalFinder
        hospital_finder = HospitalFinder()
        
        # Test hospital search (will use sample data if no API key)
        hospitals = hospital_finder.find_nearest_hospitals('New York, NY')
        
        print(f"Hospital finder test passed")
        print(f"   Found {len(hospitals)} hospitals")
        return True
    except Exception as e:
        print(f"Hospital finder test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("Testing HealthCare AI Application")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_ml_model,
        test_recommendations,
        test_hospital_finder
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("All tests passed! The application is ready to run.")
        print("\nTo start the application:")
        print("  python app.py")
        print("\nThen open your browser to: http://localhost:5000")
    else:
        print("Some tests failed. Please check the errors above.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
