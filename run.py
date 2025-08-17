#!/usr/bin/env python3
"""
Phishing URL Detector - Startup Script
"""
import os
import sys
from app import app

def main():
    """Main function to run the Flask application"""
    print("=" * 60)
    print("🛡️  Phishing URL Detector Starting...")
    print("=" * 60)
    
    # Check if model files exist
    model_files = [
        'phishing_model_realistic.pkl',
        'feature_names.pkl'
    ]
    
    missing_files = []
    for file in model_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print("❌ Error: Missing required model files:")
        for file in missing_files:
            print(f"   - {file}")
        print()
        print("Please ensure all model files are in the same directory as this script.")
        sys.exit(1)
    
    print("✅ All model files found")
    print("🚀 Starting Flask application...")
    print()
    print("📊 Model Accuracy: 95.31%")
    print("🔗 Local URL: http://localhost:5000")
    print("🌐 Network URL: http://0.0.0.0:5000")
    print()
    print("Press Ctrl+C to stop the server")
    print("=" * 60)
    
    try:
        app.run(
            host=os.environ.get('HOST', '0.0.0.0'),
            port=int(os.environ.get('PORT', 5000)),
            debug=os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
        )
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
