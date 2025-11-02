from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
import pandas as pd
import numpy as np
import pickle
import os
from datetime import datetime, timedelta
import json
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///healthcare.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db = SQLAlchemy(app)
CORS(app)

# Import models and ML components
from models import init_db, get_models

# Initialize database for models
init_db(db)
User, SymptomLog, DiseasePrediction = get_models()

# Initialize ML components
from ml_model import DiseasePredictor
from recommendations import HealthRecommendations
from hospital_finder import HospitalFinder

predictor = DiseasePredictor()
recommendations = HealthRecommendations()
hospital_finder = HospitalFinder()

@app.route('/api/predictions/latest/<user_id>', methods=['GET'])
def latest_prediction(user_id):
    """Return the latest prediction and associated context for a user"""
    try:
        pred = DiseasePrediction.query.filter_by(user_id=user_id).order_by(DiseasePrediction.date.desc()).first()
        if not pred:
            return jsonify({'latest': None})

        # Build response
        latest = {
            'disease': pred.predicted_disease,
            'confidence': pred.confidence,
            'severity': pred.severity,
            'symptoms': json.loads(pred.symptoms),
            'description': predictor.get_disease_description(pred.predicted_disease),
            'date': pred.date.isoformat()
        }
        return jsonify({'latest': latest})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/symptom-options', methods=['GET'])
def get_symptom_options():
    """Return list of supported symptom options for autocomplete"""
    try:
        raw = getattr(predictor, 'symptom_list', []) or []
        # Convert to human-friendly labels
        options = [s.replace('_', ' ').title() for s in raw]
        return jsonify({ 'symptoms': options })
    except Exception as e:
        return jsonify({ 'symptoms': [] , 'error': str(e)}), 500

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    """Symptom tracking dashboard"""
    return render_template('dashboard.html')

@app.route('/api/predict', methods=['POST'])
def predict_disease():
    """Predict disease based on symptoms"""
    try:
        data = request.get_json()
        symptoms = data.get('symptoms', [])
        severity = data.get('severity', 5)
        
        if not symptoms:
            return jsonify({'error': 'No symptoms provided'}), 400
        
        # Get prediction
        prediction = predictor.predict(symptoms, severity)
        
        # Get recommendations
        health_recommendations = recommendations.get_recommendations(
            prediction['disease'], severity
        )
        
        # Check if hospital recommendation is needed
        hospital_info = None
        if severity >= 8:
            hospital_info = hospital_finder.find_nearest_hospitals(
                data.get('location', 'New York, NY')
            )
        
        response = {
            'prediction': prediction,
            'recommendations': health_recommendations,
            'hospital_info': hospital_info,
            'timestamp': datetime.now().isoformat()
        }
        
        # Save prediction and log symptoms to database for dashboard
        if data.get('user_id'):
            save_prediction(data['user_id'], symptoms, severity, prediction)
            try:
                # Create a daily symptom log so dashboard reflects immediately
                existing = SymptomLog.query.filter_by(
                    user_id=data['user_id'],
                    date=datetime.now().date()
                ).first()
                if not existing:
                    log = SymptomLog(
                        user_id=data['user_id'],
                        symptoms=json.dumps(symptoms),
                        severity=severity,
                        notes=f"Auto-log from prediction: {prediction['disease']}",
                        date=datetime.now().date()
                    )
                    db.session.add(log)
                    db.session.commit()
            except Exception as e:
                # Non-fatal: continue even if logging fails
                print(f"Warning: failed to auto-log symptoms: {e}")
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/symptoms', methods=['POST'])
def log_symptoms():
    """Log daily symptoms for tracking"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        symptoms = data.get('symptoms', [])
        severity = data.get('severity', 5)
        notes = data.get('notes', '')
        
        if not user_id:
            return jsonify({'error': 'User ID required'}), 400
        
        # Save symptom log
        symptom_log = SymptomLog(
            user_id=user_id,
            symptoms=json.dumps(symptoms),
            severity=severity,
            notes=notes,
            date=datetime.now().date()
        )
        
        db.session.add(symptom_log)
        db.session.commit()
        
        return jsonify({'message': 'Symptoms logged successfully'})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/symptoms/<user_id>')
def get_symptom_history(user_id):
    """Get symptom history for dashboard"""
    try:
        # Get last 30 days of data
        start_date = datetime.now().date() - timedelta(days=30)
        
        logs = SymptomLog.query.filter(
            SymptomLog.user_id == user_id,
            SymptomLog.date >= start_date
        ).order_by(SymptomLog.date.desc()).all()
        
        history = []
        for log in logs:
            history.append({
                'date': log.date.isoformat(),
                'symptoms': json.loads(log.symptoms),
                'severity': log.severity,
                'notes': log.notes
            })
        
        return jsonify({'history': history})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/symptoms/export/<user_id>')
def export_symptom_data(user_id):
    """Export symptom data as CSV"""
    try:
        logs = SymptomLog.query.filter_by(user_id=user_id).all()
        
        data = []
        for log in logs:
            data.append({
                'Date': log.date.isoformat(),
                'Symptoms': ', '.join(json.loads(log.symptoms)),
                'Severity': log.severity,
                'Notes': log.notes
            })
        
        df = pd.DataFrame(data)
        csv_data = df.to_csv(index=False)
        
        return jsonify({'csv_data': csv_data})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def save_prediction(user_id, symptoms, severity, prediction):
    """Save prediction to database"""
    try:
        pred_record = DiseasePrediction(
            user_id=user_id,
            symptoms=json.dumps(symptoms),
            severity=severity,
            predicted_disease=prediction['disease'],
            confidence=prediction['confidence'],
            date=datetime.now()
        )
        
        db.session.add(pred_record)
        db.session.commit()
    except Exception as e:
        print(f"Error saving prediction: {e}")

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)
