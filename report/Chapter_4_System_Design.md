# CHAPTER 4
# SYSTEM DESIGN

## 4.1 System Architecture

The Login Anomaly Detection System is built using a three-tier architecture that separates concerns into distinct layers: the presentation layer (frontend), the application layer (backend), and the data layer (database). This architectural pattern promotes modularity, maintainability, and scalability by isolating user interface logic from business rules and data persistence.

### 4.1.1 Three-Tier Architecture Overview

The three-tier architecture provides clear separation of responsibilities, enabling independent evolution of each layer without requiring changes to others. The presentation layer handles user interaction, the application layer implements business logic and security controls, and the data layer manages persistent storage and data integrity. Communication between layers follows well-defined interfaces using HTTP REST APIs between frontend and backend, and SQL through an ORM between backend and database.

**Presentation Layer (Frontend):**

The presentation layer consists of five primary HTML pages providing user interfaces for different application functions. The landing page (index.html) serves as the entry point, presenting the system overview and navigation to authentication pages. The login page (login.html) provides credential input forms and handles authentication responses including OTP challenges. The registration page (register.html) enables new user account creation with client-side validation. The user dashboard (dashboard.html) displays personalized security information including risk scores, login history, and security alerts. The admin dashboard (admin.html) provides comprehensive system monitoring with statistics, alert management, user administration, and IP reputation controls.

JavaScript modules implement client-side logic with clear separation of concerns. The auth.js module manages authentication state including JWT token storage, session validation, and automatic logout on token expiration. The login.js module handles login form submission, OTP verification workflows, and error presentation. The register.js module implements registration form validation and account creation. The dashboard.js module fetches and displays user security data including login history visualization and risk score presentation. The admin.js module implements administrative functions including alert management, user administration, system statistics display, and IP reputation control.

CSS styling (style.css) provides responsive design supporting desktop and mobile viewports. The modern interface uses a consistent color scheme with professional aesthetics, clear typography, and intuitive layouts. Responsive breakpoints ensure usability across device sizes from smartphones to desktop monitors.

**Application Layer (Backend):**

The application layer implements core business logic using Python and Flask framework. The main application file (app.py) defines RESTful API endpoints handling authentication, user management, anomaly detection, and administrative functions. The backend processes incoming requests, validates inputs, coordinates with machine learning models, updates database state, and returns structured JSON responses.

The machine learning pipeline consists of two primary modules working in concert. The feature engineering module (ml_models/feature_engineering.py) implements the FeatureExtractor class responsible for computing the nineteen behavioral features from raw login metadata. This includes temporal calculations (hour of day, day of week, unusual hour detection), geographic analysis (location extraction, velocity calculation, country change detection), device fingerprinting (browser, OS, device type encoding), and behavioral pattern analysis (login frequency, failed attempt ratios, device change detection). The anomaly detection module (ml_models/anomaly_detector.py) implements the AnomalyDetector class encapsulating the ensemble of Isolation Forest, One-Class SVM, and Random Forest models. This module handles model training, persistence (saving/loading trained models), feature scaling, inference execution, score aggregation, and severity classification.

The configuration module (config.py) centralizes system parameters including security settings (secret keys, JWT expiration), database connection strings, anomaly detection thresholds, rate limiting parameters, and CORS policies. Centralized configuration enables environment-specific customization without code changes, supporting development, testing, and production deployments with different parameter sets.

The database initialization script (init_database.py) creates database schemas and optionally seeds initial data for testing. This supports rapid deployment and testing workflows.

**Data Layer (Database):**

The data layer uses SQLAlchemy ORM providing database abstraction and object-relational mapping. The database models module (models/database.py) defines five entity classes corresponding to database tables: User, LoginHistory, AnomalyAlert, IPReputation, and OTPVerification. Each model class specifies table structure, column definitions, data types, constraints, relationships, and cascade behaviors.

The ORM abstracts SQL operations into Python method calls, improving code readability and maintainability. Relationships between entities are declared using SQLAlchemy relationship mappings with automatic join generation. Database migrations can be managed using tools like Alembic for schema evolution without data loss.

The architecture supports multiple database backends through SQLAlchemy's abstraction, enabling use of SQLite for development and testing while deploying PostgreSQL or MySQL in production environments without application code changes.

### 4.1.2 Integration and Data Flow

The complete login workflow illustrates how the three tiers integrate:

1. **User Interaction:** User enters credentials in the login form (presentation layer) and submits.

2. **Request Transmission:** JavaScript captures form submission, constructs JSON payload, and sends POST request to `/api/login` endpoint via fetch API.

3. **Request Reception:** Flask backend receives request, extracts JSON data, and validates required fields.

4. **Client Information Extraction:** Backend extracts IP address from request headers, parses user agent string to identify browser/OS/device, and queries geolocation API to determine geographic location.

5. **User Verification:** Backend queries database for user record matching username, compares submitted password against stored bcrypt hash, and returns error if credentials invalid.

6. **Historical Data Retrieval:** Backend queries login_history table for user's previous login attempts, retrieving timestamps, locations, devices, and anomaly scores.

7. **Feature Extraction:** FeatureExtractor processes current login metadata and historical data to compute nineteen feature values representing temporal, geographic, device, and behavioral characteristics.

8. **Anomaly Detection:** AnomalyDetector loads trained models, scales features using StandardScaler, executes all three models in parallel, aggregates predictions using weighted voting, and returns final anomaly score with individual model scores.

9. **Risk Classification:** Backend classifies anomaly score into risk category (low: <0.3, medium: 0.3-0.8, high: ≥0.8).

10. **Adaptive Response:** 
    - Low risk: Generate JWT token, update user last_login, create login history record, return success with token.
    - Medium risk: Generate OTP, store in otp_verification table, send email, create medium-severity alert, return OTP required response.
    - High risk: Create high-severity alert, notify administrators, potentially block account, return error or challenge response.

11. **Database Updates:** Backend creates comprehensive login_history record including all features and scores, updates user risk_score with exponentially weighted moving average, creates anomaly_alert record if medium/high risk, and updates ip_reputation based on behavior.

12. **Response Transmission:** Backend returns JSON response to frontend indicating success/failure, including JWT token if authenticated, requesting OTP if required, or explaining rejection if blocked.

13. **Frontend Handling:** JavaScript processes response, stores JWT token in localStorage if successful, redirects to dashboard for successful authentication, displays OTP input form if required, or shows error message for failed attempts.

### 4.1.3 Security Architecture

Security controls are implemented across all architectural layers:

**Presentation Layer Security:**
- Input validation and sanitization prevent XSS attacks
- HTTPS enforcement ensures encrypted transmission
- Content Security Policy headers restrict resource loading
- JWT tokens stored in localStorage with automatic expiration
- Logout functionality clears authentication state
- No sensitive data in client-side code or browser storage beyond tokens

**Application Layer Security:**
- Bcrypt password hashing with per-user salts (cost factor 12)
- JWT-based stateless authentication with configurable expiration
- CORS configuration restricts API access to authorized origins
- Parameterized SQL queries prevent SQL injection
- Rate limiting on authentication endpoints prevents brute force
- IP reputation filtering blocks known malicious sources
- Comprehensive audit logging of security events
- Input validation with whitelisting where applicable
- Exception handling prevents information disclosure through error messages

**Data Layer Security:**
- Database-level constraints enforce data integrity
- Foreign key relationships maintain referential integrity
- Indexes optimize query performance preventing DoS via slow queries
- Separate database credentials for application vs. administrative access
- Database connection pooling prevents connection exhaustion
- Encrypted connections between application and database servers
- Regular automated backups with secure offsite storage
- Principle of least privilege for database user permissions

## 4.2 Data Flow Diagrams

Data Flow Diagrams (DFDs) model the movement of information through the system at multiple levels of abstraction. The context diagram provides a high-level view of system interactions, Level 1 decomposes major processes, and Level 2 details complex subsystems.

### 4.2.1 Context Diagram (Level 0)

The context diagram shows the Login Anomaly Detection System as a single process interacting with external entities:

```
[PLACEHOLDER FOR FIGURE 4.1: Context Level DFD]

External Entities:
- User: End users accessing the web application
- Administrator: Security operations personnel
- Email Service: External SMTP service for OTP delivery
- Geolocation API: External service providing IP-to-location mapping

Data Flows:

User → System:
- Login credentials (username, password)
- Registration information (username, email, password, full name)
- OTP verification code
- Dashboard requests
- Profile update requests

System → User:
- Authentication responses (success/failure, JWT tokens, OTP required)
- User dashboard data (risk scores, login history, security alerts)
- Registration confirmation
- Error messages and notifications

Administrator → System:
- Authentication credentials
- Alert management commands (resolve, dismiss)
- User administration commands (block, unblock, search)
- IP management commands (block, unblock)
- Configuration updates
- Statistics requests

System → Administrator:
- Admin dashboard data (system statistics, alert summaries)
- Alert details with analysis
- User account information
- IP reputation data
- System configuration status

System → Email Service:
- OTP delivery requests with recipient email, code, and message content

Geolocation API → System:
- Location data (country, city, latitude, longitude) for IP addresses

System ← → Data Stores:
- User credentials and profiles
- Login history records
- Anomaly alerts
- IP reputation data
- OTP verification codes
- ML model parameters
```

The context diagram establishes system boundaries, identifying all external entities that interact with the system and the data exchanged in these interactions.

### 4.2.2 Level 1 DFD (Process Decomposition)

Level 1 DFD decomposes the system into major functional processes:

```
[PLACEHOLDER FOR FIGURE 4.2: Level 1 DFD]

Data Stores:
- D1: User Database
- D2: Login History Database
- D3: Anomaly Alert Database
- D4: IP Reputation Database
- D5: OTP Database
- D6: ML Models Storage

Processes:

User Authentication (1.0):
- Input: Credentials from User
- Input: User data from D1
- Output: Authentication result to User
- Output: Login metadata to Feature Extraction (2.0)
- Process: Validate credentials, check account status, coordinate authentication flow

User Registration (2.0):
- Input: Registration data from User
- Output: User record to D1
- Output: Confirmation to User
- Process: Validate inputs, hash password, create user account

Feature Extraction (3.0):
- Input: Login metadata from Authentication (1.0)
- Input: Historical data from D2
- Output: Feature vector to Anomaly Detection (4.0)
- Process: Compute 19 behavioral features from current and historical data

Anomaly Detection (4.0):
- Input: Feature vector from Feature Extraction (3.0)
- Input: ML models from D6
- Output: Anomaly score to Decision Engine (5.0)
- Process: Execute ensemble models, aggregate scores, classify severity

Decision Engine (5.0):
- Input: Anomaly score from Anomaly Detection (4.0)
- Input: IP reputation from D4
- Output: Authentication decision to User
- Output: Alert creation to D3
- Output: OTP request to OTP Management (6.0)
- Process: Risk classification, adaptive response determination

OTP Management (6.0):
- Input: OTP request from Decision Engine (5.0)
- Input: OTP verification from User
- Output: OTP record to D5
- Output: Email request to Email Service
- Output: Verification result to User
- Process: Generate codes, manage expiration, verify submissions

Dashboard Services (7.0):
- Input: Dashboard request from User
- Input: User data from D1
- Input: Login history from D2
- Input: User alerts from D3
- Output: Dashboard data to User
- Process: Aggregate and format data for presentation

Administrative Functions (8.0):
- Input: Admin requests from Administrator
- Input: System data from D1, D2, D3, D4
- Output: Statistics and reports to Administrator
- Output: Configuration updates to system parameters
- Process: Generate statistics, manage alerts, configure system, administer users
```

This decomposition reveals the multi-stage processing pipeline where login attempts flow through authentication, feature extraction, anomaly detection, and decision-making processes before returning results to users.

### 4.2.3 Level 2 DFD (Anomaly Detection Process)

A more detailed view of the Anomaly Detection process (4.0) reveals the ensemble architecture:

```
[PLACEHOLDER FOR FIGURE 4.3: Level 2 DFD - ML Ensemble]

Sub-processes:

Load and Scale Features (4.1):
- Input: Feature Vector from Feature Extraction (3.0)
- Input: Scaler Parameters from D6
- Output: Scaled Features to all model processes
- Process: Apply StandardScaler transformation to normalize feature ranges

Isolation Forest Inference (4.2):
- Input: Scaled Features from Load and Scale (4.1)
- Input: IF Model from D6
- Output: IF Score to Score Aggregation (4.5)
- Process: Execute Isolation Forest anomaly detection, normalize score to [0, 1]

One-Class SVM Inference (4.3):
- Input: Scaled Features from Load and Scale (4.1)
- Input: SVM Model from D6
- Output: SVM Score to Score Aggregation (4.5)
- Process: Execute One-Class SVM prediction, convert decision function to probability

Random Forest Inference (4.4):
- Input: Scaled Features from Load and Scale (4.1)
- Input: RF Model from D6
- Output: RF Score to Score Aggregation (4.5)
- Process: Execute Random Forest classification, extract probability of anomaly class

Score Aggregation (4.5):
- Input: IF Score from Isolation Forest (4.2)
- Input: SVM Score from One-Class SVM (4.3)
- Input: RF Score from Random Forest (4.4)
- Input: Aggregation Weights from Configuration (IF: 0.35, SVM: 0.35, RF: 0.30)
- Output: Final Anomaly Score to Decision Engine (5.0)
- Output: Individual Model Scores (for audit logging)
- Process: Weighted averaging, severity classification, model diagnostics
```

This detailed view shows how the ensemble combines multiple models, each contributing its specialized perspective on the login attempt through weighted aggregation.

## 4.3 Entity Relationship Diagram (ERD)

The Entity Relationship Diagram models the database schema, showing entities (tables), attributes (columns), and relationships (foreign keys) that structure persistent data storage.

```
[PLACEHOLDER FOR FIGURE 4.4: Entity Relationship Diagram]

Entities and Attributes:

┌─────────────────────────────────────────────────────────────┐
│                            USER                             │
├─────────────────────────────────────────────────────────────┤
│ PK  id                INTEGER (Auto-increment)              │
│ UQ  username          VARCHAR(100) NOT NULL                 │
│ UQ  email             VARCHAR(150) NOT NULL                 │
│     password_hash     VARCHAR(255) NOT NULL                 │
│     full_name         VARCHAR(200)                          │
│     is_active         BOOLEAN DEFAULT TRUE                  │
│     is_blocked        BOOLEAN DEFAULT FALSE                 │
│     created_at        DATETIME DEFAULT CURRENT_TIMESTAMP    │
│     last_login        DATETIME                              │
│     risk_score        FLOAT DEFAULT 0.0                     │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                       LOGIN_HISTORY                         │
├─────────────────────────────────────────────────────────────┤
│ PK  id                     INTEGER (Auto-increment)         │
│ FK  user_id                INTEGER → USER.id (Nullable)     │
│     timestamp              DATETIME DEFAULT NOW()           │
│     ip_address             VARCHAR(50)                      │
│     country                VARCHAR(100)                     │
│     city                   VARCHAR(100)                     │
│     latitude               FLOAT                            │
│     longitude              FLOAT                            │
│     device_type            VARCHAR(50)                      │
│     browser                VARCHAR(100)                     │
│     os                     VARCHAR(100)                     │
│     user_agent             TEXT                             │
│     success                BOOLEAN DEFAULT TRUE             │
│     failure_reason         VARCHAR(200)                     │
│     anomaly_score          FLOAT DEFAULT 0.0                │
│     is_anomalous           BOOLEAN DEFAULT FALSE            │
│     authentication_method  VARCHAR(50) DEFAULT 'password'   │
│     session_id             VARCHAR(100)                     │
│     login_velocity         FLOAT (km/hour)                  │
│     time_since_last_login  FLOAT (hours)                    │
│     failed_attempts_before INTEGER DEFAULT 0                │
│     device_changed         BOOLEAN DEFAULT FALSE            │
│     unusual_hour           BOOLEAN DEFAULT FALSE            │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                       ANOMALY_ALERT                         │
├─────────────────────────────────────────────────────────────┤
│ PK  id                INTEGER (Auto-increment)              │
│ FK  user_id           INTEGER → USER.id NOT NULL            │
│ FK  login_history_id  INTEGER → LOGIN_HISTORY.id (Nullable)│
│     timestamp         DATETIME DEFAULT CURRENT_TIMESTAMP    │
│     anomaly_type      VARCHAR(100)                          │
│     severity          VARCHAR(20) [low, medium, high]       │
│     anomaly_score     FLOAT                                 │
│     description       TEXT                                  │
│     action_taken      VARCHAR(100)                          │
│     is_resolved       BOOLEAN DEFAULT FALSE                 │
│     resolved_at       DATETIME                              │
│     resolved_by       VARCHAR(100)                          │
│     notes             TEXT                                  │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                       IP_REPUTATION                         │
├─────────────────────────────────────────────────────────────┤
│ PK  id                INTEGER (Auto-increment)              │
│ UQ  ip_address        VARCHAR(50) NOT NULL                  │
│     reputation_score  FLOAT DEFAULT 0.0                     │
│     is_blocked        BOOLEAN DEFAULT FALSE                 │
│     failed_attempts   INTEGER DEFAULT 0                     │
│     last_seen         DATETIME DEFAULT CURRENT_TIMESTAMP    │
│     country           VARCHAR(100)                          │
│     notes             TEXT                                  │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                      OTP_VERIFICATION                       │
├─────────────────────────────────────────────────────────────┤
│ PK  id                  INTEGER (Auto-increment)            │
│ FK  user_id             INTEGER → USER.id NOT NULL          │
│     otp_code            VARCHAR(10) NOT NULL                │
│     created_at          DATETIME DEFAULT CURRENT_TIMESTAMP  │
│     expires_at          DATETIME NOT NULL                   │
│     is_used             BOOLEAN DEFAULT FALSE               │
│     is_valid            BOOLEAN DEFAULT TRUE                │
│     verification_type   VARCHAR(50) [email, sms]            │
└─────────────────────────────────────────────────────────────┘

Relationships:

USER ━━━━━━━━━━━◆ LOGIN_HISTORY
│                  │
│ Relationship:    │ One-to-Many
│ Cardinality:     │ 1 : N (0..*)
│ Foreign Key:     │ user_id → user.id
│ Cascade:         │ SET NULL (preserve attack data)
│ Description:     │ One user has many login history records
└──────────────────┘

USER ━━━━━━━━━━━◆ ANOMALY_ALERT
│                  │
│ Relationship:    │ One-to-Many
│ Cardinality:     │ 1 : N (0..*)
│ Foreign Key:     │ user_id → user.id
│ Cascade:         │ CASCADE (delete alerts with user)
│ Description:     │ One user has many anomaly alerts
└──────────────────┘

USER ━━━━━━━━━━━◆ OTP_VERIFICATION
│                  │
│ Relationship:    │ One-to-Many
│ Cardinality:     │ 1 : N (0..*)
│ Foreign Key:     │ user_id → user.id
│ Cascade:         │ CASCADE (delete OTPs with user)
│ Description:     │ One user has many OTP verification records
└──────────────────┘

LOGIN_HISTORY ━━━━━━ ANOMALY_ALERT
│                     │
│ Relationship:       │ One-to-One (Optional)
│ Cardinality:        │ 1 : 0..1
│ Foreign Key:        │ login_history_id → login_history.id
│ Cascade:            │ SET NULL (preserve alerts)
│ Description:        │ One login may have one associated alert
└─────────────────────┘

Indexes for Optimization:

USER table:
- PRIMARY KEY (id)
- UNIQUE INDEX idx_user_username (username)
- UNIQUE INDEX idx_user_email (email)
- INDEX idx_user_blocked (is_blocked) [for filtering blocked users]
- INDEX idx_user_risk_score (risk_score DESC) [for high-risk user queries]

LOGIN_HISTORY table:
- PRIMARY KEY (id)
- INDEX idx_login_user_time (user_id, timestamp DESC) [user history queries]
- INDEX idx_login_ip_time (ip_address, timestamp DESC) [IP-based queries]
- INDEX idx_login_success (success) [filtering successful/failed logins]
- INDEX idx_login_anomalous (is_anomalous, anomaly_score DESC) [anomaly queries]

ANOMALY_ALERT table:
- PRIMARY KEY (id)
- INDEX idx_alert_user_resolved (user_id, is_resolved) [user alert management]
- INDEX idx_alert_severity_time (severity, timestamp DESC) [priority sorting]
- INDEX idx_alert_unresolved (is_resolved, timestamp DESC) [pending alerts]

IP_REPUTATION table:
- PRIMARY KEY (id)
- UNIQUE INDEX idx_ip_address (ip_address) [IP lookups]
- INDEX idx_ip_blocked (is_blocked, last_seen DESC) [blocked IP queries]

OTP_VERIFICATION table:
- PRIMARY KEY (id)
- INDEX idx_otp_user_valid (user_id, is_used, expires_at) [OTP validation]
- INDEX idx_otp_expires (expires_at) [cleanup of expired OTPs]
```

**Design Rationale:**

The schema design balances normalization principles with query performance considerations. The User entity is intentionally kept lightweight containing only essential account information, avoiding bloat from frequently changing data. The decision to store aggregated risk_score on the User record trades some denormalization for query efficiency, enabling fast user listing sorted by risk without joining to login history.

Login_History captures comprehensive information about each authentication attempt, including both the raw metadata (IP, device, location) and computed features (velocity, time_since_last_login). This denormalization stores derived values that could be recomputed from raw data, but doing so would require complex queries across historical records. The stored features enable efficient model retraining and audit analysis.

The nullable user_id on Login_History accommodates failed login attempts where the username might be invalid or unknown. This design captures information about attack attempts even when they don't correspond to valid accounts, valuable for IP reputation tracking and attack pattern analysis.

Anomaly_Alert separates security incident tracking from login history, enabling alert management workflows (resolution, dismissal, escalation) without modifying login records. The optional login_history_id allows alerts to reference specific logins while also supporting alerts generated from patterns across multiple logins.

IP_Reputation maintains persistent state about IP addresses independent of user accounts, enabling blocking of malicious sources before they even attempt to authenticate. The reputation_score uses a continuous scale allowing nuanced assessment beyond simple block/allow binary decisions.

OTP_Verification tracks authentication codes with expiration and usage status, preventing code reuse and implementing time-based security. The verification_type field anticipates future expansion to SMS or other delivery channels.

## 4.4 UML Diagrams

Unified Modeling Language (UML) diagrams provide multiple perspectives on system structure and behavior. This section presents use case, class, sequence, and activity diagrams.

### 4.4.1 Use Case Diagram

The use case diagram identifies actors and their interactions with the system, capturing functional requirements from a user perspective.

```
[PLACEHOLDER FOR FIGURE 4.5: Use Case Diagram]

┌──────────────────────────────────────────────────────────────────────────┐
│                 Login Anomaly Detection System                           │
│                                                                          │
│  ┌─────────────────────────────────────────────────────────────┐       │
│  │                      User Use Cases                         │       │
│  │                                                             │       │
│  │  ◯ Register Account                                        │       │
│  │      Create new user account with credentials              │       │
│  │                                                             │       │
│  │  ◯ Login to System                                         │       │
│  │      «includes» → Detect Anomaly                           │       │
│  │      «extends» → Verify OTP (conditional on medium risk)   │       │
│  │                                                             │       │
│  │  ◯ Verify OTP                                              │       │
│  │      Enter one-time password for 2FA                       │       │
│  │                                                             │       │
│  │  ◯ View Dashboard                                          │       │
│  │      Access personal security information                  │       │
│  │                                                             │       │
│  │  ◯ View Login History                                      │       │
│  │      Review past login attempts and locations              │       │
│  │                                                             │       │
│  │  ◯ Change Password                                         │       │
│  │      Update account password                               │       │
│  │                                                             │       │
│  │  ◯ Logout                                                  │       │
│  │      End authenticated session                             │       │
│  └─────────────────────────────────────────────────────────────┘       │
│                                                                          │
│  ┌─────────────────────────────────────────────────────────────┐       │
│  │                  Administrator Use Cases                    │       │
│  │                                                             │       │
│  │  ◯ View System Statistics                                  │       │
│  │      Monitor aggregate system metrics                      │       │
│  │                                                             │       │
│  │  ◯ Review Anomaly Alerts                                   │       │
│  │      Examine security incidents                            │       │
│  │                                                             │       │
│  │  ◯ Resolve Alert                                           │       │
│  │      Mark alert as investigated and resolved               │       │
│  │                                                             │       │
│  │  ◯ Manage Users                                            │       │
│  │      View, block, or modify user accounts                  │       │
│  │                                                             │       │
│  │  ◯ Block IP Address                                        │       │
│  │      Add IP to blocklist                                   │       │
│  │                                                             │       │
│  │  ◯ Configure Thresholds                                    │       │
│  │      Adjust anomaly detection sensitivity                  │       │
│  └─────────────────────────────────────────────────────────────┘       │
│                                                                          │
│  ┌─────────────────────────────────────────────────────────────┐       │
│  │                  System Use Cases (Automated)               │       │
│  │                                                             │       │
│  │  ◯ Detect Anomaly                                          │       │
│  │      «includes» → Extract Features                         │       │
│  │      «includes» → Score with ML Models                     │       │
│  │      Analyze login attempt for suspicious patterns         │       │
│  │                                                             │       │
│  │  ◯ Extract Features                                        │       │
│  │      Compute behavioral features from login metadata       │       │
│  │                                                             │       │
│  │  ◯ Score with ML Models                                    │       │
│  │      Execute ensemble models and aggregate scores          │       │
│  │                                                             │       │
│  │  ◯ Generate OTP                                            │       │
│  │      «includes» → Send Email                               │       │
│  │      Create one-time password and deliver via email        │       │
│  │                                                             │       │
│  │  ◯ Enforce Rate Limit                                      │       │
│  │      Block excessive login attempts                        │       │
│  │                                                             │       │
│  │  ◯ Update IP Reputation                                    │       │
│  │      Adjust reputation score based on behavior             │       │
│  └─────────────────────────────────────────────────────────────┘       │
│                                                                          │
└──────────────────────────────────────────────────────────────────────────┘

Actors:
┌─────────┐
│  User   │ ── Performs: Register, Login, View Dashboard, View History,
└─────────┘              Change Password, Logout

┌──────────────┐
│Administrator│ ── Performs: View Statistics, Review Alerts, Resolve Alert,
└──────────────┘              Manage Users, Block IP, Configure Thresholds

┌──────────────┐
│    System    │ ── Automated: Detect Anomaly, Extract Features, Score Models,
└──────────────┘                Generate OTP, Enforce Rate Limit, Update Reputation

┌──────────────┐
│Email Service │ ── External: Send Email (OTP delivery)
└──────────────┘
```

The use case diagram captures the functional scope of the system from an external perspective, showing what the system does without specifying how it does it. Includes relationships show required sub-processes, while extends relationships show conditional behaviors.

### 4.4.2 Class Diagram

The class diagram shows the object-oriented structure of the system, including classes, attributes, methods, and relationships.

```
[PLACEHOLDER FOR FIGURE 4.6: Class Diagram]

┌───────────────────────────────────────────────────────────┐
│                          «entity»                         │
│                            User                           │
├───────────────────────────────────────────────────────────┤
│ - id: int                                                 │
│ - username: str                                           │
│ - email: str                                              │
│ - password_hash: str                                      │
│ - full_name: str                                          │
│ - is_active: bool                                         │
│ - is_blocked: bool                                        │
│ - created_at: datetime                                    │
│ - last_login: datetime                                    │
│ - risk_score: float                                       │
│ - login_history: List[LoginHistory]                      │
│ - anomaly_alerts: List[AnomalyAlert]                     │
├───────────────────────────────────────────────────────────┤
│ + set_password(password: str) → None                     │
│ + check_password(password: str) → bool                   │
│ + to_dict() → dict                                       │
│ + update_risk_score(new_score: float) → None            │
└───────────────────────────────────────────────────────────┘
                    │
                    │ 1
                    ◆
                    │ *
┌───────────────────────────────────────────────────────────┐
│                          «entity»                         │
│                       LoginHistory                        │
├───────────────────────────────────────────────────────────┤
│ - id: int                                                 │
│ - user_id: int                                            │
│ - timestamp: datetime                                     │
│ - ip_address: str                                         │
│ - country: str                                            │
│ - city: str                                               │
│ - latitude: float                                         │
│ - longitude: float                                        │
│ - device_type: str                                        │
│ - browser: str                                            │
│ - os: str                                                 │
│ - user_agent: str                                         │
│ - success: bool                                           │
│ - failure_reason: str                                     │
│ - anomaly_score: float                                    │
│ - is_anomalous: bool                                      │
│ - authentication_method: str                              │
│ - session_id: str                                         │
│ - login_velocity: float                                   │
│ - time_since_last_login: float                           │
│ - failed_attempts_before: int                            │
│ - device_changed: bool                                    │
│ - unusual_hour: bool                                      │
│ - user: User                                              │
├───────────────────────────────────────────────────────────┤
│ + to_dict() → dict                                       │
│ + is_high_risk() → bool                                  │
└───────────────────────────────────────────────────────────┘

┌───────────────────────────────────────────────────────────┐
│                          «entity»                         │
│                       AnomalyAlert                        │
├───────────────────────────────────────────────────────────┤
│ - id: int                                                 │
│ - user_id: int                                            │
│ - login_history_id: int                                   │
│ - timestamp: datetime                                     │
│ - anomaly_type: str                                       │
│ - severity: str                                           │
│ - anomaly_score: float                                    │
│ - description: str                                        │
│ - action_taken: str                                       │
│ - is_resolved: bool                                       │
│ - resolved_at: datetime                                   │
│ - resolved_by: str                                        │
│ - notes: str                                              │
│ - user: User                                              │
├───────────────────────────────────────────────────────────┤
│ + to_dict() → dict                                       │
│ + resolve(admin_username: str, notes: str) → None       │
│ + is_pending() → bool                                    │
└───────────────────────────────────────────────────────────┘

┌───────────────────────────────────────────────────────────┐
│                         «service»                         │
│                     FeatureExtractor                      │
├───────────────────────────────────────────────────────────┤
│ - config: Config                                          │
│ - suspicious_hours: List[int]                            │
├───────────────────────────────────────────────────────────┤
│ + __init__(config: Config)                               │
│ + extract_features(login_data: dict,                    │
│     user_history: List[LoginHistory],                   │
│     db_session: Session) → dict                         │
│ - _calculate_distance(lat1: float, lon1: float,         │
│     lat2: float, lon2: float) → float                   │
│ - _calculate_velocity(prev_login: LoginHistory,         │
│     current_time: datetime, current_lat: float,         │
│     current_lon: float) → float                         │
│ - _encode_device_type(device: str) → int                │
│ - _encode_browser(browser: str) → int                   │
│ - _encode_os(os: str) → int                             │
│ - _is_unusual_hour(hour: int, user_history) → bool     │
└───────────────────────────────────────────────────────────┘

┌───────────────────────────────────────────────────────────┐
│                         «service»                         │
│                     AnomalyDetector                       │
├───────────────────────────────────────────────────────────┤
│ - config: Config                                          │
│ - isolation_forest: IsolationForest                      │
│ - random_forest: RandomForestClassifier                  │
│ - one_class_svm: OneClassSVM                             │
│ - scaler: StandardScaler                                  │
│ - is_trained: bool                                        │
│ - model_path: str                                         │
├───────────────────────────────────────────────────────────┤
│ + __init__(config: Config)                               │
│ + train_models(X_train: ndarray, y_train: ndarray)      │
│     → AnomalyDetector                                    │
│ + predict_anomaly_score(X: ndarray)                     │
│     → Tuple[float, dict]                                │
│ + save_models() → None                                   │
│ + load_models() → AnomalyDetector                       │
│ - _normalize_if_score(score: float) → float             │
│ - _normalize_svm_score(score: float) → float            │
│ - _classify_severity(score: float) → str                │
└───────────────────────────────────────────────────────────┘
         │
         │ uses
         ▼
┌────────────────────────────────────────┐
│       «sklearn component»              │
│      IsolationForest                   │
│      RandomForestClassifier            │
│      OneClassSVM                       │
│      StandardScaler                    │
└────────────────────────────────────────┘

┌───────────────────────────────────────────────────────────┐
│                      «configuration»                      │
│                          Config                           │
├───────────────────────────────────────────────────────────┤
│ + SECRET_KEY: str                                         │
│ + SQLALCHEMY_DATABASE_URI: str                           │
│ + JWT_SECRET_KEY: str                                     │
│ + JWT_ACCESS_TOKEN_EXPIRES: timedelta                    │
│ + MAX_LOGIN_ATTEMPTS: int                                │
│ + ANOMALY_THRESHOLD_LOW: float                           │
│ + ANOMALY_THRESHOLD_HIGH: float                          │
│ + MODEL_PATH: str                                         │
│ + MAX_LOGIN_VELOCITY_KM: int                             │
│ + SUSPICIOUS_LOGIN_HOURS: List[int]                      │
│ + CORS_ORIGINS: List[str]                                │
├───────────────────────────────────────────────────────────┤
│ + get_database_uri() → str                               │
│ + validate_config() → bool                               │
└───────────────────────────────────────────────────────────┘

Relationships:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
User ◆────── LoginHistory        (composition, 1:N)
User ◆────── AnomalyAlert         (composition, 1:N)
FeatureExtractor ◇────── Config   (aggregation)
AnomalyDetector ◇────── Config    (aggregation)
AnomalyDetector *────── IsolationForest (composition)
AnomalyDetector *────── RandomForestClassifier (composition)
AnomalyDetector *────── OneClassSVM (composition)
AnomalyDetector *────── StandardScaler (composition)

Legend:
◆ = Composition (strong ownership)
◇ = Aggregation (weak association)
* = Composition with component lifecycle management
```

The class diagram reveals the object-oriented structure, showing how data models interact with service components. Entity classes map directly to database tables while service classes encapsulate business logic.

### 4.4.3 Sequence Diagram

Sequence diagrams show interactions between objects over time, illustrating the flow of messages for specific scenarios.

**Scenario: Successful Login with Low Risk**

```
[PLACEHOLDER FOR FIGURE 4.7: Sequence Diagram - Low Risk Login]

User          LoginPage      Flask API      Database      FeatureExtractor    AnomalyDetector
 │                │              │              │                  │                  │
 │ Enter creds   │              │              │                  │                  │
 │──────────────>│              │              │                  │                  │
 │                │ POST /login │              │                  │                  │
 │                │─────────────>│              │                  │                  │
 │                │              │ get_client   │                  │                  │
 │                │              │─────>        │                  │                  │
 │                │              │ SELECT user  │                  │                  │
 │                │              │─────────────>│                  │                  │
 │                │              │<─────────────│ User record      │                  │
 │                │              │ check_pwd    │                  │                  │
 │                │              │─────>        │                  │                  │
 │                │              │ SELECT       │                  │                  │
 │                │              │ history      │                  │                  │
 │                │              │─────────────>│                  │                  │
 │                │              │<─────────────│ Historical data  │                  │
 │                │              │ extract_features()              │                  │
 │                │              │────────────────────────────────>│                  │
 │                │              │              │ Calc 19 features │                  │
 │                │              │              │ (velocity, time, │                  │
 │                │              │              │  device, etc.)   │                  │
 │                │              │<────────────────────────────────│ Feature vector   │
 │                │              │ predict_anomaly_score()         │                  │
 │                │              │────────────────────────────────────────────────────>│
 │                │              │              │                  │ Load models,     │
 │                │              │              │                  │ scale features   │
 │                │              │              │                  │ IF.predict()     │
 │                │              │              │                  │ SVM.predict()    │
 │                │              │              │                  │ RF.predict_proba()│
 │                │              │              │                  │ Aggregate        │
 │                │              │<────────────────────────────────────────────────────│
 │                │              │ score=0.15, model_scores        │                  │
 │                │              │ Classify:    │                  │                  │
 │                │              │ LOW RISK     │                  │                  │
 │                │              │ create_token │                  │                  │
 │                │              │─────>        │                  │                  │
 │                │              │ INSERT login │                  │                  │
 │                │              │─────────────>│                  │                  │
 │                │              │<─────────────│ Success          │                  │
 │                │              │ UPDATE user  │                  │                  │
 │                │              │─────────────>│                  │                  │
 │                │              │<─────────────│ Success          │                  │
 │                │<─────────────│ {success:    │                  │                  │
 │                │              │  true,       │                  │                  │
 │                │              │  token: jwt, │                  │                  │
 │                │              │  risk: 0.15} │                  │                  │
 │                │ Store token  │              │                  │                  │
 │                │─────>        │              │                  │                  │
 │<───────────────│ Redirect to  │              │                  │                  │
 │  Dashboard     │ dashboard    │              │                  │                  │
```

**Scenario: Medium Risk Login Requiring OTP**

```
[PLACEHOLDER FOR FIGURE 4.8: Sequence Diagram - Medium Risk with OTP]

User          LoginPage      Flask API      Database      AnomalyDetector    EmailService
 │                │              │              │                  │              │
 │ [Steps 1-11 same as low risk scenario]      │                  │              │
 │                │              │<─────────────────────────────────│              │
 │                │              │ score=0.55 (MEDIUM RISK)         │              │
 │                │              │ generate_otp()                   │              │
 │                │              │─────>        │                  │              │
 │                │              │ INSERT INTO  │                  │              │
 │                │              │ otp_verification                │              │
 │                │              │─────────────>│                  │              │
 │                │              │<─────────────│ OTP created      │              │
 │                │              │ send_email(otp_code)            │              │
 │                │              │────────────────────────────────────────────────>│
 │                │              │<────────────────────────────────────────────────│
 │                │              │              │ Email queued     │              │
 │                │              │ INSERT login │                  │              │
 │                │              │ (success=false)                 │              │
 │                │              │─────────────>│                  │              │
 │                │              │ INSERT alert │                  │              │
 │                │              │ (medium severity)               │              │
 │                │              │─────────────>│                  │              │
 │                │<─────────────│ {otp_required: true}            │              │
 │<───────────────│ Show OTP     │              │                  │              │
 │  OTP Form      │ input form   │              │                  │              │
 │                │              │              │                  │              │
 │ Enter OTP     │              │              │                  │              │
 │──────────────>│              │              │                  │              │
 │                │ POST         │              │                  │              │
 │                │ /verify-otp  │              │                  │              │
 │                │─────────────>│              │                  │              │
 │                │              │ SELECT otp   │                  │              │
 │                │              │ WHERE code=? │                  │              │
 │                │              │─────────────>│                  │              │
 │                │              │<─────────────│ OTP record       │              │
 │                │              │ Validate:    │                  │              │
 │                │              │ - Not expired│                  │              │
 │                │              │ - Not used   │                  │              │
 │                │              │ - Code match │                  │              │
 │                │              │ UPDATE otp   │                  │              │
 │                │              │ SET is_used  │                  │              │
 │                │              │─────────────>│                  │              │
 │                │              │ create_token │                  │              │
 │                │              │─────>        │                  │              │
 │                │              │ UPDATE login │                  │              │
 │                │              │ SET success  │                  │              │
 │                │              │─────────────>│                  │              │
 │                │<─────────────│ {success: true, token: jwt}     │              │
 │<───────────────│ Redirect     │              │                  │              │
 │  Dashboard     │              │              │                  │              │
```

These sequence diagrams illustrate the temporal ordering of interactions, showing how components collaborate to achieve functional objectives across different risk scenarios.

### 4.4.4 Activity Diagram

Activity diagrams model workflows and business processes, showing decision points, parallel activities, and control flow.

**Anomaly Detection and Response Workflow**

```
[PLACEHOLDER FOR FIGURE 4.9: Activity Diagram - Complete Login Flow]

       [START]
          │
          ▼
   ┌───────────────────┐
   │ Receive Login     │
   │ Request           │
   └───────────────────┘
          │
          ▼
   ┌───────────────────┐
   │ Extract Client    │
   │ Info (IP, UA)     │
   └───────────────────┘
          │
          ▼
      ◇ IP Blocked? ◇────Yes────> [Return Error: IP Blocked] ─> [END]
          │ No
          ▼
   ┌───────────────────┐
   │ Check Rate Limit  │
   │ for IP Address    │
   └───────────────────┘
          │
          ▼
   ◇ Rate Limit Exceeded? ◇─Yes─> [Block IP] ─> [Return Error: Too Many Attempts] ─> [END]
          │ No
          ▼
   ┌───────────────────┐
   │ Retrieve User     │
   │ Record from DB    │
   └───────────────────┘
          │
          ▼
      ◇ User Exists? ◇──No──> [Log Failed] ─> [Return Error: Invalid Creds] ─> [END]
          │ Yes
          ▼
   ┌───────────────────┐
   │ Verify Password   │
   │ Hash (bcrypt)     │
   └───────────────────┘
          │
          ▼
   ◇ Password Correct? ◇──No──> [Increment Failed Count] ─> [Update IP Rep] ─> [END]
          │ Yes
          ▼
   ┌───────────────────┐
   │ Retrieve User     │
   │ Login History     │
   └───────────────────┘
          │
          ▼
   ┌─────────────────────────────────────────────┐
   │    PARALLEL FEATURE EXTRACTION              │
   │  ┌────────────┬────────────┬────────────┐   │
   │  │ Extract    │ Extract    │ Extract    │   │
   │  │ Temporal   │ Geographic │ Device     │   │
   │  │ Features   │ Features   │ Features   │   │
   │  └────────────┴────────────┴────────────┘   │
   └─────────────────────────────────────────────┘
          │
          ▼
   ┌───────────────────┐
   │ Combine into      │
   │ Feature Vector    │
   │ (19 features)     │
   └───────────────────┘
          │
          ▼
   ┌───────────────────┐
   │ Load ML Models    │
   │ and Scaler        │
   └───────────────────┘
          │
          ▼
   ┌───────────────────┐
   │ Standardize       │
   │ Features          │
   └───────────────────┘
          │
          ▼
   ┌─────────────────────────────────────────────┐
   │    PARALLEL MODEL EXECUTION                 │
   │  ┌────────────┬────────────┬────────────┐   │
   │  │ Isolation  │ One-Class  │ Random     │   │
   │  │ Forest     │ SVM        │ Forest     │   │
   │  │ Inference  │ Inference  │ Inference  │   │
   │  │     │      │     │      │     │      │   │
   │  │     ▼      │     ▼      │     ▼      │   │
   │  │ IF Score   │ SVM Score  │ RF Score   │   │
   │  └────────────┴────────────┴────────────┘   │
   └─────────────────────────────────────────────┘
          │
          ▼
   ┌───────────────────┐
   │ Weighted          │
   │ Aggregation:      │
   │ IF×0.35 +         │
   │ SVM×0.35 +        │
   │ RF×0.30           │
   └───────────────────┘
          │
          ▼
   ┌───────────────────┐
   │ Compute Final     │
   │ Anomaly Score     │
   └───────────────────┘
          │
          ▼
   ┌───────────────────┐
   │ Log Login Attempt │
   │ with Score        │
   └───────────────────┘
          │
          ▼
      ◇ Anomaly Score? ◇
          │
          ├─────── Score < 0.3 (LOW RISK) ──────┐
          │                                      │
          │                                      ▼
          │                              ┌────────────────┐
          │                              │ Generate JWT   │
          │                              │ Token          │
          │                              └────────────────┘
          │                                      │
          │                                      ▼
          │                              ┌────────────────┐
          │                              │ Update User    │
          │                              │ Last Login     │
          │                              └────────────────┘
          │                                      │
          │                                      ▼
          │                              [Return Success] ─> [END]
          │
          ├─── 0.3 ≤ Score < 0.8 (MEDIUM RISK) ──┐
          │                                        │
          │                                        ▼
          │                                ┌────────────────┐
          │                                │ Generate OTP   │
          │                                │ Code (6-digit) │
          │                                └────────────────┘
          │                                        │
          │                                        ▼
          │                                ┌────────────────┐
          │                                │ Store OTP in   │
          │                                │ DB with Expiry │
          │                                └────────────────┘
          │                                        │
          │                                        ▼
          │                                ┌────────────────┐
          │                                │ Send OTP via   │
          │                                │ Email          │
          │                                └────────────────┘
          │                                        │
          │                                        ▼
          │                                ┌────────────────┐
          │                                │ Create Anomaly │
          │                                │ Alert (Medium) │
          │                                └────────────────┘
          │                                        │
          │                                        ▼
          │                                [Return OTP Required]
          │                                        │
          │                                        ▼
          │                                ┌────────────────┐
          │                                │ Wait for OTP   │
          │                                │ Verification   │
          │                                └────────────────┘
          │                                        │
          │                                        ▼
          │                                   ◇ OTP Valid? ◇
          │                                        │
          │                                   Yes  │  No
          │                                        │   └──> [Return Error] ─> [END]
          │                                        ▼
          │                                [Generate JWT] ─> [END]
          │
          └─────── Score ≥ 0.8 (HIGH RISK) ──────┐
                                                   │
                                                   ▼
                                           ┌────────────────┐
                                           │ Create Anomaly │
                                           │ Alert (High)   │
                                           └────────────────┘
                                                   │
                                                   ▼
                                           ┌────────────────┐
                                           │ Notify         │
                                           │ Administrators │
                                           └────────────────┘
                                                   │
                                                   ▼
                                           ┌────────────────┐
                                           │ Update IP      │
                                           │ Reputation     │
                                           │ (Increase      │
                                           │  Suspicion)    │
                                           └────────────────┘
                                                   │
                                                   ▼
                                              ◇ Block Account? ◇
                                                   │
                                              Yes  │  No
                                                   │   │
                                       ┌───────────┘   └──────────┐
                                       ▼                          ▼
                               [Block User Account]      [Require Enhanced
                                       │                   Verification]
                                       ▼                          │
                               [Return Error:             [Return Challenge
                                Account Blocked]           Required]
                                       │                          │
                                       └───────────┬──────────────┘
                                                   │
                                                   ▼
                                                 [END]
```

The activity diagram shows the complete workflow including decision points, parallel processing for feature extraction and model execution, and alternative paths based on risk classification. This comprehensive view helps developers understand the entire authentication and anomaly detection process flow.

## 4.5 Database Design Details

### 4.5.1 Table Specifications

**users Table:**

| Column | Type | Constraints | Purpose |
|--------|------|-------------|---------|
| id | INTEGER | PRIMARY KEY, AUTO_INCREMENT | Unique user identifier |
| username | VARCHAR(100) | NOT NULL, UNIQUE | Login identifier |
| email | VARCHAR(150) | NOT NULL, UNIQUE | User email for notifications |
| password_hash | VARCHAR(255) | NOT NULL | Bcrypt hashed password |
| full_name | VARCHAR(200) | NULL | Display name |
| is_active | BOOLEAN | DEFAULT TRUE | Account activation status |
| is_blocked | BOOLEAN | DEFAULT FALSE | Security block flag |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Registration timestamp |
| last_login | DATETIME | NULL | Most recent successful login |
| risk_score | FLOAT | DEFAULT 0.0 | Aggregate security risk score |

**Indexes:**
- `idx_user_username` UNIQUE(username) - Fast login lookups
- `idx_user_email` UNIQUE(email) - Registration validation
- `idx_user_risk_score` (risk_score DESC) - High-risk user queries

**login_history Table:**

Contains comprehensive metadata for every authentication attempt:

| Column | Type | Purpose |
|--------|------|---------|
| id | INTEGER PK | Unique record identifier |
| user_id | INTEGER FK (nullable) | References users.id, nullable for invalid usernames |
| timestamp | DATETIME | Attempt time |
| ip_address | VARCHAR(50) | Source IP |
| country, city | VARCHAR(100) | Geographic location |
| latitude, longitude | FLOAT | Precise coordinates |
| device_type, browser, os | VARCHAR | Device fingerprint components |
| user_agent | TEXT | Raw user agent string |
| success | BOOLEAN | Authentication outcome |
| failure_reason | VARCHAR(200) | Error description if failed |
| anomaly_score | FLOAT | ML-computed risk score |
| is_anomalous | BOOLEAN | Flagged as suspicious |
| login_velocity | FLOAT | km/hour from previous login |
| time_since_last_login | FLOAT | Hours since previous login |
| failed_attempts_before | INTEGER | Failed attempts in recent history |
| device_changed | BOOLEAN | Different device from normal |
| unusual_hour | BOOLEAN | Login during atypical hours |

**Indexes:**
- `idx_login_user_time` (user_id, timestamp DESC) - User history queries
- `idx_login_ip_time` (ip_address, timestamp DESC) - IP-based analysis
- `idx_login_anomalous` (is_anomalous, anomaly_score DESC) - Alert queries

### 4.5.2 Data Integrity Constraints

**Referential Integrity:**
- login_history.user_id → users.id ON DELETE SET NULL (preserve attack data)
- anomaly_alerts.user_id → users.id ON DELETE CASCADE (remove with user)
- otp_verification.user_id → users.id ON DELETE CASCADE (remove with user)

**Check Constraints:**
- anomaly_score BETWEEN 0.0 AND 1.0
- severity IN ('low', 'medium', 'high')
- Expiration timestamps: expires_at > created_at

**Unique Constraints:**
- users(username), users(email)
- ip_reputation(ip_address)

## 4.6 Interface Design

### 4.6.1 User Interfaces

**Login Page:**
- Clean, centered login form with username and password fields
- "Remember Me" checkbox for persistent sessions
- "Forgot Password?" link for recovery
- Error messages displayed inline with red highlighting
- OTP input field dynamically shown for medium-risk logins
- Responsive design adapting to mobile screens

**User Dashboard:**
- Header showing username and risk score with color coding (green/yellow/red)
- Login history table with columns: Date/Time, Location, Device, Status, Anomaly Score
- Geographic map visualization of login locations
- Security alerts panel showing unresolved issues
- Quick access to password change functionality

**Admin Dashboard:**
- Multi-tab interface: Statistics, Alerts, Users, IP Reputation
- Real-time statistics cards: Total Users, Login Attempts (24h), Success Rate, Anomaly Rate
- Alert management table with filtering by severity and resolution status
- User search with risk score sorting
- IP management with block/unblock controls

### 4.6.2 API Endpoints

**Authentication Endpoints:**
- POST /api/register - User registration
- POST /api/login - Authentication with anomaly detection
- POST /api/verify-otp - OTP verification for 2FA
- POST /api/logout - Session termination

**User Endpoints:**
- GET /api/user/dashboard - Dashboard data
- GET /api/user/login-history - Historical login records
- POST /api/user/change-password - Password update

**Admin Endpoints:**
- GET /api/admin/statistics - System metrics
- GET /api/admin/alerts - Anomaly alerts with filtering
- POST /api/admin/alert/:id/resolve - Mark alert resolved
- GET /api/admin/users - User list with search
- POST /api/admin/user/:id/block - Block user account
- POST /api/admin/ip/:address/block - Block IP address

## 4.7 Summary

This chapter has presented comprehensive system design documentation spanning multiple perspectives. The system architecture section described the three-tier structure separating presentation, application, and data layers, with clear interfaces between layers. The RESTful API design provides clean separation between frontend and backend, facilitating independent evolution and potential mobile application development.

Data Flow Diagrams at context, Level 1, and Level 2 detail illustrate how information moves through the system from login request through feature extraction, model inference, decision making, and response generation. The diagrams reveal the multi-stage processing pipeline with opportunities for parallel execution in feature extraction and model inference phases.

The Entity Relationship Diagram documents database structure with five primary entities, their attributes, relationships, and cardinality constraints. Design rationale explains trade-offs between normalization and performance, with intentional denormalization of computed features for query efficiency. The comprehensive indexing strategy optimizes frequent access patterns while managing maintenance overhead.

UML diagrams provide multiple complementary views: use case diagrams capture functional requirements from user and administrator perspectives, identifying seventeen distinct use cases; class diagrams show object-oriented structure with entity classes mapping to database tables and service classes encapsulating business logic; sequence diagrams illustrate temporal interactions for key scenarios including low-risk, medium-risk, and high-risk login workflows; activity diagrams model the complete authentication workflow including decision points, parallel activities, and risk-based branching.

Database design specifications detail each table's schema including field types, constraints, indexes, foreign key relationships, and cascading rules. The design balances data integrity, query performance, and storage efficiency. Interface design mockups describe user-facing pages and administrative dashboards, while API endpoint specifications define the contract between frontend and backend systems.

Together, these design artifacts provide a complete blueprint guiding implementation. The next chapter describes how these designs were translated into working code, documenting the implementation environment, module structure, algorithms, key code excerpts, and implementation challenges encountered during development.

---

**End of Chapter 4**
