# Login Anomaly Detection System

A comprehensive web application that implements advanced machine learning-based anomaly detection for login authentication, based on the research paper "Login Anomaly Detection System for Web Apps".

## 🎯 Overview

This system uses an ensemble of machine learning models to detect suspicious login attempts in real-time, providing adaptive authentication and comprehensive security monitoring for web applications.

## 📚 Research Implementation

This project implements the methodology described in the research paper:
- **Authors:** Miss. Shrushti Pawar, Miss. Anisha
- **Institution:** Smt. Kusumtai Rajarambapu Patil, Kanya Mahavidyalaya, Islampur
- **Research Focus:** Login Anomaly Detection using ML-based behavioral analytics

### Key Research Concepts Implemented

1. **Multi-Stage Detection Pipeline:**
   - Login Event Capture
   - Pre-filtering & Rate Limits
   - Feature Extraction
   - Model Scoring
   - Risk Aggregation
   - Decision Engine
   - Adaptive Authentication

2. **Machine Learning Ensemble:**
   - **Isolation Forest (35% weight):** Unsupervised learning for unknown attack patterns
   - **One-Class SVM (35% weight):** Outlier detection for abnormal behavior
   - **Random Forest Classifier (30% weight):** Supervised learning for known attacks

3. **Behavioral Features Analyzed:**
   - Login time patterns (unusual hours detection)
   - Login velocity (geographic distance between logins)
   - Device/browser fingerprint changes
   - Failed login ratios
   - IP reputation scoring
   - Login frequency patterns

## 🏗️ Architecture

### Backend (Python)
```
backend/
├── app.py                          # Main Flask application
├── config.py                       # Configuration settings
├── requirements.txt                # Python dependencies
├── models/
│   └── database.py                 # SQLAlchemy database models
└── ml_models/
    ├── feature_engineering.py      # Feature extraction
    ├── anomaly_detector.py         # ML models ensemble
    └── trained_models/             # Saved model files
```

### Frontend (HTML/CSS/JS)
```
frontend/
├── index.html                      # Landing page
├── login.html                      # Login page
├── register.html                   # Registration page
├── dashboard.html                  # User dashboard
├── admin.html                      # Admin dashboard
├── css/
│   └── style.css                   # Comprehensive styling
└── js/
    ├── config.js                   # API configuration
    ├── auth.js                     # Authentication helpers
    ├── login.js                    # Login functionality
    ├── register.js                 # Registration functionality
    ├── dashboard.js                # User dashboard
    └── admin.js                    # Admin dashboard
```

## 🚀 Features

### User Features
- ✅ Secure user registration and authentication
- ✅ Real-time anomaly detection during login
- ✅ Adaptive two-factor authentication (OTP)
- ✅ Personal login history tracking
- ✅ Risk score visualization
- ✅ Security alerts and notifications

### Admin Features
- 📊 System-wide statistics dashboard
- 🚨 Real-time anomaly alerts monitoring
- 👥 User management with risk scores
- 🌐 IP reputation tracking
- 📈 Login pattern analysis
- 🔍 Detailed audit logs

### Security Features
- 🔒 Password hashing with bcrypt
- 🎯 JWT-based session management
- 🚦 Rate limiting and IP blocking
- 🤖 ML-based anomaly detection
- 🔐 Adaptive authentication
- 📝 Comprehensive audit trail

## 🛠️ Setup Instructions

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Modern web browser
- Text editor or IDE

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Initialize the database:**
   ```bash
   python -c "from models.database import init_db; init_db()"
   ```

4. **Start the Flask server:**
   ```bash
   python app.py
   ```

   The backend server will run on `http://localhost:5000`

### Frontend Setup

1. **Open frontend directory:**
   ```bash
   cd frontend
   ```

2. **Option 1: Using Live Server (VS Code)**
   - Install "Live Server" extension in VS Code
   - Right-click on `index.html`
   - Select "Open with Live Server"

3. **Option 2: Using Python HTTP Server**
   ```bash
   python -m http.server 8000
   ```
   Then open `http://localhost:8000` in your browser

4. **Option 3: Direct File Access**
   - Simply open `index.html` in your web browser
   - Note: Some features may require a proper web server

## 📖 Usage Guide

### For Users

1. **Registration:**
   - Navigate to the registration page
   - Fill in your details (username, email, password)
   - Submit to create your account

2. **Login:**
   - Enter your username and password
   - System performs real-time anomaly detection
   - If anomaly detected (medium/high risk):
     - OTP will be sent to your email (shown on screen for demo)
     - Enter OTP to complete login
   - If low risk:
     - Direct login to dashboard

3. **Dashboard:**
   - View your security score
   - Check recent login history
   - Review security alerts
   - Monitor device and location information

### For Administrators

1. **Access Admin Panel:**
   - Navigate to `/admin.html`
   - View system-wide statistics

2. **Monitor Anomalies:**
   - Real-time anomaly alerts
   - Severity levels (Low, Medium, High)
   - Action taken (Allow, Challenge, Block)

3. **User Management:**
   - View all users
   - Monitor risk scores
   - Track login patterns

## 🔧 Configuration

Edit `backend/config.py` to customize:

```python
# Anomaly Detection Thresholds
ANOMALY_THRESHOLD_LOW = 0.3      # Below: Low risk
ANOMALY_THRESHOLD_MEDIUM = 0.6   # Between: Medium risk
ANOMALY_THRESHOLD_HIGH = 0.8     # Above: High risk

# Rate Limiting
MAX_LOGIN_ATTEMPTS = 5           # Max attempts before block
LOGIN_ATTEMPT_WINDOW = 300       # Time window (seconds)

# Adaptive Authentication
ENABLE_ADAPTIVE_AUTH = True      # Enable OTP for anomalies
REQUIRE_OTP_ON_ANOMALY = True    # Force OTP for medium/high risk

# Suspicious Login Hours (0-23)
SUSPICIOUS_LOGIN_HOURS = list(range(0, 6))  # 12 AM to 6 AM

# Login Velocity Threshold
MAX_LOGIN_VELOCITY_KM = 500      # Max km between logins
```

## 📊 API Endpoints

### Authentication
- `POST /api/register` - User registration
- `POST /api/login` - User login with anomaly detection
- `POST /api/verify-otp` - OTP verification

### User
- `GET /api/user/profile` - Get user profile
- `GET /api/user/login-history` - Get login history

### Admin
- `GET /api/admin/anomalies` - Get anomaly alerts
- `GET /api/admin/users` - Get all users
- `GET /api/admin/stats` - Get system statistics

### Health
- `GET /api/health` - System health check

## 🧪 Testing the System

### Test Different Risk Scenarios

1. **Low Risk Login (Normal):**
   - Login from same device and location
   - During normal hours (6 AM - 11 PM)
   - No recent failed attempts

2. **Medium Risk Login:**
   - Login from different device
   - Unusual time (12 AM - 6 AM)
   - Changed browser or OS

3. **High Risk Login:**
   - Rapid logins from different locations
   - Multiple failed attempts
   - Suspicious IP address

### Sample Test Users

Create test users with different patterns:
```python
# User 1: Normal behavior
username: john_doe
email: john@example.com
password: password123

# User 2: Test anomaly detection
username: test_user
email: test@example.com
password: test123
```

## 📈 ML Model Training

The system can be retrained with historical data:

```python
from ml_models.anomaly_detector import AnomalyDetector, ModelTrainer
from models.database import get_session, LoginHistory

# Get training data
session = get_session(engine)
login_history = session.query(LoginHistory).all()

# Prepare training data
X, y = ModelTrainer.prepare_training_data(login_history)

# Train models
detector = AnomalyDetector(Config)
detector.train_models(X, y)

# Save models
detector.save_models()
```

## 🔒 Security Considerations

### Production Deployment Checklist

- [ ] Change `SECRET_KEY` and `JWT_SECRET_KEY` in config
- [ ] Use HTTPS for all communications
- [ ] Implement proper OTP delivery (email/SMS)
- [ ] Add CAPTCHA for high-risk scenarios
- [ ] Set up proper database (PostgreSQL/MySQL)
- [ ] Configure CORS for production domain
- [ ] Enable database backups
- [ ] Implement rate limiting at infrastructure level
- [ ] Set up monitoring and alerting
- [ ] Use environment variables for secrets
- [ ] Implement proper session management
- [ ] Add CSP headers
- [ ] Regular security audits

## 🐛 Troubleshooting

### Backend won't start
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check if port 5000 is available
- Verify Python version (3.8+)

### Frontend can't connect to backend
- Ensure backend is running on `http://localhost:5000`
- Check CORS configuration in `backend/config.py`
- Verify API_BASE_URL in `frontend/js/config.js`

### Models not loading
- Models are initialized with defaults on first run
- Train models with historical data for better accuracy
- Check `backend/ml_models/trained_models/` directory

### OTP not working
- In demo mode, OTP is displayed on screen
- For production, implement email/SMS service
- Check OTP expiration (5 minutes by default)

## 📝 Database Schema

### Users Table
- User credentials and profile
- Risk score tracking
- Account status

### LoginHistory Table
- Complete login attempt logs
- Device and location metadata
- Anomaly scores and features

### AnomalyAlerts Table
- Security alerts and incidents
- Severity levels
- Resolution tracking

### IPReputation Table
- IP address reputation scores
- Failed attempt tracking
- Block status

### OTPVerification Table
- OTP codes and expiration
- Verification status

## 🎓 Research Paper Reference

This implementation is based on the research methodology presented in:
**"Login Anomaly Detection System for Web Apps"**

The system follows the proposed technical architecture and main algorithm workflow from the paper, implementing:
- Real-time behavioral feature extraction
- Ensemble ML model scoring
- Risk-based adaptive authentication
- Continuous learning from user feedback

## 🤝 Contributing

Contributions are welcome! Areas for improvement:
- Additional ML models (LSTM, Autoencoders)
- Advanced geolocation services
- Email/SMS OTP integration
- Enhanced admin analytics
- Mobile app integration
- API rate limiting improvements

## 📄 License

This project is created for educational and research purposes.

## 👥 Authors

- Research Paper Authors: Miss. Shrushti Pawar, Miss. Anisha
- Implementation: Based on research methodology

## 🙏 Acknowledgments

- Shivaji University, Kolhapur
- Prof. N. R. Shinde (Research Guide)
- Department of Computer Science

---

**Note:** This is a demonstration system implementing research concepts. For production use, additional security hardening and infrastructure setup are required.
