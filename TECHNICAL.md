# Login Anomaly Detection System - Technical Documentation

## Research Paper Implementation

This document provides technical details about the implementation of the research paper methodology.

## System Architecture

### 1. Backend Architecture (Python/Flask)

#### Core Components:

**A. Database Layer (SQLAlchemy ORM)**
- `User` - User accounts and authentication
- `LoginHistory` - Complete login attempt logs
- `AnomalyAlert` - Security alerts and incidents
- `IPReputation` - IP address reputation tracking
- `OTPVerification` - Two-factor authentication codes

**B. Machine Learning Layer**
- **Feature Engineering Module (`feature_engineering.py`)**
  - Extracts 19 behavioral features from each login
  - Implements research paper's feature extraction methodology
  - Features include: time patterns, device fingerprints, velocity, etc.

- **Anomaly Detection Module (`anomaly_detector.py`)**
  - Ensemble of three ML models:
    * Isolation Forest (unsupervised)
    * One-Class SVM (unsupervised)
    * Random Forest Classifier (supervised)
  - Weighted voting for final risk score
  - Model persistence and retraining capabilities

**C. API Layer (Flask REST API)**
- Authentication endpoints
- User management
- Admin dashboard endpoints
- Real-time anomaly detection integration

### 2. Frontend Architecture (HTML/CSS/JavaScript)

#### Pages:
- `index.html` - Landing page
- `login.html` - Login with anomaly detection
- `register.html` - User registration
- `dashboard.html` - User security dashboard
- `admin.html` - Admin monitoring panel

#### JavaScript Modules:
- `config.js` - API configuration
- `auth.js` - Authentication helpers
- `login.js` - Login logic with OTP handling
- `register.js` - Registration logic
- `dashboard.js` - User dashboard functionality
- `admin.js` - Admin panel functionality

## Research Algorithm Implementation

### Main Workflow (From Research Paper)

```
┌─────────────────────────────────────────────────────────────┐
│ 1. Login Event Capture                                      │
│    - Capture metadata: IP, device, browser, location, time  │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│ 2. Pre-filtering & Rate Limits                              │
│    - IP reputation check                                     │
│    - Rate limiting (5 attempts per 5 minutes)               │
│    - Known-bad signatures blocking                          │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│ 3. Feature Extraction                                        │
│    - 19 behavioral features extracted:                       │
│      • Time patterns (hour, day, weekend, unusual_hour)     │
│      • Device info (device_type, browser, os)               │
│      • Behavioral (velocity, device_change, failed_ratio)   │
│      • IP features (reputation, failed_attempts)            │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│ 4. Model Scoring                                             │
│    - Isolation Forest → anomaly score                        │
│    - One-Class SVM → outlier score                          │
│    - Random Forest → classification probability             │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│ 5. Risk Aggregation                                          │
│    - Weighted ensemble (35% + 35% + 30%)                    │
│    - Final anomaly score: 0.0 (safe) to 1.0 (dangerous)    │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│ 6. Decision Engine                                           │
│    - Score < 0.3 → Low Risk → Allow                         │
│    - 0.3 ≤ Score < 0.8 → Medium Risk → Challenge           │
│    - Score ≥ 0.8 → High Risk → Challenge/Block             │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│ 7. Adaptive Authentication                                   │
│    - Low: Direct access granted                              │
│    - Medium/High: OTP verification required                  │
│    - Log all decisions and outcomes                         │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│ 8. Logging & Feedback Loop                                   │
│    - Store labeled incidents                                 │
│    - Admin review for false positives/negatives             │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│ 9. Model Retraining & Update                                │
│    - Periodic retraining with new data                       │
│    - Update thresholds as threats evolve                    │
└─────────────────────────────────────────────────────────────┘
```

## Feature Engineering Details

### Extracted Features (19 total):

1. **Temporal Features (4):**
   - `hour_of_day` (0-23)
   - `day_of_week` (0-6)
   - `is_weekend` (binary)
   - `unusual_hour` (binary: 1 if 12 AM - 6 AM)

2. **Device Features (3):**
   - `device_type` (0=Other, 1=PC, 2=Mobile, 3=Tablet)
   - `browser_type` (0=Other, 1=Chrome, 2=Firefox, etc.)
   - `os_type` (0=Other, 1=Windows, 2=Mac, etc.)

3. **Behavioral Features (9):**
   - `time_since_last_login` (hours)
   - `login_velocity` (km from last login)
   - `high_velocity` (binary: 1 if > 500 km)
   - `device_changed` (binary)
   - `country_changed` (binary)
   - `failed_login_ratio` (0.0 - 1.0)
   - `failed_attempts_before` (count)
   - `login_frequency_24h` (count)
   - `avg_login_interval` (hours)

4. **IP Features (3):**
   - `ip_reputation_score` (0.0 - 1.0)
   - `ip_failed_attempts` (count)
   - `ip_is_blocked` (binary)

### Feature Calculation Examples:

**Login Velocity:**
```python
def calculate_distance(lat1, lon1, lat2, lon2):
    # Haversine formula
    R = 6371  # Earth radius in km
    dLat = radians(lat2 - lat1)
    dLon = radians(lon2 - lon1)
    a = sin(dLat/2)^2 + cos(lat1) * cos(lat2) * sin(dLon/2)^2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    return R * c
```

**Failed Login Ratio:**
```python
recent_logins = last_10_logins
failed_count = count(login.success == False)
ratio = failed_count / len(recent_logins)
```

## ML Models Configuration

### 1. Isolation Forest
```python
IsolationForest(
    n_estimators=100,      # Number of trees
    contamination=0.1,     # Expected % of anomalies
    random_state=42,       # Reproducibility
    n_jobs=-1             # Use all CPU cores
)
```

### 2. One-Class SVM
```python
OneClassSVM(
    kernel='rbf',          # Radial basis function
    gamma='auto',          # Kernel coefficient
    nu=0.1                # Upper bound on outliers
)
```

### 3. Random Forest Classifier
```python
RandomForestClassifier(
    n_estimators=100,      # Number of trees
    max_depth=10,          # Max tree depth
    random_state=42,       # Reproducibility
    n_jobs=-1,            # Use all CPU cores
    class_weight='balanced' # Handle imbalanced data
)
```

## Risk Score Calculation

### Ensemble Voting:
```python
final_score = (
    isolation_forest_score * 0.35 +
    one_class_svm_score * 0.35 +
    random_forest_score * 0.30
)
```

### Thresholds:
- **Low Risk:** score < 0.3 → Allow login
- **Medium Risk:** 0.3 ≤ score < 0.8 → Require OTP
- **High Risk:** score ≥ 0.8 → Require OTP + Alert admin

## Database Schema

### User Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(200),
    is_active BOOLEAN DEFAULT TRUE,
    is_blocked BOOLEAN DEFAULT FALSE,
    created_at DATETIME,
    last_login DATETIME,
    risk_score FLOAT DEFAULT 0.0
);
```

### Login History Table
```sql
CREATE TABLE login_history (
    id INTEGER PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    timestamp DATETIME NOT NULL,
    ip_address VARCHAR(50),
    country VARCHAR(100),
    city VARCHAR(100),
    latitude FLOAT,
    longitude FLOAT,
    device_type VARCHAR(50),
    browser VARCHAR(100),
    os VARCHAR(100),
    user_agent TEXT,
    success BOOLEAN,
    anomaly_score FLOAT,
    is_anomalous BOOLEAN,
    -- Computed features
    login_velocity FLOAT,
    time_since_last_login FLOAT,
    failed_attempts_before INTEGER,
    device_changed BOOLEAN,
    unusual_hour BOOLEAN
);
```

## API Request/Response Examples

### Login Request
```json
POST /api/login
{
    "username": "john_doe",
    "password": "password123"
}
```

### Login Response (Low Risk)
```json
{
    "message": "Login successful",
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "user": {
        "id": 1,
        "username": "john_doe",
        "email": "john@example.com",
        "risk_score": 0.15
    },
    "risk_level": "low",
    "anomaly_score": 0.15,
    "model_scores": {
        "isolation_forest": 0.12,
        "one_class_svm": 0.18,
        "random_forest": 0.15
    }
}
```

### Login Response (High Risk - OTP Required)
```json
{
    "message": "Additional authentication required",
    "requires_otp": true,
    "otp_sent_to": "john@example.com",
    "risk_level": "high",
    "anomaly_score": 0.87,
    "otp_code": "123456"  // Only in demo mode
}
```

## Security Measures Implemented

1. **Password Security:**
   - Bcrypt hashing (cost factor: 12)
   - No plaintext password storage

2. **Session Management:**
   - JWT tokens with expiration
   - Secure token storage

3. **Rate Limiting:**
   - Max 5 failed attempts per IP per 5 minutes
   - Automatic IP blocking

4. **Input Validation:**
   - SQL injection prevention (ORM)
   - XSS protection
   - CSRF tokens (recommended for production)

5. **Anomaly Detection:**
   - Real-time ML-based detection
   - Adaptive authentication
   - Continuous monitoring

## Performance Considerations

### Database Indexing:
```python
# Recommended indexes for production
CREATE INDEX idx_login_history_user_timestamp 
    ON login_history(user_id, timestamp DESC);
    
CREATE INDEX idx_login_history_ip 
    ON login_history(ip_address);
    
CREATE INDEX idx_anomaly_alerts_user 
    ON anomaly_alerts(user_id, timestamp DESC);
```

### Caching Strategy:
- User profiles in memory
- Recent login history cached
- IP reputation cache
- Model predictions cache

### Scalability:
- Async processing for ML inference
- Background jobs for model retraining
- Load balancing for multiple instances
- Redis for session storage (production)

## Testing Strategy

### Unit Tests:
- Feature extraction accuracy
- Model prediction consistency
- Authentication logic
- API endpoints

### Integration Tests:
- End-to-end login flows
- Anomaly detection pipeline
- OTP verification
- Admin dashboard

### Performance Tests:
- Concurrent login requests
- ML model inference time
- Database query performance
- API response times

## Monitoring & Logging

### Key Metrics to Monitor:
- False positive rate
- False negative rate
- Average anomaly score
- Login success/failure ratio
- OTP verification rate
- Model prediction time

### Logging Levels:
- INFO: Successful operations
- WARNING: Anomalies detected
- ERROR: System failures
- CRITICAL: Security breaches

## Deployment Checklist

- [ ] Update SECRET_KEY and JWT_SECRET_KEY
- [ ] Configure production database (PostgreSQL)
- [ ] Set up HTTPS/SSL
- [ ] Configure email service for OTP
- [ ] Enable proper CORS settings
- [ ] Set up monitoring (Prometheus/Grafana)
- [ ] Configure logging (ELK stack)
- [ ] Implement backup strategy
- [ ] Security audit
- [ ] Load testing
- [ ] Set up CI/CD pipeline

## Future Enhancements

1. **Advanced ML Models:**
   - LSTM for sequence analysis
   - Autoencoders for deep learning
   - Ensemble meta-learning

2. **Additional Features:**
   - Biometric authentication
   - Device fingerprinting
   - Behavioral biometrics
   - Browser fingerprinting

3. **Enhanced Analytics:**
   - Real-time dashboards
   - Predictive analytics
   - Threat intelligence integration
   - Custom reporting

4. **Mobile Support:**
   - Mobile app integration
   - Push notifications
   - Mobile-specific features

---

**Research Paper Reference:**
"Login Anomaly Detection System for Web Apps"
Authors: Miss. Shrushti Pawar, Miss. Anisha
Institution: Shivaji University, Kolhapur
Year: 2025-2026
