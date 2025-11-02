#!/usr/bin/env python3
"""
Startup script for HealthCare AI Application
"""

import os
import sys
import subprocess

def check_dependencies():
    """Check if required packages are installed"""
    required_packages = [
        'flask', 'pandas', 'numpy', 'scikit-learn', 
        'plotly', 'requests', 'python-dotenv'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\nTo install missing packages, run:")
        print("   pip install -r requirements.txt")
        return False
    
    print("✅ All required packages are installed")
    return True

def create_directories():
    """Create necessary directories"""
    directories = ['models', 'static/css', 'static/js', 'static/images', 'templates']
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"📁 Created directory: {directory}")

def main():
    """Main startup function"""
    print("🏥 HealthCare AI - Disease Prediction System")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        return 1
    
    # Create directories
    create_directories()
    
    print("\n🚀 Starting HealthCare AI Application...")
    print("📱 Main Interface: http://localhost:5000")
    print("📊 Dashboard: http://localhost:5000/dashboard")
    print("\n💡 Tips:")
    print("   - Enter symptoms like: headache, fever, cough")
    print("   - Set severity level (0-10) for better predictions")
    print("   - Use the dashboard to track your health over time")
    print("\n⚠️  Disclaimer: This tool is for informational purposes only.")
    print("   Always consult healthcare professionals for medical advice.")
    print("\n" + "=" * 50)
    
    # Start the Flask application
    try:
        from app import app
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"\n❌ Error starting application: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
