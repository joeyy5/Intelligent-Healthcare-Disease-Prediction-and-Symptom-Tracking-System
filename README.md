HealthCare AI - Disease Prediction & Medical Health Recommendation System

A comprehensive Python-based healthcare application that uses machine learning to predict diseases from symptoms and provides personalized health recommendations.
🎯 Features
Core Functionality

    AI-Powered Disease Prediction: Machine learning model trained on healthcare data
    Symptom Analysis: Accept single or multiple symptoms with severity levels
    Personalized Recommendations: Diet, exercise, meditation, and lifestyle advice
    Emergency Support: Hospital recommendations for high-severity cases
    Health Dashboard: Track daily symptoms with visualizations

Dashboard Features

    Symptom Severity Tracking: Log daily symptoms with severity levels (0-10)
    Interactive Charts: Line charts for severity trends, pie charts for symptom distribution
    Health Statistics: Total logs, average severity, high-severity days
    Data Export: Export health data as CSV for medical records
    Responsive Design: Works on desktop and mobile devices

🛠 Tech Stack

    Backend: Python Flask
    Database: SQLite (easily configurable for PostgreSQL/MySQL)
    Machine Learning: scikit-learn, XGBoost
    Frontend: HTML5, CSS3, JavaScript, Bootstrap 5
    Visualization: Plotly.js for interactive charts
    APIs: Google Maps API (optional, for hospital search)

📋 Prerequisites

    Python 3.8 or higher
    pip (Python package installer)

🚀 Installation & Setup

    Clone or download the project

    cd your-project-directory

    Install dependencies

    pip install -r requirements.txt

    Set up environment variables (optional)
        Copy config.py and modify as needed
        For Google Maps API: Set GOOGLE_MAPS_API_KEY in your environment

    Run the application

    python app.py

    Access the application
        Open your browser and go to http://localhost:5000
        Main page: Disease prediction and recommendations
        Dashboard: http://localhost:5000/dashboard for symptom tracking

📱 Usage
Disease Prediction

    Enter your symptoms (comma-separated)
    Set severity level (0-10 scale)
    Click "Analyze Symptoms"
    View predicted disease with confidence level
    Get personalized recommendations
    For high severity (8+), see nearby hospitals

Health Dashboard

    Set up a user profile with unique ID
    Log daily symptoms with severity levels
    View interactive charts and statistics
    Track health trends over time
    Export data for medical records

🏥 Supported Diseases

The ML model is trained on common conditions including:

    Common Cold, Flu, Migraine
    Hypertension, Diabetes, Asthma
    Anxiety, Depression
    Gastroenteritis, Sinusitis, Bronchitis
    Pneumonia, UTI, Arthritis
    Allergic Rhinitis

🔧 Configuration
Database

    Default: SQLite (healthcare.db)
    To use PostgreSQL/MySQL, update SQLALCHEMY_DATABASE_URI in config.py

Google Maps API (Optional)

    Get API key from Google Cloud Console
    Enable Places API and Maps JavaScript API
    Set environment variable: GOOGLE_MAPS_API_KEY=your-key-here

Model Training

The ML model is automatically trained on first run using sample healthcare data. To retrain:

from ml_model import DiseasePredictor
predictor = DiseasePredictor()
# Model will retrain if you delete the models/ directory

Train from Kaggle CSV (More Symptoms, More Diseases)

You can train using a Kaggle-style dataset:

    Place your CSV at models/dataset.csv (or set env DATASET_CSV=path/to/your.csv).
    Supported formats:
        Wide binary: symptoms are columns with 0/1, target column named Disease or prognosis.
        Multi-column: columns like Symptom_1 ... Symptom_N, plus Disease/prognosis as target.
    Delete previous model files if present:

    del models\disease_predictor.pkl models\encoders.pkl   # Windows

    Start the app or run the training script:

    python train_model.py

    The app will now use the CSV-trained model.

Multiple Predictions (Top-3)

The API returns the top 3 likely diseases with confidences under prediction.top_predictions.
📊 API Endpoints

    POST /api/predict - Predict disease from symptoms
    POST /api/symptoms - Log daily symptoms
    GET /api/symptoms/<user_id> - Get symptom history
    GET /api/symptoms/export/<user_id> - Export data as CSV

🎨 Customization
Adding New Diseases

Edit ml_model.py and add to disease_symptoms dictionary:

'New Disease': ['symptom1', 'symptom2', 'symptom3']

Styling

    Modify static/css/style.css for custom styling
    Update Bootstrap theme in templates

Recommendations

    Edit recommendations.py to customize health advice
    Add new recommendation categories

🔒 Security & Privacy

    Disclaimer: This tool is for informational purposes only
    Not a replacement for professional medical advice
    Data Storage: User data stored locally in SQLite database
    No Personal Health Information: Only symptom logs and predictions

🐛 Troubleshooting
Common Issues

    Port already in use

    # Change port in app.py or set PORT environment variable
    export PORT=5001
    python app.py

    Database errors

    # Delete database file to reset
    rm healthcare.db
    python app.py

    Missing dependencies

    pip install -r requirements.txt --upgrade

    Google Maps API errors
        Check API key is valid
        Ensure Places API is enabled
        Application will work without API (uses sample data)

📈 Future Enhancements

    User authentication and profiles
    Integration with wearable devices
    Telemedicine features
    Multi-language support
    Advanced ML models (Deep Learning)
    Mobile app development
    Integration with electronic health records

🤝 Contributing

    Fork the repository
    Create a feature branch
    Make your changes
    Test thoroughly
    Submit a pull request

📄 License

This project is for educational and research purposes. Please ensure compliance with healthcare regulations in your jurisdiction.
⚠️ Medical Disclaimer

IMPORTANT: This application is for informational purposes only and should not be used as a substitute for professional medical advice, diagnosis, or treatment. Always seek the advice of qualified health providers with questions about medical conditions.
📞 Support

For technical support or questions:

    Check the troubleshooting section
    Review the code documentation
    Create an issue in the project repository

HealthCare AI - Empowering health through artificial intelligence 🏥🤖
