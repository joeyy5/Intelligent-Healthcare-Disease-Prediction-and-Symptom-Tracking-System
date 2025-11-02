# HealthCare AI - Disease Prediction & Medical Health Recommendation System

A comprehensive Python-based healthcare application that uses machine learning to predict diseases from symptoms and provides personalized health recommendations.

## 🎯 Features

### Core Functionality
- **AI-Powered Disease Prediction**: Machine learning model trained on healthcare data
- **Symptom Analysis**: Accept single or multiple symptoms with severity levels
- **Personalized Recommendations**: Diet, exercise, meditation, and lifestyle advice
- **Emergency Support**: Hospital recommendations for high-severity cases
- **Health Dashboard**: Track daily symptoms with visualizations

### Dashboard Features
- **Symptom Severity Tracking**: Log daily symptoms with severity levels (0-10)
- **Interactive Charts**: Line charts for severity trends, pie charts for symptom distribution
- **Health Statistics**: Total logs, average severity, high-severity days
- **Data Export**: Export health data as CSV for medical records
- **Responsive Design**: Works on desktop and mobile devices

## 🛠 Tech Stack

- **Backend**: Python Flask
- **Database**: SQLite (easily configurable for PostgreSQL/MySQL)
- **Machine Learning**: scikit-learn, XGBoost
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Visualization**: Plotly.js for interactive charts
- **APIs**: Google Maps API (optional, for hospital search)

## 📋 Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

## 🚀 Installation & Setup

1. **Clone or download the project**
   ```bash
   cd your-project-directory
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables (optional)**
   - Copy `config.py` and modify as needed
   - For Google Maps API: Set `GOOGLE_MAPS_API_KEY` in your environment

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Access the application**
   - Open your browser and go to `http://localhost:5000`
   - Main page: Disease prediction and recommendations
   - Dashboard: `http://localhost:5000/dashboard` for symptom tracking

## 📱 Usage

### Disease Prediction
1. Enter your symptoms (comma-separated)
2. Set severity level (0-10 scale)
3. Click "Analyze Symptoms"
4. View predicted disease with confidence level
5. Get personalized recommendations
6. For high severity (8+), see nearby hospitals

### Health Dashboard
1. Set up a user profile with unique ID
2. Log daily symptoms with severity levels
3. View interactive charts and statistics
4. Track health trends over time
5. Export data for medical records

## 🏥 Supported Diseases

The ML model is trained on common conditions including:
- Common Cold, Flu, Migraine
- Hypertension, Diabetes, Asthma
- Anxiety, Depression
- Gastroenteritis, Sinusitis, Bronchitis
- Pneumonia, UTI, Arthritis
- Allergic Rhinitis

## 🔧 Configuration

### Database
- Default: SQLite (`healthcare.db`)
- To use PostgreSQL/MySQL, update `SQLALCHEMY_DATABASE_URI` in `config.py`

### Google Maps API (Optional)
1. Get API key from [Google Cloud Console](https://console.cloud.google.com/)
2. Enable Places API and Maps JavaScript API
3. Set environment variable: `GOOGLE_MAPS_API_KEY=your-key-here`

### Model Training
The ML model is automatically trained on first run using sample healthcare data. To retrain:
```python
from ml_model import DiseasePredictor
predictor = DiseasePredictor()
# Model will retrain if you delete the models/ directory
```

### Train from Kaggle CSV (More Symptoms, More Diseases)
You can train using a Kaggle-style dataset:

1. Place your CSV at `models/dataset.csv` (or set env `DATASET_CSV=path/to/your.csv`).
2. Supported formats:
   - Wide binary: symptoms are columns with 0/1, target column named `Disease` or `prognosis`.
   - Multi-column: columns like `Symptom_1` ... `Symptom_N`, plus `Disease`/`prognosis` as target.
3. Delete previous model files if present:
   ```bash
   del models\disease_predictor.pkl models\encoders.pkl   # Windows
   ```
4. Start the app or run the training script:
   ```bash
   python train_model.py
   ```
5. The app will now use the CSV-trained model.

### Multiple Predictions (Top-3)
The API returns the top 3 likely diseases with confidences under `prediction.top_predictions`.

## 📊 API Endpoints

- `POST /api/predict` - Predict disease from symptoms
- `POST /api/symptoms` - Log daily symptoms
- `GET /api/symptoms/<user_id>` - Get symptom history
- `GET /api/symptoms/export/<user_id>` - Export data as CSV

## 🎨 Customization

### Adding New Diseases
Edit `ml_model.py` and add to `disease_symptoms` dictionary:
```python
'New Disease': ['symptom1', 'symptom2', 'symptom3']
```

### Styling
- Modify `static/css/style.css` for custom styling
- Update Bootstrap theme in templates

### Recommendations
- Edit `recommendations.py` to customize health advice
- Add new recommendation categories

## 🔒 Security & Privacy

- **Disclaimer**: This tool is for informational purposes only
- **Not a replacement** for professional medical advice
- **Data Storage**: User data stored locally in SQLite database
- **No Personal Health Information**: Only symptom logs and predictions

## 🐛 Troubleshooting

### Common Issues

1. **Port already in use**
   ```bash
   # Change port in app.py or set PORT environment variable
   export PORT=5001
   python app.py
   ```

2. **Database errors**
   ```bash
   # Delete database file to reset
   rm healthcare.db
   python app.py
   ```

3. **Missing dependencies**
   ```bash
   pip install -r requirements.txt --upgrade
   ```

4. **Google Maps API errors**
   - Check API key is valid
   - Ensure Places API is enabled
   - Application will work without API (uses sample data)

## 📈 Future Enhancements

- [ ] User authentication and profiles
- [ ] Integration with wearable devices
- [ ] Telemedicine features
- [ ] Multi-language support
- [ ] Advanced ML models (Deep Learning)
- [ ] Mobile app development
- [ ] Integration with electronic health records

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is for educational and research purposes. Please ensure compliance with healthcare regulations in your jurisdiction.

## ⚠️ Medical Disclaimer

**IMPORTANT**: This application is for informational purposes only and should not be used as a substitute for professional medical advice, diagnosis, or treatment. Always seek the advice of qualified health providers with questions about medical conditions.

## 📞 Support

For technical support or questions:
- Check the troubleshooting section
- Review the code documentation
- Create an issue in the project repository

---

**HealthCare AI** - Empowering health through artificial intelligence 🏥🤖
