# UML DIAGRAMS
## Login Anomaly Detection System

# 1. USE CASE DIAGRAM

```
┌───────────────────────────────────────────────────────────────────────────┐
│                   LOGIN ANOMALY DETECTION SYSTEM                          │
└───────────────────────────────────────────────────────────────────────────┘

    ┌────────────┐
    │    USER    │
    └─────┬──────┘
          │
          │ performs
          │
          ├───────────────► (Register Account)
          │
          │
          ├───────────────► (Login to System) ──── includes ──► (Detect Anomaly) ──┐
          │                           │                                           │
          │                           │                                           │
          │                           │ extends                                   │
          │                           ▼                                           │
          │                    (Verify OTP) ◄──── includes ──── (Generate OTP)    │
          │                           │                                   │       │
          │                           │ includes                          │       │
          │                           │                                   │       │
          ├───────────────► (View Dashboard)                              │       │
          │                                                                │       │
          ├───────────────► (View Login History)                          │       │
          │                                                                │       │
          ├───────────────► (Change Password)                             │       │
          │                                                                │       │
          └───────────────► (Logout)                                      │       │
                                                                           │       │
                                                                           │       │
                                                                           │       │
                                                                           │       │
                                                                           │       │
                                            (Extract Features) ◄─── includes ──────┤
                                                                           │       │
                                                                           │       │
                                            (Score with ML Models) ◄─── includes ──┘
                                                      │
                                                      │
                                            ┌─────────▼─────────┐
                                            │   EMAIL SYSTEM    │
                                            │   (External)      │
                                            └───────────────────┘
                                                      │
                                                      │ performs
                                                      ▼
                                                (Send Email)




    ┌────────────────┐
    │ ADMINISTRATOR  │
    └────────┬───────┘
             │
             │ performs
             │
             ├───────────────► (View System Statistics)
             │
             ├───────────────► (Review Anomaly Alerts)
             │
             ├───────────────► (Resolve Alert)
             │
             ├───────────────► (Manage Users) ────┬──► (Block User)
             │                                    │
             │                                    ├──► (Unblock User)
             │                                    │
             │                                    └──► (View User Details)
             │
             ├───────────────► (Block IP Address)
             │
             ├───────────────► (Unblock IP Address)
             │
             └───────────────► (Configure Thresholds)




    ┌────────────┐
    │   SYSTEM   │
    │ (Automated)│
    └─────┬──────┘
          │
          │ performs
          │
          ├───────────────► (Enforce Rate Limit)
          │
          ├───────────────► (Update IP Reputation)
          │
          └───────────────► (Train ML Models) ◄──── scheduled ──── (System Scheduler)

```

## Use Case Specifications

### UC-001: Register Account
**Actors:** User
**Preconditions:** None
**Main Flow:**
1. User navigates to registration page
2. User enters username, email, password, full name
3. System validates input data
4. System checks username and email uniqueness
5. System hashes password using bcrypt
6. System creates user record in database
7. System returns success message
**Postconditions:** User account created, user can login
**Alternative Flows:**
- 4a. Username already exists → Display error
- 4b. Email already exists → Display error
- 5a. Password too weak → Display requirements

### UC-002: Login to System
**Actors:** User
**Preconditions:** Valid user account exists
**Main Flow:**
1. User enters username and password
2. System extracts client information (IP, device, browser)
3. System verifies credentials
4. System detects anomalies using ML models (UC-010)
5. System classifies risk level
6. If low risk: Generate JWT token, grant access
7. If medium/high risk: Request OTP verification (UC-003)
**Postconditions:** User authenticated, session established
**Includes:** UC-010 (Detect Anomaly)
**Extends:** UC-003 (Verify OTP) - conditional

### UC-003: Verify OTP
**Actors:** User
**Preconditions:** OTP generated and sent to user email
**Main Flow:**
1. User receives OTP via email
2. User enters OTP code
3. System validates OTP code and expiration
4. System marks OTP as used
5. System grants access
**Postconditions:** Additional authentication factor verified
**Includes:** UC-011 (Generate OTP)

### UC-004: View Dashboard
**Actors:** User
**Preconditions:** User authenticated
**Main Flow:**
1. User navigates to dashboard
2. System retrieves user's risk score
3. System retrieves recent login history
4. System retrieves user's anomaly alerts
5. System displays aggregated data
**Postconditions:** User views personal security overview

### UC-005: View Login History
**Actors:** User
**Preconditions:** User authenticated
**Main Flow:**
1. User navigates to login history page
2. System retrieves all login attempts for user
3. System displays list with timestamps, locations, devices
4. User can filter and search history
**Postconditions:** User reviews authentication activity

### UC-006: Change Password
**Actors:** User
**Preconditions:** User authenticated
**Main Flow:**
1. User enters current password and new password
2. System verifies current password
3. System validates new password strength
4. System hashes new password
5. System updates password_hash in database
**Postconditions:** Password updated

### UC-007: View System Statistics
**Actors:** Administrator
**Preconditions:** Administrator authenticated
**Main Flow:**
1. Admin navigates to statistics dashboard
2. System aggregates user counts
3. System calculates login metrics
4. System computes anomaly detection rates
5. System displays statistical overview
**Postconditions:** Admin views system health metrics

### UC-008: Review Anomaly Alerts
**Actors:** Administrator
**Preconditions:** Administrator authenticated
**Main Flow:**
1. Admin navigates to alerts page
2. System retrieves unresolved anomaly alerts
3. System displays alerts ordered by severity and time
4. Admin can filter by severity, user, date range
**Postconditions:** Admin views security incidents

### UC-009: Resolve Alert
**Actors:** Administrator
**Preconditions:** Administrator authenticated, alert exists
**Main Flow:**
1. Admin selects an alert
2. Admin reviews alert details
3. Admin marks alert as resolved
4. Admin adds resolution notes
5. System updates alert with resolution timestamp
**Postconditions:** Alert marked as resolved

### UC-010: Detect Anomaly (Automated)
**Actors:** System (triggered by login attempt)
**Preconditions:** Login credentials verified
**Main Flow:**
1. Extract behavioral features (UC-011)
2. Score with ML models (UC-012)
3. Aggregate scores using weighted ensemble
4. Return anomaly score
**Postconditions:** Anomaly score computed
**Includes:** UC-011 (Extract Features), UC-012 (Score with ML Models)

### UC-011: Extract Features (Automated)
**Actors:** System
**Preconditions:** Login metadata available
**Main Flow:**
1. Calculate temporal features (hour, day, unusual_hour)
2. Calculate geographic features (location, velocity)
3. Calculate device features (device_type, browser, OS)
4. Calculate behavioral features (frequency, failed_ratio)
5. Create 19-dimensional feature vector
**Postconditions:** Feature vector generated

### UC-012: Score with ML Models (Automated)
**Actors:** System
**Preconditions:** Feature vector available, models trained
**Main Flow:**
1. Load Isolation Forest model
2. Load One-Class SVM model
3. Load Random Forest model
4. Load StandardScaler
5. Standardize features
6. Execute IF inference → IF score
7. Execute SVM inference → SVM score
8. Execute RF inference → RF score
9. Aggregate: (IF×0.35 + SVM×0.35 + RF×0.30)
**Postconditions:** Anomaly score computed

### UC-013: Generate OTP (Automated)
**Actors:** System
**Preconditions:** Medium/high risk login detected
**Main Flow:**
1. Generate 6-digit random code
2. Calculate expiration time (5 minutes from now)
3. Store OTP record in database
4. Send OTP via email (UC-014)
**Postconditions:** OTP generated and sent
**Includes:** UC-014 (Send Email)

### UC-014: Send Email (External)
**Actors:** Email System
**Preconditions:** Email request from system
**Main Flow:**
1. Receive email request with recipient and content
2. Queue email for delivery
3. Send email via SMTP
4. Return delivery confirmation
**Postconditions:** Email delivered to user

### UC-015: Manage Users
**Actors:** Administrator
**Preconditions:** Administrator authenticated
**Main Flow:**
1. Admin searches for user
2. System displays user details
3. Admin can block/unblock user
4. Admin can view user's login history
5. Admin can view user's risk score
**Postconditions:** User account managed
**Sub-use cases:** Block User, Unblock User, View User Details

### UC-016: Block IP Address
**Actors:** Administrator
**Preconditions:** Administrator authenticated
**Main Flow:**
1. Admin enters IP address
2. System checks if IP exists in reputation table
3. System sets is_blocked = True
4. System adds administrative notes
**Postconditions:** IP address blocked from login attempts

### UC-017: Configure Thresholds
**Actors:** Administrator
**Preconditions:** Administrator authenticated
**Main Flow:**
1. Admin navigates to configuration page
2. System displays current thresholds
3. Admin adjusts anomaly score thresholds
4. Admin adjusts rate limits
5. Admin adjusts model weights
6. System validates and saves configuration
**Postconditions:** System behavior updated

---

# 2. CLASS DIAGRAM

```
┌─────────────────────────────────────────┐
│              <<entity>>                 │
│                 User                    │
├─────────────────────────────────────────┤
│ - id: int                               │
│ - username: str                         │
│ - email: str                            │
│ - password_hash: str                    │
│ - full_name: str                        │
│ - is_active: bool                       │
│ - is_blocked: bool                      │
│ - created_at: datetime                  │
│ - last_login: datetime                  │
│ - risk_score: float                     │
├─────────────────────────────────────────┤
│ + set_password(password: str): void     │
│ + check_password(password: str): bool   │
│ + to_dict(): dict                       │
└─────────────────┬───────────────────────┘
                  │ 1
                  │ has
                  │
                  │ N
                  ▼
┌─────────────────────────────────────────┐
│              <<entity>>                 │
│            LoginHistory                 │
├─────────────────────────────────────────┤
│ - id: int                               │
│ - user_id: int                          │
│ - timestamp: datetime                   │
│ - ip_address: str                       │
│ - country: str                          │
│ - city: str                             │
│ - latitude: float                       │
│ - longitude: float                      │
│ - device_type: str                      │
│ - browser: str                          │
│ - os: str                               │
│ - user_agent: str                       │
│ - success: bool                         │
│ - failure_reason: str                   │
│ - anomaly_score: float                  │
│ - is_anomalous: bool                    │
│ - authentication_method: str            │
│ - session_id: str                       │
│ - login_velocity: float                 │
│ - time_since_last_login: float          │
│ - failed_attempts_before: int           │
│ - device_changed: bool                  │
│ - unusual_hour: bool                    │
├─────────────────────────────────────────┤
│ + to_dict(): dict                       │
└─────────────────────────────────────────┘


┌─────────────────────────────────────────┐
│              <<entity>>                 │
│           AnomalyAlert                  │
├─────────────────────────────────────────┤
│ - id: int                               │
│ - user_id: int                          │
│ - login_history_id: int                 │
│ - timestamp: datetime                   │
│ - anomaly_type: str                     │
│ - severity: str                         │
│ - anomaly_score: float                  │
│ - description: str                      │
│ - action_taken: str                     │
│ - is_resolved: bool                     │
│ - resolved_at: datetime                 │
│ - resolved_by: str                      │
│ - notes: str                            │
├─────────────────────────────────────────┤
│ + to_dict(): dict                       │
│ + resolve(admin_name: str): void        │
└─────────────────────────────────────────┘
         ▲
         │ references
         │ N : 1
         │
         └─────────────────────────────────┐


┌─────────────────────────────────────────┐
│              <<entity>>                 │
│           IPReputation                  │
├─────────────────────────────────────────┤
│ - id: int                               │
│ - ip_address: str                       │
│ - reputation_score: float               │
│ - is_blocked: bool                      │
│ - failed_attempts: int                  │
│ - last_seen: datetime                   │
│ - country: str                          │
│ - notes: str                            │
├─────────────────────────────────────────┤
│ + to_dict(): dict                       │
│ + increment_failed(): void              │
│ + block(): void                         │
│ + unblock(): void                       │
└─────────────────────────────────────────┘


┌─────────────────────────────────────────┐
│              <<entity>>                 │
│         OTPVerification                 │
├─────────────────────────────────────────┤
│ - id: int                               │
│ - user_id: int                          │
│ - otp_code: str                         │
│ - created_at: datetime                  │
│ - expires_at: datetime                  │
│ - is_used: bool                         │
│ - is_valid: bool                        │
│ - verification_type: str                │
├─────────────────────────────────────────┤
│ + to_dict(): dict                       │
│ + is_expired(): bool                    │
│ + mark_used(): void                     │
└─────────────────────────────────────────┘


┌─────────────────────────────────────────┐
│            <<service>>                  │
│         FeatureExtractor                │
├─────────────────────────────────────────┤
│ - config: Config                        │
│ - suspicious_hours: List[int]           │
├─────────────────────────────────────────┤
│ + __init__(config: Config)              │
│ + extract_features(login_data: dict,    │
│     user_history: List, db): dict       │
│ - _calculate_distance(lat1, lon1,       │
│     lat2, lon2): float                  │
│ - _encode_device_type(device: str): int │
│ - _encode_browser(browser: str): int    │
│ - _encode_os(os: str): int              │
└─────────────────────────────────────────┘
                  │ uses
                  ▼
┌─────────────────────────────────────────┐
│          <<configuration>>              │
│               Config                    │
├─────────────────────────────────────────┤
│ + SECRET_KEY: str                       │
│ + SQLALCHEMY_DATABASE_URI: str          │
│ + JWT_SECRET_KEY: str                   │
│ + JWT_ACCESS_TOKEN_EXPIRES: timedelta   │
│ + MAX_LOGIN_ATTEMPTS: int               │
│ + ANOMALY_THRESHOLD_LOW: float          │
│ + ANOMALY_THRESHOLD_HIGH: float         │
│ + MODEL_PATH: str                       │
│ + MAX_LOGIN_VELOCITY_KM: int            │
│ + SUSPICIOUS_LOGIN_HOURS: List[int]     │
│ + CORS_ORIGINS: List[str]               │
└─────────────────────────────────────────┘
                  ▲
                  │ uses
                  │
┌─────────────────────────────────────────┐
│            <<service>>                  │
│         AnomalyDetector                 │
├─────────────────────────────────────────┤
│ - config: Config                        │
│ - isolation_forest: IsolationForest     │
│ - random_forest: RandomForestClassifier │
│ - one_class_svm: OneClassSVM            │
│ - scaler: StandardScaler                │
│ - is_trained: bool                      │
│ - model_path: str                       │
├─────────────────────────────────────────┤
│ + __init__(config: Config)              │
│ + train_models(X_train, y_train):       │
│     AnomalyDetector                     │
│ + predict_anomaly_score(X): (float, dict)│
│ + save_models(): void                   │
│ + load_models(): void                   │
│ - _normalize_if_score(score): float     │
│ - _normalize_svm_score(score): float    │
│ - _classify_severity(score): str        │
└─────────────────────────────────────────┘
           │  contains          │  contains          │  contains
           ▼                    ▼                    ▼
┌───────────────────┐ ┌───────────────────┐ ┌───────────────────┐
│<<sklearn>>        │ │<<sklearn>>        │ │<<sklearn>>        │
│ IsolationForest   │ │RandomForestClass  │ │  OneClassSVM      │
├───────────────────┤ ├───────────────────┤ ├───────────────────┤
│+ fit(X)           │ │+ fit(X, y)        │ │+ fit(X)           │
│+ predict(X)       │ │+ predict(X)       │ │+ predict(X)       │
│+ score_samples(X) │ │+ predict_proba(X) │ │+ decision_function│
└───────────────────┘ └───────────────────┘ └───────────────────┘


┌─────────────────────────────────────────┐
│            <<controller>>               │
│            FlaskApp                     │
├─────────────────────────────────────────┤
│ - config: Config                        │
│ - feature_extractor: FeatureExtractor   │
│ - anomaly_detector: AnomalyDetector     │
│ - db_session: Session                   │
├─────────────────────────────────────────┤
│ + register(): Response                  │
│ + login(): Response                     │
│ + verify_otp(): Response                │
│ + get_dashboard(): Response             │
│ + get_admin_stats(): Response           │
│ + resolve_alert(alert_id): Response     │
│ + block_user(user_id): Response         │
│ - get_client_info(request): dict        │
│ - get_geolocation(ip): dict             │
│ - check_rate_limit(ip, db): (bool, str) │
│ - generate_otp(): str                   │
│ - create_access_token(user_id, username)│
│     : str                               │
│ - verify_token(token): dict             │
└─────────────────────────────────────────┘
           │ uses    │ uses       │ uses
           │         │            │
           ▼         ▼            ▼
    FeatureExtractor   AnomalyDetector   Database Entities
```

## Class Relationships

### Associations
- **User → LoginHistory:** 1:N (One user has many login history records)
- **User → AnomalyAlert:** 1:N (One user has many anomaly alerts)
- **User → OTPVerification:** 1:N (One user has many OTP records)
- **LoginHistory → AnomalyAlert:** 1:0..1 (One login may have zero or one alert)

### Dependencies
- **FlaskApp → FeatureExtractor:** Uses for feature extraction
- **FlaskApp → AnomalyDetector:** Uses for anomaly detection
- **FlaskApp → All Entities:** Creates, reads, updates entities
- **FeatureExtractor → Config:** Reads configuration
- **AnomalyDetector → Config:** Reads configuration
- **AnomalyDetector → IsolationForest:** Contains and uses
- **AnomalyDetector → RandomForestClassifier:** Contains and uses
- **AnomalyDetector → OneClassSVM:** Contains and uses
- **AnomalyDetector → StandardScaler:** Contains and uses for preprocessing

### Composition
- **AnomalyDetector ◆── IsolationForest:** Detector owns the IF model
- **AnomalyDetector ◆── RandomForestClassifier:** Detector owns the RF model
- **AnomalyDetector ◆── OneClassSVM:** Detector owns the SVM model
- **AnomalyDetector ◆── StandardScaler:** Detector owns the scaler

---

# 3. SEQUENCE DIAGRAM - Login Process with Medium Risk

```
  User     LoginPage    Flask API    Database   FeatureExtractor  AnomalyDetector  EmailSystem
   │           │            │            │              │                │              │
   │ Enter     │            │            │              │                │              │
   │credentials│            │            │              │                │              │
   ├──────────►│            │            │              │                │              │
   │           │            │            │              │                │              │
   │           │ POST       │            │              │                │              │
   │           │ /api/login │            │              │                │              │
   │           ├───────────►│            │              │                │              │
   │           │            │            │              │                │              │
   │           │            │ get_client_info(request)  │                │              │
   │           │            ├──────────► │              │                │              │
   │           │            │            │              │                │              │
   │           │            │ SELECT user WHERE username │                │              │
   │           │            ├───────────►│              │                │              │
   │           │            │◄───────────┤              │                │              │
   │           │            │ User record│              │                │              │
   │           │            │            │              │                │              │
   │           │            │ check_password(password)  │                │              │
   │           │            ├──────────► │              │                │              │
   │           │            │◄───────────┤              │                │              │
   │           │            │ Valid: True│              │                │              │
   │           │            │            │              │                │              │
   │           │            │ SELECT login_history      │                │              │
   │           │            ├───────────►│              │                │              │
   │           │            │◄───────────┤              │                │              │
   │           │            │ History    │              │                │              │
   │           │            │            │              │                │              │
   │           │            │ extract_features(data, history)            │              │
   │           │            ├──────────────────────────►│                │              │
   │           │            │            │              │                │              │
   │           │            │            │              │ Calculate 19   │              │
   │           │            │            │              │ features       │              │
   │           │            │            │              ├───────────────►│              │
   │           │            │◄──────────────────────────┤                │              │
   │           │            │ Feature vector (19 dims)  │                │              │
   │           │            │            │              │                │              │
   │           │            │ predict_anomaly_score(features)            │              │
   │           │            ├───────────────────────────────────────────►│              │
   │           │            │            │              │                │              │
   │           │            │            │              │                │ Load models  │
   │           │            │            │              │                │ & scaler     │
   │           │            │            │              │                ├─────────────►│
   │           │            │            │              │                │              │
   │           │            │            │              │                │ IF.predict() │
   │           │            │            │              │                ├─────────────►│
   │           │            │            │              │                │ SVM.predict()│
   │           │            │            │              │                ├─────────────►│
   │           │            │            │              │                │ RF.predict() │
   │           │            │            │              │                ├─────────────►│
   │           │            │            │              │                │              │
   │           │            │            │              │                │ Aggregate    │
   │           │            │            │              │                │ scores       │
   │           │            │            │              │                ├─────────────►│
   │           │            │◄───────────────────────────────────────────┤              │
   │           │            │ anomaly_score=0.65 (MEDIUM RISK)           │              │
   │           │            │            │              │                │              │
   │           │            │ Classify risk: MEDIUM (0.3 ≤ score < 0.8)  │              │
   │           │            ├──────────► │              │                │              │
   │           │            │            │              │                │              │
   │           │            │ generate_otp()            │                │              │
   │           │            ├──────────► │              │                │              │
   │           │            │◄───────────┤              │                │              │
   │           │            │ OTP: 123456│              │                │              │
   │           │            │            │              │                │              │
   │           │            │ INSERT INTO otp_verification              │              │
   │           │            ├───────────►│              │                │              │
   │           │            │◄───────────┤              │                │              │
   │           │            │ Success    │              │                │              │
   │           │            │            │              │                │              │
   │           │            │ Send OTP email            │                │              │
   │           │            ├───────────────────────────────────────────────────────────►│
   │           │            │◄───────────────────────────────────────────────────────────┤
   │           │            │ Email queued              │                │              │
   │           │            │            │              │                │              │
   │           │            │ INSERT INTO login_history (success=false)  │              │
   │           │            ├───────────►│              │                │              │
   │           │            │◄───────────┤              │                │              │
   │           │            │            │              │                │              │
   │           │            │ INSERT INTO anomaly_alert (severity='medium')            │
   │           │            ├───────────►│              │                │              │
   │           │            │◄───────────┤              │                │              │
   │           │            │            │              │                │              │
   │           │◄───────────┤            │              │                │              │
   │◄──────────┤ {otp_required: true,   │              │                │              │
   │           │  message: "Check email"}              │                │              │
   │           │            │            │              │                │              │
   │ Display   │            │            │              │                │              │
   │ OTP form  │            │            │              │                │              │
   ├──────────►│            │            │              │                │              │
   │           │            │            │              │                │              │
   │ Enter OTP │            │            │              │                │              │
   ├──────────►│            │            │              │                │              │
   │           │            │            │              │                │              │
   │           │ POST       │            │              │                │              │
   │           │ /api/verify-otp        │              │                │              │
   │           ├───────────►│            │              │                │              │
   │           │            │            │              │                │              │
   │           │            │ SELECT otp WHERE user_id  │                │              │
   │           │            ├───────────►│              │                │              │
   │           │            │◄───────────┤              │                │              │
   │           │            │ OTP record │              │                │              │
   │           │            │            │              │                │              │
   │           │            │ Validate OTP & expiration │                │              │
   │           │            ├──────────► │              │                │              │
   │           │            │            │              │                │              │
   │           │            │ UPDATE otp SET is_used=true               │              │
   │           │            ├───────────►│              │                │              │
   │           │            │◄───────────┤              │                │              │
   │           │            │            │              │                │              │
   │           │            │ create_access_token()     │                │              │
   │           │            ├──────────► │              │                │              │
   │           │            │◄───────────┤              │                │              │
   │           │            │ JWT token  │              │                │              │
   │           │            │            │              │                │              │
   │           │            │ UPDATE login_history SET success=true     │              │
   │           │            ├───────────►│              │                │              │
   │           │            │◄───────────┤              │                │              │
   │           │            │            │              │                │              │
   │           │◄───────────┤            │              │                │              │
   │◄──────────┤ {success: true,        │              │                │              │
   │           │  token: "jwt..."}      │              │                │              │
   │           │            │            │              │                │              │
   │           │ Store token│            │              │                │              │
   │           │ Redirect to│            │              │                │              │
   │           │ dashboard  │            │              │                │              │
   │           │            │            │              │                │              │
```

---

# 4. ACTIVITY DIAGRAM - Complete Anomaly Detection Workflow

```
                              [START]
                                 │
                                 ▼
                    ┌────────────────────────┐
                    │  Receive Login Request │
                    └────────────┬───────────┘
                                 │
                                 ▼
                    ┌────────────────────────┐
                    │ Extract Client Info    │
                    │ (IP, Device, Browser)  │
                    └────────────┬───────────┘
                                 │
                                 ▼
                         ◇─────────────◇
                       ╱   IP Blocked?   ╲
                      ╱                   ╲
                     ◇─────────────────────◇
                     │ YES                 │ NO
                     │                     │
                     ▼                     ▼
          ┌──────────────────┐    ┌───────────────────┐
          │ Return Error:    │    │ Check Rate Limit  │
          │ "IP Blocked"     │    │ for IP Address    │
          └────────┬─────────┘    └─────────┬─────────┘
                   │                        │
                   │                        ▼
                   │              ◇───────────────◇
                   │            ╱ Rate Limit      ╲
                   │           ╱   Exceeded?       ╲
                   │          ◇─────────────────────◇
                   │          │ YES                 │ NO
                   │          │                     │
                   │          ▼                     ▼
                   │ ┌─────────────────┐   ┌──────────────────┐
                   │ │ Block IP        │   │ Retrieve User    │
                   │ │ Update IP Repo  │   │ Record           │
                   │ └────────┬────────┘   └────────┬─────────┘
                   │          │                     │
                   │          ▼                     ▼
                   │ ┌─────────────────┐     ◇──────────────◇
                   │ │ Return Error:   │   ╱  User Exists?   ╲
                   │ │ "Too Many       │  ╱                   ╲
                   │ │  Attempts"      │ ◇─────────────────────◇
                   │ └────────┬────────┘ │ NO                  │ YES
                   │          │          │                     │
                   │          │          ▼                     ▼
                   │          │ ┌─────────────────┐  ┌────────────────┐
                   │          │ │ Log Failed      │  │ Verify Password│
                   │          │ │ Attempt         │  │ Hash           │
                   │          │ └────────┬────────┘  └────────┬───────┘
                   │          │          │                    │
                   │          │          │                    ▼
                   │          │          │             ◇──────────────◇
                   │          │          │           ╱  Password      ╲
                   │          │          │          ╱    Correct?      ╲
                   │          │          │         ◇─────────────────────◇
                   │          │          │         │ NO                  │ YES
                   │          │          │         │                     │
                   │          │          │         ▼                     ▼
                   │          │          │ ┌─────────────────┐  ┌───────────────┐
                   │          │          │ │ Increment Failed│  │ Retrieve User │
                   │          │          │ │ Counter         │  │ Login History │
                   │          │          │ │ Update IP Repo  │  └───────┬───────┘
                   │          │          │ └────────┬────────┘          │
                   │          │          │          │                   │
                   │          │          └──────────┘                   │
                   │          │                     │                   │
                   │          │                     ▼                   ▼
                   │          │          ┌───────────────────┐ ┌────────────────┐
                   │          │          │ Return Error:     │ │ [FORK: Parallel│
                   │          │          │ "Invalid Creds"   │ │  Feature       │
                   │          │          └─────────┬─────────┘ │  Extraction]   │
                   │          │                    │           └────┬───────────┘
                   │          │                    │                │
                   │          └────────────────────┘                │
                   │                               │                │
                   │                               │     ┌──────────┼──────────┐
                   │                               │     │          │          │
                   │                               │     ▼          ▼          ▼
                   │                               │  ┌────┐    ┌────┐    ┌────┐
                   │                               │  │Temp│    │Geo │    │Dev │
                   │                               │  │oral│    │grap│    │ice │
                   │                               │  │    │    │hic │    │    │
                   │                               │  └─┬──┘    └─┬──┘    └─┬──┘
                   │                               │    │         │         │
                   │                               │    │    ┌────▼────┐    │
                   │                               │    │    │Behavior │    │
                   │                               │    │    │al Feats │    │
                   │                               │    │    └────┬────┘    │
                   │                               │    │         │         │
                   │                               │    └─────────┼─────────┘
                   │                               │              │
                   │                               │              ▼
                   │                               │      ┌───────────────┐
                   │                               │      │ [JOIN:        │
                   │                               │      │  Combine      │
                   │                               │      │  Features]    │
                   │                               │      └───────┬───────┘
                   │                               │              │
                   │                               │              ▼
                   │                               │    ┌──────────────────┐
                   │                               │    │ Create Feature   │
                   │                               │    │ Vector (19 dims) │
                   │                               │    └────────┬─────────┘
                   │                               │             │
                   │                               │             ▼
                   │                               │    ┌──────────────────┐
                   │                               │    │ Load ML Models   │
                   │                               │    │ and Scaler       │
                   │                               │    └────────┬─────────┘
                   │                               │             │
                   │                               │             ▼
                   │                               │    ┌──────────────────┐
                   │                               │    │ Standardize      │
                   │                               │    │ Features         │
                   │                               │    └────────┬─────────┘
                   │                               │             │
                   │                               │             │
                   │                               │    ┌────────┼─────────┐
                   │                               │    │        │         │
                   │                               │    ▼        ▼         ▼
                   │                               │ ┌────┐  ┌────┐   ┌────┐
                   │                               │ │ IF │  │SVM │   │ RF │
                   │                               │ │Pred│  │Pred│   │Pred│
                   │                               │ └─┬──┘  └─┬──┘   └─┬──┘
                   │                               │   │       │        │
                   │                               │   └───────┼────────┘
                   │                               │           │
                   │                               │           ▼
                   │                               │  ┌─────────────────┐
                   │                               │  │ Weighted        │
                   │                               │  │ Aggregation:    │
                   │                               │  │ IF×0.35 +       │
                   │                               │  │ SVM×0.35 +      │
                   │                               │  │ RF×0.30         │
                   │                               │  └────────┬────────┘
                   │                               │           │
                   │                               │           ▼
                   │                               │  ┌─────────────────┐
                   │                               │  │ Compute Final   │
                   │                               │  │ Anomaly Score   │
                   │                               │  └────────┬────────┘
                   │                               │           │
                   │                               │           ▼
                   │                               │  ┌─────────────────┐
                   │                               │  │ Log Login       │
                   │                               │  │ Attempt with    │
                   │                               │  │ Score           │
                   │                               │  └────────┬────────┘
                   │                               │           │
                   │                               │           ▼
                   │                               │    ◇──────────────◇
                   │                               │  ╱  Anomaly Score? ╲
                   │                               │ ╱ (Risk Level)     ╲
                   │                               │◇────────────────────◇
                   │                               │ │          │        │
                   │                               │ │          │        │
                   │                          <0.3 │ │ 0.3-0.8  │ ≥0.8  │
                   │                       LOW RISK│ │MED RISK  │HIGH R │
                   │                               ▼ ▼          ▼       ▼
                   │                      ┌──────────┐ ┌────────┐ ┌──────┐
                   │                      │Generate  │ │Generate│ │Create│
                   │                      │JWT Token │ │OTP Code│ │Alert │
                   │                      └────┬─────┘ └───┬────┘ └──┬───┘
                   │                           │           │         │
                   │                           │           ▼         ▼
                   │                           │      ┌────────┐┌────────┐
                   │                           │      │Store   ││Notify  │
                   │                           │      │OTP in  ││Admins  │
                   │                           │      │Database││        │
                   │                           │      └───┬────┘└────┬───┘
                   │                           │          │          │
                   │                           │          ▼          │
                   │                           │     ┌────────┐      │
                   │                           │     │Send OTP│      │
                   │                           │     │via     │      │
                   │                           │     │Email   │      │
                   │                           │     └───┬────┘      │
                   │                           │         │           │
                   │                           │         ▼           │
                   │                           │   ┌──────────┐      │
                   │                           │   │Create    │      │
                   │                           │   │Anomaly   │      │
                   │                           │   │Alert     │      │
                   │                           │   │(Medium)  │      │
                   │                           │   └────┬─────┘      │
                   │                           │        │            │
                   │                           │        ▼            ▼
                   │                           │  ┌───────────┐┌─────────┐
                   │                           │  │Return OTP ││Update IP│
                   │                           │  │Required   ││Reputation│
                   │                           │  │Response   │└────┬────┘
                   │                           │  └─────┬─────┘     │
                   │                           │        │           │
                   │                           │        │           ▼
                   │                           │        │    ◇──────────◇
                   │                           │        │  ╱  Block      ╲
                   │                           │        │ ╱   Account?    ╲
                   │                           │        │◇────────────────◇
                   │                           │        │ │YES          │NO
                   │                           │        │ │             │
                   │                           │        │ ▼             ▼
                   │                           │        │┌────┐    ┌────────┐
                   │                           │        ││Mark│    │Return  │
                   │                           │        ││User│    │Challen-│
                   │                           │        ││Bloc│    │ge Reqd │
                   │                           │        │└──┬─┘    └───┬────┘
                   │                           │        │   │          │
                   │                           │        │   └──────────┘
                   │                           │        │        │
                   └───────────────────────────┼────────┼────────┘
                                               │        │
                                               ▼        ▼
                                            [  END  ]
```

## Activity Diagram Legend
- **[START]** - Entry point
- **[END]** - Exit point
- **Rectangle** - Activity/Process
- **Diamond ◇** - Decision point
- **[FORK]** - Parallel split
- **[JOIN]** - Parallel merge
- **Arrow →** - Control flow

