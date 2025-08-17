import os
import numpy as np
import pandas as pd
from flask import Flask, request, render_template, jsonify
import joblib
import re
import urllib.parse
from datetime import datetime
from utils import check_website_and_content  # Import your utility function here
import warnings
warnings.filterwarnings('ignore')

# Initialize Flask app
app = Flask(__name__)

# Load the trained model and feature names
try:
    model = joblib.load('phishing_model_realistic.pkl')
    feature_names = joblib.load('feature_names.pkl')
    print("Model and feature names loaded successfully!")
except Exception as e:
    print(f"Error loading model: {e}")
    model = None
    feature_names = None

def extract_url_features(url):
    """Extract features from a URL for prediction"""
    try:
        # Parse the URL
        parsed_url = urllib.parse.urlparse(url)
        domain = parsed_url.netloc.lower()
        path = parsed_url.path

        # Extract features
        features = {}

        # URLLength
        features['URLLength'] = len(url)

        # DomainLength
        features['DomainLength'] = len(domain)

        # IsDomainIP (check if domain is an IP address)
        ip_pattern = r'^(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[1]?[0-9][0-9]?)$'
        features['IsDomainIP'] = 1 if re.match(ip_pattern, domain) else 0

        # URLSimilarityIndex (simplified - based on common domain patterns)
        suspicious_patterns = ['secure', 'account', 'update', 'verify', 'login', 'bank']
        similarity_score = sum(1 for pattern in suspicious_patterns if pattern in url.lower()) / len(suspicious_patterns)
        features['URLSimilarityIndex'] = similarity_score

        # CharContinuationRate (rate of special characters)
        special_chars = sum(1 for c in url if not c.isalnum() and c not in [':', '/', '.', '-', '_'])
        features['CharContinuationRate'] = special_chars / len(url) if len(url) > 0 else 0

        # TLDLegitimateProb (based on common TLDs)
        tld = domain.split('.')[-1] if '.' in domain else ''
        legitimate_tlds = ['com', 'org', 'net', 'edu', 'gov']
        features['TLDLegitimateProb'] = 0.8 if tld in legitimate_tlds else 0.3

        # HasHTTPS
        features['HasHTTPS'] = 1 if parsed_url.scheme == 'https' else 0

        # SubdomainCount
        features['SubdomainCount'] = len(domain.split('.')) - 2 if len(domain.split('.')) > 2 else 0

        # SpecialCharCount
        features['SpecialCharCount'] = sum(1 for c in url if c in ['@', '?', '&', '=', '%', '#'])

        # PathLength
        features['PathLength'] = len(path)

        # NoiseFeature1 and NoiseFeature2 (random features for realistic model)
        features['NoiseFeature1'] = np.random.uniform(0, 1)
        features['NoiseFeature2'] = np.random.normal(0, 1)

        return features

    except Exception as e:
        print(f"Error extracting features: {e}")
        # Return default features if extraction fails
        return {
            'URLLength': 50,
            'DomainLength': 15,
            'IsDomainIP': 0,
            'URLSimilarityIndex': 0.3,
            'CharContinuationRate': 0.2,
            'TLDLegitimateProb': 0.5,
            'HasHTTPS': 0,
            'SubdomainCount': 1,
            'SpecialCharCount': 3,
            'PathLength': 10,
            'NoiseFeature1': 0.5,
            'NoiseFeature2': 0.0
        }


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/predict', methods=['POST'])
def predict():
    if model is None:
        return jsonify({'error': 'Model not loaded'}), 500

    try:
        # Get URL from form
        url = request.form.get('url', '').strip()

        if not url:
            return render_template('result.html',
                                   url=url,
                                   prediction='Error',
                                   confidence=0,
                                   error='Please enter a valid URL')

        # Add protocol if missing
        if not url.startswith(('http://', 'https://')):
            url = 'http://' + url

        # Extract URL features
        features = extract_url_features(url)
        feature_df = pd.DataFrame([features])
        feature_df = feature_df.reindex(columns=feature_names, fill_value=0)

        # Predict
        prediction_prob = model.predict_proba(feature_df)[0]
        prediction = model.predict(feature_df)

        if prediction == 1:
            # Legitimate prediction
            result = "Legitimate"
            confidence = prediction_prob[1] * 100
            risk_level = "Low Risk"

            # Check existence of website for legitimate links only
            existence_status, _ = check_website_and_content(url)
            nonexist_note = ""
            if existence_status != 'exists':
                nonexist_note = "⚠️ Legitimate, BUT site does not exist or cannot be reached. Be cautious."

            return render_template('result.html',
                                   url=url,
                                   prediction=result,
                                   confidence=confidence,
                                   risk_level=risk_level,
                                   features=features,
                                   existence_note=nonexist_note,
                                   timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

        else:
            # Phishing prediction
            result = "Phishing"
            confidence = prediction_prob[0] * 100
            risk_level = "High Risk"

            # Do NOT check existence for phishing
            return render_template('result.html',
                                   url=url,
                                   prediction=result,
                                   confidence=confidence,
                                   risk_level=risk_level,
                                   features=features,
                                   existence_note="",
                                   timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    except Exception as e:
        return render_template('result.html',
                               url=request.form.get('url', ''),
                               prediction='Error',
                               confidence=0,
                               error=f'An error occurred: {str(e)}')


@app.route('/api/predict', methods=['POST'])
def api_predict():
    """API endpoint for programmatic access"""
    if model is None:
        return jsonify({'error': 'Model not loaded'}), 500

    try:
        data = request.get_json()
        url = data.get('url', '').strip()

        if not url:
            return jsonify({'error': 'URL is required'}), 400

        if not url.startswith(('http://', 'https://')):
            url = 'http://' + url

        features = extract_url_features(url)
        feature_df = pd.DataFrame([features])
        feature_df = feature_df.reindex(columns=feature_names, fill_value=0)

        prediction_prob = model.predict_proba(feature_df)[0]
        prediction = model.predict(feature_df)

        result = {
            'url': url,
            'prediction': 'Legitimate' if prediction == 1 else 'Phishing',
            'confidence': float(prediction_prob[int(prediction)]),
            'risk_level': 'Low Risk' if prediction == 1 else 'High Risk',
            'timestamp': datetime.now().isoformat()
        }

        return jsonify(result)

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/about')
def about():
    return render_template('about.html')


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
