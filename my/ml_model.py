import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report
import pickle
import os
from collections import defaultdict

class DiseasePredictor:
    def __init__(self):
        self.model = None
        self.symptom_encoder = LabelEncoder()
        self.disease_encoder = LabelEncoder()
        self.symptom_list = []
        self.disease_list = []
        self.model_path = 'models/disease_predictor.pkl'
        self.encoder_path = 'models/encoders.pkl'
        self.dataset_csv_path = os.getenv('DATASET_CSV', 'models/dataset.csv')
        
        # Create models directory if it doesn't exist
        os.makedirs('models', exist_ok=True)
        
        # Load or train model
        if os.path.exists(self.model_path) and os.path.exists(self.encoder_path):
            self.load_model()
        else:
            # If a dataset CSV is provided, train from it; otherwise use sample
            if os.path.exists(self.dataset_csv_path):
                self.create_data_from_csv(self.dataset_csv_path)
                self.train_model()
            else:
                self.create_sample_data()
                self.train_model()
    
    def create_sample_data(self):
        """Create sample healthcare dataset for training"""
        # Sample symptoms and diseases mapping
        disease_symptoms = {
            'Common Cold': ['runny_nose', 'sneezing', 'cough', 'sore_throat', 'fatigue', 'mild_fever'],
            'Flu': ['high_fever', 'body_aches', 'chills', 'fatigue', 'cough', 'headache', 'sore_throat'],
            'Migraine': ['severe_headache', 'nausea', 'sensitivity_to_light', 'sensitivity_to_sound', 'vomiting'],
            'Hypertension': ['headache', 'dizziness', 'chest_pain', 'shortness_of_breath', 'fatigue'],
            'Diabetes': ['frequent_urination', 'excessive_thirst', 'fatigue', 'blurred_vision', 'slow_healing'],
            'Asthma': ['shortness_of_breath', 'wheezing', 'chest_tightness', 'cough', 'fatigue'],
            'Anxiety': ['restlessness', 'fatigue', 'difficulty_concentrating', 'irritability', 'muscle_tension'],
            'Depression': ['persistent_sadness', 'loss_of_interest', 'fatigue', 'sleep_problems', 'appetite_changes'],
            'Gastroenteritis': ['nausea', 'vomiting', 'diarrhea', 'abdominal_pain', 'fever'],
            'Sinusitis': ['facial_pain', 'nasal_congestion', 'headache', 'cough', 'fatigue'],
            'Bronchitis': ['cough', 'chest_discomfort', 'fatigue', 'shortness_of_breath', 'mild_fever'],
            'Pneumonia': ['cough', 'fever', 'shortness_of_breath', 'chest_pain', 'fatigue'],
            'UTI': ['frequent_urination', 'burning_sensation', 'cloudy_urine', 'pelvic_pain', 'fever'],
            'Arthritis': ['joint_pain', 'stiffness', 'swelling', 'reduced_range_of_motion', 'fatigue'],
            'Allergic Rhinitis': ['runny_nose', 'sneezing', 'itchy_eyes', 'nasal_congestion', 'fatigue']
        }
        
        # Create training data
        data = []
        for disease, symptoms in disease_symptoms.items():
            for _ in range(50):  # Generate 50 samples per disease
                # Randomly select 3-6 symptoms for each case
                num_symptoms = np.random.randint(3, min(7, len(symptoms) + 1))
                selected_symptoms = np.random.choice(symptoms, num_symptoms, replace=False)
                
                # Create binary feature vector
                symptom_vector = [0] * len(self.get_all_symptoms(disease_symptoms))
                for symptom in selected_symptoms:
                    if symptom in self.get_all_symptoms(disease_symptoms):
                        idx = self.get_all_symptoms(disease_symptoms).index(symptom)
                        symptom_vector[idx] = 1
                
                data.append({
                    'symptoms': selected_symptoms.tolist(),
                    'disease': disease,
                    'symptom_vector': symptom_vector
                })
        
        self.training_data = pd.DataFrame(data)
        self.symptom_list = self.get_all_symptoms(disease_symptoms)
        self.disease_list = list(disease_symptoms.keys())
    
    def get_all_symptoms(self, disease_symptoms):
        """Get all unique symptoms from the dataset"""
        all_symptoms = set()
        for symptoms in disease_symptoms.values():
            all_symptoms.update(symptoms)
        return sorted(list(all_symptoms))
    
    def train_model(self):
        """Train the disease prediction model"""
        # Prepare features and labels
        X = np.array([row['symptom_vector'] for _, row in self.training_data.iterrows()])
        
        # Encode diseases
        y = self.disease_encoder.fit_transform(self.training_data['disease'])
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Train Random Forest model
        self.model = RandomForestClassifier(
            n_estimators=100,
            random_state=42,
            max_depth=10,
            min_samples_split=5
        )
        
        self.model.fit(X_train, y_train)
        
        # Evaluate model
        y_pred = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        print(f"Model accuracy: {accuracy:.2f}")
        
        # Save model and encoders
        self.save_model()

    def create_data_from_csv(self, csv_path: str):
        """Create training data from a Kaggle-like CSV.
        Supported formats:
        - Wide binary: columns are symptoms (0/1) and one target column named 'Disease' or 'prognosis'.
        - Multi-column symptoms: columns like 'Symptom_1'...'Symptom_n' and target 'Disease'/'prognosis'.
        """
        df = pd.read_csv(csv_path)

        # Normalize column names
        df.columns = [str(c).strip() for c in df.columns]
        target_col = None
        for cand in ['Disease', 'disease', 'prognosis', 'Prognosis', 'label', 'Label']:
            if cand in df.columns:
                target_col = cand
                break
        if target_col is None:
            raise ValueError('Target column not found. Expected one of Disease/prognosis/label')

        # Detect format
        symptom_like_cols = [c for c in df.columns if c != target_col]
        # If many columns are numeric/binary, treat as wide binary
        is_wide = False
        if len(symptom_like_cols) > 20:
            numeric_ratio = np.mean([pd.api.types.is_numeric_dtype(df[c]) for c in symptom_like_cols])
            if numeric_ratio > 0.8:
                is_wide = True

        records = []
        if is_wide:
            # Ensure values are 0/1
            bin_df = df[symptom_like_cols].fillna(0).astype(float)
            self.symptom_list = [self._normalize_symptom_name(c) for c in symptom_like_cols]
            self.disease_list = sorted(df[target_col].astype(str).unique().tolist())
            for _, row in df.iterrows():
                vector = bin_df.loc[_].values.tolist()
                records.append({
                    'symptoms': [self.symptom_list[i] for i, v in enumerate(vector) if float(v) > 0],
                    'disease': str(row[target_col]),
                    'symptom_vector': [1 if float(v) > 0 else 0 for v in vector]
                })
        else:
            # Multi-column symptom entries like Symptom_1..Symptom_n
            symptom_cols = [c for c in symptom_like_cols if c.lower().startswith('symptom')]
            if not symptom_cols:
                # fallback: treat remaining columns as symptoms text joined
                symptom_cols = symptom_like_cols
            # Collect all symptoms
            all_symptoms = set()
            for c in symptom_cols:
                all_symptoms.update(
                    df[c].dropna().astype(str).map(self._normalize_symptom_name).tolist()
                )
            all_symptoms = sorted([s for s in all_symptoms if s and s.lower() != 'nan'])
            self.symptom_list = all_symptoms
            self.disease_list = sorted(df[target_col].astype(str).unique().tolist())
            for _, row in df.iterrows():
                syms = []
                for c in symptom_cols:
                    val = row.get(c)
                    if pd.notna(val):
                        val_n = self._normalize_symptom_name(str(val))
                        if val_n:
                            syms.append(val_n)
                vector = [1 if s in syms else 0 for s in self.symptom_list]
                records.append({
                    'symptoms': syms,
                    'disease': str(row[target_col]),
                    'symptom_vector': vector
                })

        self.training_data = pd.DataFrame(records)
    
    def save_model(self):
        """Save trained model and encoders"""
        with open(self.model_path, 'wb') as f:
            pickle.dump(self.model, f)
        
        encoders = {
            'disease_encoder': self.disease_encoder,
            'symptom_list': self.symptom_list,
            'disease_list': self.disease_list
        }
        
        with open(self.encoder_path, 'wb') as f:
            pickle.dump(encoders, f)
    
    def load_model(self):
        """Load trained model and encoders"""
        with open(self.model_path, 'rb') as f:
            self.model = pickle.load(f)
        
        with open(self.encoder_path, 'rb') as f:
            encoders = pickle.load(f)
            self.disease_encoder = encoders['disease_encoder']
            self.symptom_list = encoders['symptom_list']
            self.disease_list = encoders['disease_list']
    
    def predict(self, symptoms, severity=5):
        """Predict disease based on symptoms. Returns top-3 predictions."""
        if not self.model:
            return {'disease': 'Unknown', 'confidence': 0.0, 'description': 'Model not trained', 'top_predictions': []}
        
        # Convert symptoms to feature vector
        symptom_vector = [0] * len(self.symptom_list)
        for symptom in symptoms:
            # Handle different symptom formats
            symptom_clean = symptom.lower().replace(' ', '_').replace('-', '_')
            if symptom_clean in self.symptom_list:
                idx = self.symptom_list.index(symptom_clean)
                symptom_vector[idx] = 1
        
        # Make prediction
        X = np.array([symptom_vector])
        probabilities = self.model.predict_proba(X)[0]
        # Top-3 indices
        top_idx = np.argsort(probabilities)[-3:][::-1]
        top = []
        for i in top_idx:
            disease = self.disease_encoder.inverse_transform([i])[0]
            top.append({
                'disease': disease,
                'confidence': float(probabilities[i]),
                'description': self.get_disease_description(disease)
            })

        # Primary prediction
        predicted_disease = top[0]['disease'] if top else 'Unknown'
        confidence = top[0]['confidence'] if top else 0.0
        description = self.get_disease_description(predicted_disease)

        return {
            'disease': predicted_disease,
            'confidence': float(confidence),
            'description': description,
            'severity': severity,
            'top_predictions': top
        }

    def _normalize_symptom_name(self, name: str) -> str:
        return name.strip().lower().replace(' ', '_').replace('-', '_')
    
    def get_disease_description(self, disease):
        """Get description for a disease.
        Priority: external JSON (data/disease_info.json) -> curated -> keyword fallback.
        """
        # External info JSON (editable without code changes)
        try:
            import json
            if os.path.exists('data/disease_info.json'):
                with open('data/disease_info.json', 'r', encoding='utf-8') as f:
                    info = json.load(f)
                    if disease in info and 'overview' in info[disease]:
                        return info[disease]['overview']
        except Exception:
            pass
        descriptions = {
            'Common Cold': 'A viral infection of the upper respiratory tract causing mild symptoms.',
            'Flu': 'Influenza is a viral infection that attacks the respiratory system.',
            'Migraine': 'A neurological condition characterized by severe headaches and other symptoms.',
            'Hypertension': 'High blood pressure, a condition where blood pressure is consistently elevated.',
            'Diabetes': 'A metabolic disorder characterized by high blood sugar levels.',
            'Asthma': 'A chronic respiratory condition causing airway inflammation and breathing difficulties.',
            'Anxiety': 'A mental health disorder characterized by excessive worry and fear.',
            'Depression': 'A mood disorder causing persistent sadness and loss of interest.',
            'Gastroenteritis': 'Inflammation of the stomach and intestines, often caused by infection.',
            'Sinusitis': 'Inflammation of the sinuses, often caused by infection or allergies.',
            'Bronchitis': 'Inflammation of the bronchial tubes in the lungs.',
            'Pneumonia': 'Infection that inflames air sacs in one or both lungs.',
            'UTI': 'Urinary tract infection affecting the urinary system.',
            'Arthritis': 'Inflammation of joints causing pain and stiffness.',
            'Allergic Rhinitis': 'Allergic reaction causing nasal inflammation and symptoms.'
        }
        if disease in descriptions:
            return descriptions[disease]

        # Keyword-based fallbacks for broader coverage
        d = (disease or '').lower()
        if any(k in d for k in ['cold','rhinitis','sinus']):
            return 'An upper airway condition that often involves nasal symptoms and congestion.'
        if any(k in d for k in ['flu','influenza']):
            return 'A contagious respiratory illness that can cause fever, aches, cough, and fatigue.'
        if any(k in d for k in ['bronch','asthma','respir','pneum']):
            return 'A respiratory condition affecting the airways and breathing capacity.'
        if any(k in d for k in ['cardio','coronary','heart','hypertension','bp']):
            return 'A cardiovascular condition that may impact heart function or blood pressure.'
        if any(k in d for k in ['gastro','enter','colitis','gastr','reflux','gerd']):
            return 'A gastrointestinal condition affecting digestion and the digestive tract.'
        if any(k in d for k in ['renal','neph','cystitis','kidney','uti']):
            return 'A urinary or kidney-related condition that can affect urination and filtration.'
        if any(k in d for k in ['derm','eczema','psoriasis','dermatitis','skin']):
            return 'A skin condition that may involve inflammation, itching, or rashes.'
        if any(k in d for k in ['neuro','migraine','encephal','neuropathy']):
            return 'A neurological condition affecting the brain or nerves.'
        if any(k in d for k in ['thyroid','diabetes','metabolic','endo']):
            return 'An endocrine/metabolic condition influencing hormones or blood sugar.'
        if any(k in d for k in ['anxiety','depress','mental','mood']):
            return 'A mental health condition affecting mood, thoughts, or behavior.'

        return 'A medical condition that may require professional evaluation and care.'
