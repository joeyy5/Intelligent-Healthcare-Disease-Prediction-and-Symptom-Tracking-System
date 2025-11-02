#!/usr/bin/env python3
"""
Manual Model Training Script for HealthCare AI
Use this to retrain the model with custom data or parameters
"""

import os
import sys
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, classification_report
import pickle

def create_enhanced_training_data():
    """Create enhanced training data with more diseases and symptoms"""
    
    # Enhanced disease-symptom mapping with more conditions
    disease_symptoms = {
        # Respiratory Conditions
        'Common Cold': ['runny_nose', 'sneezing', 'cough', 'sore_throat', 'fatigue', 'mild_fever', 'nasal_congestion'],
        'Flu': ['high_fever', 'body_aches', 'chills', 'fatigue', 'cough', 'headache', 'sore_throat', 'nausea'],
        'Bronchitis': ['cough', 'chest_discomfort', 'fatigue', 'shortness_of_breath', 'mild_fever', 'wheezing'],
        'Pneumonia': ['cough', 'fever', 'shortness_of_breath', 'chest_pain', 'fatigue', 'chills', 'sweating'],
        'Asthma': ['shortness_of_breath', 'wheezing', 'chest_tightness', 'cough', 'fatigue', 'rapid_breathing'],
        'Sinusitis': ['facial_pain', 'nasal_congestion', 'headache', 'cough', 'fatigue', 'post_nasal_drip'],
        
        # Cardiovascular Conditions
        'Hypertension': ['headache', 'dizziness', 'chest_pain', 'shortness_of_breath', 'fatigue', 'blurred_vision'],
        'Heart Disease': ['chest_pain', 'shortness_of_breath', 'fatigue', 'dizziness', 'irregular_heartbeat', 'swelling'],
        
        # Metabolic Conditions
        'Diabetes': ['frequent_urination', 'excessive_thirst', 'fatigue', 'blurred_vision', 'slow_healing', 'weight_loss'],
        'Hypothyroidism': ['fatigue', 'weight_gain', 'cold_intolerance', 'depression', 'dry_skin', 'constipation'],
        
        # Neurological Conditions
        'Migraine': ['severe_headache', 'nausea', 'sensitivity_to_light', 'sensitivity_to_sound', 'vomiting', 'aura'],
        'Tension Headache': ['mild_to_moderate_headache', 'neck_tension', 'shoulder_tension', 'fatigue', 'irritability'],
        
        # Mental Health
        'Anxiety': ['restlessness', 'fatigue', 'difficulty_concentrating', 'irritability', 'muscle_tension', 'sleep_problems'],
        'Depression': ['persistent_sadness', 'loss_of_interest', 'fatigue', 'sleep_problems', 'appetite_changes', 'hopelessness'],
        
        # Gastrointestinal Conditions
        'Gastroenteritis': ['nausea', 'vomiting', 'diarrhea', 'abdominal_pain', 'fever', 'dehydration'],
        'GERD': ['heartburn', 'chest_pain', 'acid_reflux', 'nausea', 'difficulty_swallowing', 'chronic_cough'],
        'IBS': ['abdominal_pain', 'bloating', 'diarrhea', 'constipation', 'gas', 'mucus_in_stool'],
        
        # Urological Conditions
        'UTI': ['frequent_urination', 'burning_sensation', 'cloudy_urine', 'pelvic_pain', 'fever', 'urgency'],
        'Kidney Stones': ['severe_abdominal_pain', 'back_pain', 'nausea', 'vomiting', 'blood_in_urine', 'fever'],
        
        # Musculoskeletal Conditions
        'Arthritis': ['joint_pain', 'stiffness', 'swelling', 'reduced_range_of_motion', 'fatigue', 'morning_stiffness'],
        'Fibromyalgia': ['widespread_pain', 'fatigue', 'sleep_problems', 'cognitive_difficulties', 'mood_changes'],
        
        # Allergic Conditions
        'Allergic Rhinitis': ['runny_nose', 'sneezing', 'itchy_eyes', 'nasal_congestion', 'fatigue', 'post_nasal_drip'],
        'Food Allergy': ['hives', 'swelling', 'nausea', 'vomiting', 'diarrhea', 'difficulty_breathing'],
        
        # Skin Conditions
        'Eczema': ['itchy_skin', 'red_patches', 'dry_skin', 'scaling', 'cracking', 'inflammation'],
        'Psoriasis': ['red_patches', 'silver_scales', 'dry_skin', 'itching', 'burning', 'thickened_nails']
    }
    
    # Get all unique symptoms
    all_symptoms = set()
    for symptoms in disease_symptoms.values():
        all_symptoms.update(symptoms)
    all_symptoms = sorted(list(all_symptoms))
    
    print(f"Training data includes {len(disease_symptoms)} diseases and {len(all_symptoms)} unique symptoms")
    
    # Create training data
    data = []
    for disease, symptoms in disease_symptoms.items():
        # Generate more samples for better training
        for _ in range(100):  # Increased from 50 to 100 samples per disease
            # Randomly select 3-7 symptoms for each case
            num_symptoms = np.random.randint(3, min(8, len(symptoms) + 1))
            selected_symptoms = np.random.choice(symptoms, num_symptoms, replace=False)
            
            # Create binary feature vector
            symptom_vector = [0] * len(all_symptoms)
            for symptom in selected_symptoms:
                if symptom in all_symptoms:
                    idx = all_symptoms.index(symptom)
                    symptom_vector[idx] = 1
            
            data.append({
                'symptoms': selected_symptoms.tolist(),
                'disease': disease,
                'symptom_vector': symptom_vector
            })
    
    return pd.DataFrame(data), all_symptoms, list(disease_symptoms.keys())

def train_enhanced_model():
    """Train an enhanced model with better parameters"""
    
    print("Creating enhanced training data...")
    training_data, symptom_list, disease_list = create_enhanced_training_data()
    
    print("Preparing features and labels...")
    X = np.array([row['symptom_vector'] for _, row in training_data.iterrows()])
    
    # Encode diseases
    from sklearn.preprocessing import LabelEncoder
    disease_encoder = LabelEncoder()
    y = disease_encoder.fit_transform(training_data['disease'])
    
    print(f"Training data shape: {X.shape}")
    print(f"Number of classes: {len(disease_list)}")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Train enhanced Random Forest model
    print("Training enhanced Random Forest model...")
    model = RandomForestClassifier(
        n_estimators=200,  # Increased from 100
        random_state=42,
        max_depth=15,      # Increased from 10
        min_samples_split=3,  # Decreased from 5
        min_samples_leaf=2,   # Added for better generalization
        max_features='sqrt',  # Added for better performance
        class_weight='balanced'  # Handle class imbalance
    )
    
    model.fit(X_train, y_train)
    
    # Evaluate model
    print("\nEvaluating model...")
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"Model accuracy: {accuracy:.3f}")
    
    # Cross-validation
    cv_scores = cross_val_score(model, X, y, cv=5)
    print(f"Cross-validation scores: {cv_scores}")
    print(f"Mean CV accuracy: {cv_scores.mean():.3f} (+/- {cv_scores.std() * 2:.3f})")
    
    # Feature importance
    feature_importance = model.feature_importances_
    top_features = np.argsort(feature_importance)[-10:][::-1]
    print("\nTop 10 most important symptoms:")
    for i, idx in enumerate(top_features):
        print(f"{i+1}. {symptom_list[idx]}: {feature_importance[idx]:.3f}")
    
    # Save model and encoders
    print("\nSaving model...")
    os.makedirs('models', exist_ok=True)
    
    with open('models/disease_predictor.pkl', 'wb') as f:
        pickle.dump(model, f)
    
    encoders = {
        'disease_encoder': disease_encoder,
        'symptom_list': symptom_list,
        'disease_list': disease_list
    }
    
    with open('models/encoders.pkl', 'wb') as f:
        pickle.dump(encoders, f)
    
    print("Model training completed successfully!")
    print(f"Model saved to: models/disease_predictor.pkl")
    print(f"Encoders saved to: models/encoders.pkl")
    
    return model, disease_encoder, symptom_list, disease_list

def test_model():
    """Test the trained model with sample symptoms"""
    print("\nTesting model with sample symptoms...")
    
    # Load the trained model
    with open('models/disease_predictor.pkl', 'rb') as f:
        model = pickle.load(f)
    
    with open('models/encoders.pkl', 'rb') as f:
        encoders = pickle.load(f)
    
    disease_encoder = encoders['disease_encoder']
    symptom_list = encoders['symptom_list']
    disease_list = encoders['disease_list']
    
    # Test cases
    test_cases = [
        ['headache', 'fever', 'cough', 'fatigue'],
        ['chest_pain', 'shortness_of_breath', 'fatigue'],
        ['joint_pain', 'stiffness', 'swelling'],
        ['frequent_urination', 'burning_sensation', 'pelvic_pain'],
        ['severe_headache', 'nausea', 'sensitivity_to_light']
    ]
    
    for i, symptoms in enumerate(test_cases, 1):
        # Convert symptoms to feature vector
        symptom_vector = [0] * len(symptom_list)
        for symptom in symptoms:
            symptom_clean = symptom.lower().replace(' ', '_').replace('-', '_')
            if symptom_clean in symptom_list:
                idx = symptom_list.index(symptom_clean)
                symptom_vector[idx] = 1
        
        # Make prediction
        X = np.array([symptom_vector])
        probabilities = model.predict_proba(X)[0]
        predicted_class_idx = np.argmax(probabilities)
        confidence = probabilities[predicted_class_idx]
        
        predicted_disease = disease_encoder.inverse_transform([predicted_class_idx])[0]
        
        print(f"\nTest Case {i}:")
        print(f"Symptoms: {', '.join(symptoms)}")
        print(f"Predicted Disease: {predicted_disease}")
        print(f"Confidence: {confidence:.3f}")

def main():
    """Main training function"""
    print("HealthCare AI - Enhanced Model Training")
    print("=" * 50)
    
    # Check if models directory exists and ask for confirmation
    if os.path.exists('models/disease_predictor.pkl'):
        response = input("Existing model found. Do you want to retrain? (y/n): ")
        if response.lower() != 'y':
            print("Training cancelled.")
            return
    
    try:
        # Train the model
        model, disease_encoder, symptom_list, disease_list = train_enhanced_model()
        
        # Test the model
        test_model()
        
        print("\n" + "=" * 50)
        print("Enhanced model training completed successfully!")
        print("The new model will be used when you restart the application.")
        
    except Exception as e:
        print(f"\nError during training: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
