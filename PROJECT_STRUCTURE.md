# Project Structure

```
login-anomaly-detection-system/
│
├── Research-Paper-Login-Anamoly.pdf    # Original research paper
│
├── README.md                            # Comprehensive documentation
├── QUICKSTART.md                        # Quick setup guide
├── TECHNICAL.md                         # Technical implementation details
├── start.bat                            # Windows startup script
│
├── backend/                             # Python backend
│   ├── app.py                          # Main Flask application (500+ lines)
│   ├── config.py                       # Configuration settings
│   ├── requirements.txt                # Python dependencies
│   ├── init_database.py                # Database initialization script
│   │
│   ├── models/                         # Database models
│   │   └── database.py                 # SQLAlchemy ORM models
│   │       ├── User                    # User account model
│   │       ├── LoginHistory            # Login tracking model
│   │       ├── AnomalyAlert            # Alert model
│   │       ├── IPReputation            # IP tracking model
│   │       └── OTPVerification         # OTP model
│   │
│   └── ml_models/                      # Machine Learning components
│       ├── feature_engineering.py      # Feature extraction (200+ lines)
│       ├── anomaly_detector.py         # ML ensemble (300+ lines)
│       └── trained_models/             # Saved model files (auto-created)
│
└── frontend/                            # HTML/CSS/JS frontend
    ├── index.html                      # Landing page
    ├── login.html                      # Login page with anomaly detection
    ├── register.html                   # User registration
    ├── dashboard.html                  # User dashboard
    ├── admin.html                      # Admin panel
    │
    ├── css/
    │   └── style.css                   # Comprehensive styling (500+ lines)
    │
    └── js/
        ├── config.js                   # API configuration
        ├── auth.js                     # Authentication helpers
        ├── login.js                    # Login functionality
        ├── register.js                 # Registration functionality
        ├── dashboard.js                # User dashboard
        └── admin.js                    # Admin dashboard

Total Files: 24
Total Lines of Code: ~4000+
```

## File Descriptions

### Documentation Files

**README.md** (300+ lines)
- Complete project overview
- Setup instructions
- Usage guide
- API documentation
- Security considerations
- Troubleshooting guide

**QUICKSTART.md**
- Quick setup guide
- Test credentials
- Common scenarios
- Basic troubleshooting

**TECHNICAL.md** (400+ lines)
- Technical architecture
- Research algorithm implementation
- Feature engineering details
- ML model configurations
- Database schema
- API examples
- Performance optimization

### Backend Files

**app.py** (500+ lines)
- Main Flask application
- All API endpoints
- Authentication logic
- Anomaly detection integration
- Request/response handling
- Error handling

**config.py**
- Application configuration
- Anomaly thresholds
- Rate limiting settings
- Security settings
- Feature engineering parameters

**models/database.py** (300+ lines)
- SQLAlchemy ORM models
- Database initialization
- Model relationships
- Helper methods
- Data validation

**ml_models/feature_engineering.py** (200+ lines)
- Feature extraction logic
- 19 behavioral features
- Geographic calculations
- Device fingerprinting
- Temporal analysis

**ml_models/anomaly_detector.py** (300+ lines)
- ML model ensemble
- Isolation Forest implementation
- One-Class SVM implementation
- Random Forest implementation
- Model training/loading
- Risk score calculation

**init_database.py** (150+ lines)
- Database creation
- Sample data generation
- Test user creation
- Initial setup automation

### Frontend Files

**HTML Pages (5 files)**
- index.html: Landing page with feature overview
- login.html: Login with OTP verification UI
- register.html: User registration form
- dashboard.html: User security dashboard
- admin.html: Admin monitoring panel

**css/style.css** (500+ lines)
- Responsive design
- Modern UI components
- Card layouts
- Form styling
- Table styling
- Alert components
- Loading animations
- Badge system
- Navigation bars
- Utility classes

**JavaScript Files (6 files)**
- config.js: API endpoint configuration
- auth.js: Authentication utilities (200+ lines)
- login.js: Login logic with anomaly handling (150+ lines)
- register.js: Registration logic (80+ lines)
- dashboard.js: User dashboard functionality (100+ lines)
- admin.js: Admin panel functionality (150+ lines)

## Key Features Implemented

### Backend Features
✅ User authentication with bcrypt password hashing
✅ JWT token-based session management
✅ Real-time anomaly detection using ML ensemble
✅ Feature extraction (19 behavioral features)
✅ Adaptive authentication (OTP)
✅ Rate limiting and IP blocking
✅ Comprehensive logging
✅ RESTful API design
✅ CORS support
✅ Database ORM with relationships

### Frontend Features
✅ Responsive design (mobile-friendly)
✅ Modern UI with gradient backgrounds
✅ Interactive forms with validation
✅ Real-time risk visualization
✅ Login history timeline
✅ Admin statistics dashboard
✅ Anomaly alerts table
✅ User management interface
✅ Loading indicators
✅ Alert notifications
✅ Dynamic content rendering

### ML Features
✅ Isolation Forest for unsupervised learning
✅ One-Class SVM for outlier detection
✅ Random Forest for supervised learning
✅ Weighted ensemble voting
✅ Model persistence and loading
✅ Feature standardization
✅ Risk level classification
✅ Model retraining capability

## Research Paper Implementation

### ✅ Implemented from Paper

1. **Multi-Stage Detection Pipeline:**
   - ✅ Login Event Capture
   - ✅ Pre-filtering & Rate Limits
   - ✅ Feature Extraction
   - ✅ Model Scoring
   - ✅ Risk Aggregation
   - ✅ Decision Engine
   - ✅ Adaptive Authentication
   - ✅ Logging & Feedback Loop
   - ✅ Model Retraining capability

2. **Behavioral Features:**
   - ✅ Login time patterns
   - ✅ Login velocity
   - ✅ Device fingerprint changes
   - ✅ Failed login ratios
   - ✅ IP reputation
   - ✅ Geographic location tracking

3. **ML Models:**
   - ✅ Isolation Forest (unsupervised)
   - ✅ One-Class SVM (unsupervised)
   - ✅ Random Forest (supervised)
   - ✅ Ensemble voting

4. **Security Measures:**
   - ✅ Rate limiting
   - ✅ IP blocking
   - ✅ Adaptive authentication
   - ✅ OTP verification
   - ✅ Risk-based decisions

## Technology Stack

### Backend
- **Framework:** Flask 3.0.0
- **Database:** SQLAlchemy 2.0.23 (SQLite for demo, PostgreSQL ready)
- **ML Libraries:** scikit-learn 1.3.2
- **Data Processing:** pandas 2.1.3, numpy 1.26.2
- **Security:** bcrypt 4.1.1, PyJWT 2.8.0
- **User Agent Parsing:** user-agents 2.2.0

### Frontend
- **HTML5** with semantic markup
- **CSS3** with modern features (Grid, Flexbox, Animations)
- **Vanilla JavaScript** (ES6+)
- **No frameworks** for maximum compatibility

### Development Tools
- Python 3.8+
- Any modern text editor/IDE
- Web browser with developer tools

## Database Schema Summary

**5 Main Tables:**
1. users - User accounts (9 columns)
2. login_history - Login logs (23 columns)
3. anomaly_alerts - Security alerts (12 columns)
4. ip_reputation - IP tracking (8 columns)
5. otp_verification - OTP codes (8 columns)

**Total Columns:** 60+
**Relationships:** Fully normalized with foreign keys

## Code Statistics

- **Backend Python:** ~1500 lines
- **Frontend HTML:** ~600 lines
- **Frontend CSS:** ~500 lines
- **Frontend JavaScript:** ~700 lines
- **Documentation:** ~1000 lines
- **Total:** ~4300 lines

## Deployment Ready

✅ Database initialization script
✅ Sample data generator
✅ Automated startup script (Windows)
✅ Requirements file
✅ Configuration management
✅ Error handling
✅ Logging
✅ CORS configuration
✅ Production-ready structure

## Testing Coverage

✅ Sample users created
✅ Test login scenarios
✅ Normal vs. anomalous patterns
✅ OTP flow testing
✅ Admin panel functionality
✅ API endpoints
✅ Error handling

---

**Ready to Use!**

Run `start.bat` (Windows) or follow QUICKSTART.md to get started.
