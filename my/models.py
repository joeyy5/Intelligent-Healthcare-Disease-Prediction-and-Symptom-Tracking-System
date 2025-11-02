from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date

# This will be set by the app
db = None

def init_db(app_db):
    """Initialize database instance"""
    global db
    db = app_db

# Create a simple approach - define models after db is initialized
def create_models():
    """Create all model classes after database is initialized"""
    if db is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    
    class User(db.Model):
        """User model for storing user information"""
        id = db.Column(db.Integer, primary_key=True)
        username = db.Column(db.String(80), unique=True, nullable=False)
        email = db.Column(db.String(120), unique=True, nullable=False)
        age = db.Column(db.Integer)
        gender = db.Column(db.String(10))
        location = db.Column(db.String(200))
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        
        # Relationships
        symptom_logs = db.relationship('SymptomLog', backref='user', lazy=True)
        predictions = db.relationship('DiseasePrediction', backref='user', lazy=True)
        
        def to_dict(self):
            return {
                'id': self.id,
                'username': self.username,
                'email': self.email,
                'age': self.age,
                'gender': self.gender,
                'location': self.location,
                'created_at': self.created_at.isoformat()
            }

    class SymptomLog(db.Model):
        """Model for tracking daily symptom logs"""
        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
        symptoms = db.Column(db.Text, nullable=False)  # JSON string of symptoms
        severity = db.Column(db.Integer, nullable=False)  # 0-10 scale
        notes = db.Column(db.Text)
        date = db.Column(db.Date, nullable=False, default=date.today)
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        
        def to_dict(self):
            import json
            return {
                'id': self.id,
                'user_id': self.user_id,
                'symptoms': json.loads(self.symptoms),
                'severity': self.severity,
                'notes': self.notes,
                'date': self.date.isoformat(),
                'created_at': self.created_at.isoformat()
            }

    class DiseasePrediction(db.Model):
        """Model for storing disease predictions"""
        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
        symptoms = db.Column(db.Text, nullable=False)  # JSON string of symptoms
        severity = db.Column(db.Integer, nullable=False)
        predicted_disease = db.Column(db.String(200), nullable=False)
        confidence = db.Column(db.Float, nullable=False)
        date = db.Column(db.DateTime, default=datetime.utcnow)
        
        def to_dict(self):
            import json
            return {
                'id': self.id,
                'user_id': self.user_id,
                'symptoms': json.loads(self.symptoms),
                'severity': self.severity,
                'predicted_disease': self.predicted_disease,
                'confidence': self.confidence,
                'date': self.date.isoformat()
            }
    
    return User, SymptomLog, DiseasePrediction

# Global variables to hold the model classes
User = None
SymptomLog = None
DiseasePrediction = None

def get_models():
    """Get the model classes, creating them if necessary"""
    global User, SymptomLog, DiseasePrediction
    
    if User is None:
        User, SymptomLog, DiseasePrediction = create_models()
    
    return User, SymptomLog, DiseasePrediction