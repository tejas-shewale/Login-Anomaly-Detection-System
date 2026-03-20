# Data Flow Diagram (DFD)
## Login Anomaly Detection System

# CONTEXT DIAGRAM (Level 0)

```
                                ┌──────────────────────────────────────┐
                                │                                      │
                      ┌─────────┤   LOGIN ANOMALY DETECTION SYSTEM     │◄──────────┐
                      │         │                                      │           │
                      │         └──────────────────────────────────────┘           │
                      │                       ▲         │                          │
    ┌─────────────────┴───┐                   │         │                  ┌───────┴────────┐
    │      USER           │                   │         │                  │  ADMINISTRATOR │
    │  (End User)         │                   │         │                  │   (Security    │
    │                     │                   │         │                  │   Operations)  │
    └──────────┬──────────┘                   │         │                  └───────┬────────┘
               │                              │         │                          │
               │                              │         └──────────────────────────┘
               │                              │
               │                     ┌────────┴────────┐
               │                     │  EMAIL SYSTEM   │
               └────────────────────►│  (External OTP  │
                                     │   Delivery)     │
                                     └─────────────────┘

DATA FLOWS:

USER → SYSTEM:
  - Registration Data (username, email, password, full_name)
  - Login Credentials (username, password)
  - OTP Code (6-digit verification code)
  - Password Change Requests

SYSTEM → USER:
  - Authentication Results (success/failure, JWT token)
  - Dashboard Data (risk score, login history, alerts)
  - OTP Challenge Requests
  - Error Messages

ADMINISTRATOR → SYSTEM:
  - Alert Resolution Actions
  - User Management Commands (block, unblock)
  - IP Blocking/Unblocking
  - Configuration Parameter Updates
  - Threshold Adjustments

SYSTEM → ADMINISTRATOR:
  - System Statistics (user counts, login metrics)
  - Anomaly Alerts (security incidents)
  - Audit Logs
  - User Risk Reports

SYSTEM → EMAIL SYSTEM:
  - OTP Delivery Requests (email address, OTP code)
  - Alert Notifications

EMAIL SYSTEM → SYSTEM:
  - Delivery Confirmations/Failures
```

---

# LEVEL 1 DATA FLOW DIAGRAM

```
                                 ┌──────────────┐
                                 │     USER     │
                                 └──────┬───────┘
                                        │
                          Registration  │  Login         OTP
                             Data       │  Credentials   Code
                                        │
                                        ▼
        ┌───────────────────────────────────────────────────────────┐
        │                                                           │
        │  ┌──────────────┐        ┌──────────────┐               │
        │  │  1.0 USER    │        │  2.0 USER    │               │
        │  │ REGISTRATION │        │ AUTHENTICATION│               │
        │  └──────┬───────┘        └──────┬───────┘               │
        │         │                       │                        │
        │         │ User                  │ Login                  │
        │         │ Record                │ Request                │
        │         │                       │                        │
        │         ▼                       ▼                        │
        │  ┌─────────────┐        ┌──────────────┐               │
        │  │ D1: USERS   │◄───────┤  3.0 FEATURE │               │
        │  │  DATABASE   │  User  │  EXTRACTION  │               │
        │  └─────────────┘  Data  └──────┬───────┘               │
        │         │                      │                        │
        │         │                      │ Feature                │
        │         │                      │ Vector                 │
        │         │                      ▼                        │
        │         │              ┌──────────────┐                 │
        │         │              │  4.0 ANOMALY │                 │
        │         │              │  DETECTION   │                 │
        │         │              │   (ML Models)│                 │
        │         │              └──────┬───────┘                 │
        │         │                     │                         │
        │         │                     │ Anomaly                 │
        │         │                     │ Score                   │
        │         │                     ▼                         │
        │         │              ┌──────────────┐                 │
        │         │              │  5.0 DECISION│                 │
        │         │              │    ENGINE    │                 │
        │         │              └──┬────┬────┬─┘                 │
        │         │                 │    │    │                   │
        │         │          Low    │Med │High│                   │
        │         │          Risk   │Risk│Risk│                   │
        │         │                 │    │    │                   │
        │         │                 │    │    └──────────┐        │
        │         │                 │    │               │        │
        │         │                 │    │  ┌────────────▼─────┐  │
        │         │                 │    │  │  D3: ANOMALY     │  │
        │         │                 │    │  │     ALERTS       │  │
        │         │                 │    │  └──────────────────┘  │
        │         │                 │    │                        │
        │         │                 │    └──────┐                 │
        │         │                 │           │                 │
        │         │                 │    ┌──────▼────────┐        │
        │         │                 │    │  6.0 OTP      │        │
        │         │                 │    │  MANAGEMENT   │        │
        │         │                 │    └──────┬────────┘        │
        │         │                 │           │                 │
        │         │                 │           │ OTP             │
        │         │                 │           │ Record          │
        │         │                 │           ▼                 │
        │         │                 │    ┌─────────────┐          │
        │         │                 │    │ D5: OTP     │          │
        │         │                 │    │ VERIFICATION│          │
        │         │                 │    └─────────────┘          │
        │         │                 │                             │
        │         │                 │                             │
        │  ┌──────▼─────────┐       │                             │
        │  │ D2: LOGIN      │       │                             │
        │  │    HISTORY     │◄──────┘                             │
        │  └────────────────┘                                     │
        │                                                          │
        │  ┌────────────────┐                                     │
        │  │ D4: IP         │◄────────────────────────────────────┤
        │  │   REPUTATION   │  Rate Limit & IP Blocking           │
        │  └────────────────┘                                     │
        │                                                          │
        │  ┌────────────────┐                                     │
        │  │ D6: ML MODELS  │◄────────────────────────────────────┤
        │  │   REPOSITORY   │  Model Loading                      │
        │  └────────────────┘                                     │
        │                                                          │
        └──────────────────────────────────────────────────────────┘
                     │                              │
                     │ Dashboard                    │ Email
                     │ Data                         │ Request
                     ▼                              ▼
              ┌─────────────┐              ┌────────────────┐
              │  7.0        │              │ EMAIL SYSTEM   │
              │ DASHBOARD   │              │                │
              │ SERVICES    │              └────────────────┘
              └──────┬──────┘
                     │
                     │
                     ▼
              ┌─────────────┐
              │  8.0 ADMIN  │◄──────── ADMINISTRATOR
              │  FUNCTIONS  │
              └─────────────┘

```

## PROCESS DESCRIPTIONS

### 1.0 USER REGISTRATION
**Input:** Registration form data (username, email, password, full_name)
**Process:**
- Validate username and email uniqueness
- Check password strength requirements
- Hash password using bcrypt
- Create user record
**Output:** User record to D1 (Users Database)

### 2.0 USER AUTHENTICATION
**Input:** Login credentials (username, password)
**Data Stores:** D1 (Users), D2 (Login History), D4 (IP Reputation)
**Process:**
- Extract client information from HTTP headers
- Check IP reputation and rate limits
- Verify username exists
- Validate password hash
- Retrieve user's historical login data
**Output:** Client info and history to Feature Extraction (3.0)

### 3.0 FEATURE EXTRACTION
**Input:** Current login metadata, Historical login data, IP reputation
**Process:**
- Calculate temporal features (hour, day, weekend, unusual_hour)
- Calculate geographic features (location, velocity, country_change)
- Calculate device features (device_type, browser, os, device_change)
- Calculate behavioral features (login_frequency, failed_ratio, time_interval)
- Create 19-dimensional feature vector
**Output:** Feature vector to Anomaly Detection (4.0)

### 4.0 ANOMALY DETECTION (ML MODELS)
**Input:** Feature vector from Feature Extraction
**Data Stores:** D6 (ML Models Repository)
**Process:**
- Load trained models (Isolation Forest, One-Class SVM, Random Forest)
- Standardize features using saved scaler
- Execute Isolation Forest inference → IF score
- Execute One-Class SVM inference → SVM score
- Execute Random Forest inference → RF score
- Aggregate scores: (IF×0.35 + SVM×0.35 + RF×0.30)
**Output:** Anomaly score (0.0 to 1.0) to Decision Engine (5.0)

### 5.0 DECISION ENGINE
**Input:** Anomaly score from Anomaly Detection
**Process:**
- Classify risk level based on thresholds:
  - Score < 0.3: Low Risk → Allow login
  - 0.3 ≤ Score < 0.8: Medium Risk → Require OTP
  - Score ≥ 0.8: High Risk → Challenge/Block
- Determine appropriate response action
- Create anomaly alert if medium/high risk
**Output:**
- Authentication decision to User Authentication (2.0)
- Alert to D3 (Anomaly Alerts) if applicable
- OTP request to OTP Management (6.0) if challenged

### 6.0 OTP MANAGEMENT
**Input:** OTP request from Decision Engine
**Data Stores:** D5 (OTP Verification)
**Process:**
- Generate 6-digit random OTP code
- Calculate expiration time (5 minutes)
- Store OTP record with user_id, code, expires_at
- Send email via external Email System
**Output:**
- OTP record to D5
- Email request to Email System
- Verification result to User Authentication (2.0)

### 7.0 DASHBOARD SERVICES
**Input:** Dashboard request from User
**Data Stores:** D1 (Users), D2 (Login History), D3 (Anomaly Alerts)
**Process:**
- Retrieve user profile data
- Fetch recent login history
- Fetch user-specific anomaly alerts
- Aggregate and format data for display
**Output:** Dashboard data to User

### 8.0 ADMINISTRATIVE FUNCTIONS
**Input:** Admin requests from Administrator
**Data Stores:** D1, D2, D3, D4 (All databases)
**Process:**
- Generate system-wide statistics
- Retrieve and filter anomaly alerts
- Manage user accounts (block, unblock)
- Manage IP reputation (block, unblock)
- Update configuration parameters
**Output:** Statistics, reports, and confirmations to Administrator

---

# LEVEL 2 DFD: ANOMALY DETECTION PROCESS (4.0)

```
                          Feature Vector
                               │
                               ▼
                    ┌──────────────────┐
                    │   4.1 LOAD AND   │◄────── D6: Scaler Parameters
                    │ SCALE FEATURES   │
                    └─────────┬────────┘
                              │
                              │ Scaled Features
                              │
                    ┌─────────┴────────┐
                    │                  │
                    ▼                  ▼
          ┌─────────────────┐  ┌─────────────────┐
          │ 4.2 ISOLATION   │  │ 4.3 ONE-CLASS   │
          │  FOREST         │  │   SVM           │
          │  INFERENCE      │  │  INFERENCE      │
          └────────┬────────┘  └────────┬────────┘
                   │                    │
                   │ IF Score           │ SVM Score
                   │                    │
          ┌────────▼────────────────────▼────────┐
          │                                      │
          │         ┌───────────────┐            │
          │         │ 4.4 RANDOM    │◄───────────┼─── D6: RF Model
          │         │  FOREST       │            │
          │         │ INFERENCE     │            │
          │         └───────┬───────┘            │
          │                 │                    │
          │                 │ RF Score           │
          │                 │                    │
          │   ┌─────────────▼────────────────┐   │
          │   │  4.5 SCORE AGGREGATION       │◄──┼─── Configuration Weights
          │   │                              │   │     (IF: 0.35, SVM: 0.35,
          │   │  Weighted Average:           │   │      RF: 0.30)
          │   │  (IF×0.35 + SVM×0.35        │   │
          │   │          + RF×0.30)          │   │
          │   └──────────────┬───────────────┘   │
          │                  │                   │
          └──────────────────┼───────────────────┘
                             │
                             │ Final Anomaly Score
                             ▼
                      Decision Engine (5.0)
```

## LEVEL 2 PROCESS DESCRIPTIONS

### 4.1 LOAD AND SCALE FEATURES
**Input:** Raw feature vector (19 features)
**Data Stores:** D6 (Scaler parameters)
**Process:**
- Load StandardScaler parameters (mean, std deviation)
- Normalize features: (feature - mean) / std
**Output:** Scaled feature vector

### 4.2 ISOLATION FOREST INFERENCE
**Input:** Scaled features
**Data Stores:** D6 (IF model)
**Process:**
- Load trained Isolation Forest model
- Compute anomaly score using isolation depth
- Normalize to 0-1 range (higher = more anomalous)
**Output:** IF anomaly score

### 4.3 ONE-CLASS SVM INFERENCE
**Input:** Scaled features
**Data Stores:** D6 (SVM model)
**Process:**
- Load trained One-Class SVM model
- Compute decision function distance from boundary
- Normalize to 0-1 range
**Output:** SVM anomaly score

### 4.4 RANDOM FOREST INFERENCE
**Input:** Scaled features
**Data Stores:** D6 (RF model)
**Process:**
- Load trained Random Forest Classifier
- Compute probability of anomalous class
- Extract probability score
**Output:** RF anomaly score

### 4.5 SCORE AGGREGATION
**Input:** IF score, SVM score, RF score, Configuration weights
**Process:**
- Apply weighted average:
  final_score = (IF_score × 0.35) + (SVM_score × 0.35) + (RF_score × 0.30)
- Clamp result to [0.0, 1.0] range
**Output:** Final aggregated anomaly score

---

# DATA STORE DESCRIPTIONS

## D1: USERS DATABASE
**Contents:** User account information
**Schema:** id, username, email, password_hash, full_name, is_active, is_blocked, created_at, last_login, risk_score
**Access:** Read by authentication, dashboard; Write by registration, authentication updates

## D2: LOGIN HISTORY DATABASE
**Contents:** Complete audit log of all authentication attempts
**Schema:** id, user_id, timestamp, ip_address, location data, device info, success, anomaly_score, behavioral features
**Access:** Read by feature extraction, dashboard, admin; Write by authentication process

## D3: ANOMALY ALERTS DATABASE
**Contents:** Security incident tracking
**Schema:** id, user_id, login_history_id, timestamp, anomaly_type, severity, description, is_resolved, resolution data
**Access:** Read by dashboard, admin; Write by decision engine

## D4: IP REPUTATION DATABASE
**Contents:** IP address reputation scores and blocking status
**Schema:** id, ip_address, reputation_score, is_blocked, failed_attempts, last_seen, country
**Access:** Read by authentication, admin; Write by authentication (failed attempts)

## D5: OTP VERIFICATION DATABASE
**Contents:** Two-factor authentication codes
**Schema:** id, user_id, otp_code, created_at, expires_at, is_used, is_valid, verification_type
**Access:** Read by OTP verification; Write by OTP generation

## D6: ML MODELS REPOSITORY
**Contents:** Trained machine learning models and preprocessing artifacts
**Files:** isolation_forest.pkl, one_class_svm.pkl, random_forest.pkl, scaler.pkl
**Access:** Read by anomaly detection process; Write during model training

---

# DATA FLOW LEGEND

```
→  Data Flow
─  Process Connection
│  Vertical Connection
▼  Direction Indicator
┌─┐ Process Box
└─┘ Process Box Bottom
┌───┐ Data Store
└───┘ Data Store Bottom
```

## Data Flow Types

**External Input Flows:** User registration, login credentials, OTP verification, admin commands
**Internal Processing Flows:** Feature vectors, model scores, risk classifications
**Database Flows:** Reads and writes to persistent storage
**External Output Flows:** Authentication results, dashboard data, email requests
**Control Flows:** Configuration parameters, thresholds, weights

