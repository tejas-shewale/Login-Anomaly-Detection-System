# CHAPTER 4
# SYSTEM DESIGN

## 4.1 System Architecture

The Login Anomaly Detection System employs a three-tier architecture separating presentation, business logic, and data persistence layers. This architectural pattern promotes modularity, maintainability, and scalability while providing clear interfaces between components. The system follows modern web application design principles including RESTful API communication, stateless service design, and separation of concerns.

**Presentation Layer (Frontend):**

The presentation layer consists of HTML5 pages, CSS3 stylesheets, and JavaScript modules implementing the user interface. Five primary pages serve distinct user journeys: the landing page (index.html) introduces the system and its features; the login page (login.html) implements the authentication interface with anomaly detection feedback and OTP challenge support; the registration page (register.html) collects user information and creates new accounts; the user dashboard (dashboard.html) displays personal security information, login history, and risk scores; and the admin dashboard (admin.html) provides comprehensive monitoring and management capabilities for administrators.

JavaScript modules encapsulate specific functionality: config.js centralizes API endpoint configuration allowing easy updates when backend URLs change; auth.js provides authentication helper functions including token storage, retrieval, and validation; login.js implements login form handling, OTP verification, and error display; register.js manages registration form submission and validation; dashboard.js fetches and displays user-specific security data; and admin.js handles administrative functions including statistics aggregation, alert management, and user administration.

The frontend communicates with the backend exclusively through RESTful API calls using the Fetch API for asynchronous HTTP requests. Responses are processed as JSON, with data dynamically rendered into the DOM. This client-server separation enables potential development of alternative interfaces including mobile applications without backend modifications.

**Application Layer (Backend):**

The application layer implements business logic, machine learning inference, and API endpoints using Flask, a Python web framework. The main application file (app.py) defines route handlers for all API endpoints including user registration, authentication, dashboard data retrieval, and administrative functions. Each route handler validates inputs, enforces authorization, executes business logic, and returns appropriate JSON responses with HTTP status codes.

The machine learning pipeline comprises two primary modules: feature_engineering.py extracts behavioral features from login events by analyzing temporal patterns, geographic locations, device characteristics, and historical user behavior. This module transforms raw login metadata into a feature vector suitable for machine learning model consumption. The anomaly_detector.py module implements the ensemble architecture loading trained models from disk, standardizing input features using the saved scaler, executing inference on all three models (Isolation Forest, One-Class SVM, Random Forest), and aggregating individual predictions into a unified anomaly score using weighted voting.

Supporting modules include config.py which centralizes configuration parameters including database connection strings, JWT secrets, security thresholds, and ML model parameters. This centralization enables environment-specific configuration without code changes. Helper functions distributed throughout the codebase handle tasks like client information extraction from HTTP headers, geolocation lookup from IP addresses, rate limit enforcement, OTP generation and validation, and JWT token creation and verification.

The application layer follows stateless design principles where each API request contains all information necessary for processing, enabling horizontal scaling by distributing requests across multiple server instances without session affinity requirements.

**Data Layer (Database):**

The data layer utilizes SQLAlchemy ORM to abstract database operations and support multiple database backends. Five entity classes map to database tables: User stores account information, authentication credentials, and aggregate risk scores; LoginHistory maintains comprehensive records of all login attempts including metadata, behavioral features, and anomaly scores; AnomalyAlert tracks security incidents with severity classifications and resolution status; IPReputation maintains reputation scores for IP addresses based on observed behavior; and OTPVerification manages two-factor authentication codes with expiration tracking.

Relationships between entities are explicitly defined: User has one-to-many relationships with LoginHistory (capturing all login attempts for a user) and AnomalyAlert (storing security incidents for a user). These relationships support cascading deletes ensuring referential integrity. Database indexes optimize query performance for common access patterns including lookups by username, IP address, and timestamp ranges.

Database initialization scripts create tables and relationships based on the ORM model definitions. Migration support enables schema evolution as requirements change, with capabilities to add fields, modify constraints, and transform data while preserving existing records.

**Integration and Data Flow:**

User interactions initiate data flows through the system. A login attempt begins with form submission from the frontend, triggering an HTTP POST request to the /api/login endpoint. The backend extracts client information from HTTP headers including IP address, user agent, and timestamp. It queries the database for the user's authentication credentials and historical login records. The feature extraction module processes this information to generate the behavioral feature vector.

The feature vector is passed to the anomaly detection ensemble which loads trained models, standardizes features, executes inference, and computes the aggregate anomaly score. This score is evaluated against configured thresholds to classify the risk level. For low-risk logins, the backend generates a JWT token and returns success. For medium-risk attempts, an OTP is generated, stored in the database with expiration time, sent to the user's email, and a challenge response is returned prompting for OTP entry. For high-risk scenarios, the login may be blocked, an anomaly alert is created in the database, and an error response is returned.

Throughout this process, the login attempt is recorded in the LoginHistory table with all metadata, features, and anomaly scores for future analysis and model retraining. This comprehensive logging enables both operational monitoring and continuous learning.

Administrative workflows follow similar patterns where the admin dashboard makes API requests to fetch system statistics, retrieve anomaly alerts, or manage users. The backend queries the database, aggregates data as necessary, and returns JSON responses for rendering in the interface.

**Security Architecture:**

Security measures are implemented at multiple layers. The frontend validates user inputs to prevent submission of malformed data, though these client-side checks are complemented by robust server-side validation since client-side controls can be bypassed. Communication between frontend and backend uses HTTPS in production to encrypt data in transit protecting against eavesdropping and man-in-the-middle attacks.

The backend implements CORS policies restricting cross-origin requests to approved domains, preventing malicious websites from making unauthorized API calls on behalf of users. JWT-based authentication requires valid tokens for accessing protected endpoints, with tokens containing signed claims that cannot be forged without knowledge of the secret key. Token expiration limits the window of vulnerability if tokens are compromised.

Database access uses parameterized queries exclusively, preventing SQL injection attacks where malicious input could modify query structure. Password storage employs bcrypt hashing with per-user salts, ensuring that even if the database is compromised, passwords cannot be easily recovered. The computationally expensive hashing algorithm also rate-limits password verification, providing inherent protection against brute force attacks.

Rate limiting middleware tracks requests per IP address and enforces thresholds preventing automated attacks from overwhelming the system. IP reputation tracking maintains persistent records of suspicious sources enabling blocking of known malicious actors.

Comprehensive audit logging records all authentication attempts, security decisions, and administrative actions creating forensic evidence for incident response and compliance demonstration.

## 4.2 Data Flow Diagram (DFD)

Data Flow Diagrams visually represent how information moves through the system, showing processes, data stores, external entities, and the flows connecting them. This section presents DFDs at multiple levels of abstraction.

**Context Diagram (Level 0 DFD):**

The context diagram provides the highest-level view, showing the system as a single process with external entities and data flows crossing the system boundary.

```
[PLACEHOLDER FOR FIGURE 4.2: Context Level DFD]

External Entities:
- User (end user accessing the system)
- Administrator (security operations personnel)
- Email System (for OTP delivery)

Data Flows:
- User → System: Registration data, Login credentials, OTP codes
- System → User: Authentication results, Dashboard data, Alerts
- Administrator → System: Configuration parameters, Alert resolutions
- System → Administrator: Statistics, Alert notifications, Audit logs
- System → Email System: OTP delivery requests
- Email System → System: Delivery confirmations
```

The context diagram establishes the system boundary and identifies all external interactions. Users and administrators represent human actors while the email system represents an external service dependency.

**Level 1 DFD:**

The Level 1 diagram decomposes the system into major processes, revealing internal data flows and data stores.

```
[PLACEHOLDER FOR FIGURE 4.3: Level 1 Data Flow Diagram]

Processes:
1.0 User Registration
2.0 User Authentication
3.0 Feature Extraction
4.0 Anomaly Detection
5.0 Decision Engine
6.0 OTP Management
7.0 Dashboard Services
8.0 Administrative Functions

Data Stores:
D1: Users Database
D2: Login History Database
D3: Anomaly Alerts Database
D4: IP Reputation Database
D5: OTP Verification Database
D6: ML Models Repository

Data Flows:

User Registration (1.0):
- Input: Registration form data from User
- Process: Validate data, hash password, create user record
- Output: User record to D1 (Users Database)
- Output: Confirmation to User

User Authentication (2.0):
- Input: Login credentials from User
- Input: User record from D1
- Input: Historical logins from D2
- Output: Client info to Feature Extraction (3.0)
- Output: Authentication result to User

Feature Extraction (3.0):
- Input: Current login metadata from Authentication (2.0)
- Input: Historical login data from D2
- Input: IP reputation from D4
- Process: Calculate behavioral features (19 features)
- Output: Feature vector to Anomaly Detection (4.0)

Anomaly Detection (4.0):
- Input: Feature vector from Feature Extraction (3.0)
- Input: Trained models from D6
- Process: Execute ensemble models, aggregate scores
- Output: Anomaly score to Decision Engine (5.0)

Decision Engine (5.0):
- Input: Anomaly score from Anomaly Detection (4.0)
- Process: Classify risk level, determine response
- Output: Allow/Challenge/Block decision to Authentication (2.0)
- Output: Alert creation to D3 (if high risk)
- Output: OTP request to OTP Management (6.0) (if challenged)

OTP Management (6.0):
- Input: OTP request from Decision Engine (5.0)
- Process: Generate OTP, set expiration
- Output: OTP record to D5
- Output: Email request to Email System
- Input: OTP verification from User
- Output: Verification result to Authentication (2.0)

Dashboard Services (7.0):
- Input: Dashboard request from User
- Input: User data from D1
- Input: Login history from D2
- Input: User alerts from D3
- Process: Aggregate and format data
- Output: Dashboard data to User

Administrative Functions (8.0):
- Input: Admin requests from Administrator
- Input: System data from D1, D2, D3, D4
- Process: Generate statistics, manage alerts, configure system
- Output: Statistics and reports to Administrator
- Output: Configuration updates to system parameters
```

This decomposition reveals the multi-stage processing pipeline where login attempts flow through authentication, feature extraction, anomaly detection, and decision-making processes before returning results to users.

**Level 2 DFD (Anomaly Detection Process):**

A more detailed view of the Anomaly Detection process (4.0) reveals the ensemble architecture:

```
[PLACEHOLDER FOR DETAILED DFD OF ML ENSEMBLE]

Sub-processes:
4.1 Load and Scale Features
4.2 Isolation Forest Inference
4.3 One-Class SVM Inference
4.4 Random Forest Inference
4.5 Score Aggregation

Data Flows:
- Feature Vector → Load and Scale (4.1)
- Scaler Parameters from D6 → Load and Scale (4.1)
- Scaled Features → IF Inference (4.2), SVM Inference (4.3), RF Inference (4.4)
- IF Model from D6 → IF Inference (4.2)
- SVM Model from D6 → SVM Inference (4.3)
- RF Model from D6 → RF Inference (4.4)
- IF Score → Score Aggregation (4.5)
- SVM Score → Score Aggregation (4.5)
- RF Score → Score Aggregation (4.5)
- Aggregation Weights from Configuration → Score Aggregation (4.5)
- Final Anomaly Score → Decision Engine (5.0)
```

This detailed view shows how the ensemble combines multiple models, each contributing its specialized perspective on the login attempt.

## 4.3 Entity Relationship Diagram (ERD)

The Entity Relationship Diagram models the database schema, showing entities (tables), attributes (columns), and relationships (foreign keys) that structure persistent data storage.

```
[PLACEHOLDER FOR FIGURE 4.4: Entity Relationship Diagram]

Entities and Attributes:

USER
- id (PK, Integer, Auto-increment)
- username (String, Unique, Not Null)
- email (String, Unique, Not Null)
- password_hash (String, Not Null)
- full_name (String)
- is_active (Boolean, Default: True)
- is_blocked (Boolean, Default: False)
- created_at (DateTime, Default: Current Time)
- last_login (DateTime, Nullable)
- risk_score (Float, Default: 0.0)

LOGIN_HISTORY
- id (PK, Integer, Auto-increment)
- user_id (FK → USER.id, Nullable for failed logins)
- timestamp (DateTime, Not Null, Default: Current Time)
- ip_address (String)
- country (String)
- city (String)
- latitude (Float)
- longitude (Float)
- device_type (String)
- browser (String)
- os (String)
- user_agent (Text)
- success (Boolean, Default: True)
- failure_reason (String)
- anomaly_score (Float, Default: 0.0)
- is_anomalous (Boolean, Default: False)
- authentication_method (String, Default: 'password')
- session_id (String)
- login_velocity (Float)
- time_since_last_login (Float)
- failed_attempts_before (Integer, Default: 0)
- device_changed (Boolean, Default: False)
- unusual_hour (Boolean, Default: False)

ANOMALY_ALERT
- id (PK, Integer, Auto-increment)
- user_id (FK → USER.id, Not Null)
- login_history_id (FK → LOGIN_HISTORY.id, Nullable)
- timestamp (DateTime, Not Null, Default: Current Time)
- anomaly_type (String)
- severity (String) [low, medium, high]
- anomaly_score (Float)
- description (Text)
- action_taken (String)
- is_resolved (Boolean, Default: False)
- resolved_at (DateTime, Nullable)
- resolved_by (String)
- notes (Text)

IP_REPUTATION
- id (PK, Integer, Auto-increment)
- ip_address (String, Unique, Not Null)
- reputation_score (Float, Default: 0.0)
- is_blocked (Boolean, Default: False)
- failed_attempts (Integer, Default: 0)
- last_seen (DateTime, Default: Current Time)
- country (String)
- notes (Text)

OTP_VERIFICATION
- id (PK, Integer, Auto-increment)
- user_id (FK → USER.id, Not Null)
- otp_code (String, Not Null)
- created_at (DateTime, Not Null, Default: Current Time)
- expires_at (DateTime, Not Null)
- is_used (Boolean, Default: False)
- is_valid (Boolean, Default: True)
- verification_type (String) [email, sms]

Relationships:

USER ←(1:N)→ LOGIN_HISTORY
- One user has many login history records
- Relationship: user.login_history (backref)
- Cascade: DELETE all login history when user is deleted

USER ←(1:N)→ ANOMALY_ALERT
- One user has many anomaly alerts
- Relationship: user.anomaly_alerts (backref)
- Cascade: DELETE all alerts when user is deleted

USER ←(1:N)→ OTP_VERIFICATION
- One user has many OTP verification records
- Relationship: Implicit through user_id foreign key
- Cascade: DELETE all OTP records when user is deleted

LOGIN_HISTORY ←(1:1)→ ANOMALY_ALERT
- One login may have one associated anomaly alert
- Relationship: Optional, not all logins generate alerts
- Cascade: None (alerts persist even if login history is cleaned)

Cardinality Notes:
- (1:N) = One-to-Many relationship
- (1:1) = One-to-One relationship
- PK = Primary Key
- FK = Foreign Key
```

**Design Rationale:**

The schema design balances normalization principles with query performance considerations. The User entity is intentionally kept lightweight containing only essential account information, avoiding bloat from frequently changing data. The decision to store aggregated risk_score on the User record trades some denormalization for query efficiency, enabling fast user listing sorted by risk without joining to login history.

Login_History captures comprehensive information about each authentication attempt, including both the raw metadata (IP, device, location) and computed features (velocity, time_since_last_login). This denormalization stores derived values that could be recomputed from raw data, but doing so would require complex queries across historical records. The stored features enable efficient model retraining and audit analysis.

The nullable user_id on Login_History accommodates failed login attempts where the username might be invalid or unknown. This design captures information about attack attempts even when they don't correspond to valid accounts, valuable for IP reputation tracking and attack pattern analysis.

Anomaly_Alert separates security incident tracking from login history, enabling alert management workflows (resolution, dismissal, escalation) without modifying login records. The optional login_history_id allows alerts to reference specific logins while also supporting alerts generated from patterns across multiple logins.

IP_Reputation maintains persistent state about IP addresses independent of user accounts, enabling blocking of malicious sources before they even attempt to authenticate. The reputation_score uses a continuous scale allowing nuanced assessment beyond simple block/allow binary decisions.

OTP_Verification tracks authentication codes with expiration and usage status, preventing code reuse and implementing time-based security. The verification_type field anticipates future expansion to SMS or other delivery channels.

**Indexing Strategy:**

Performance-critical indexes include:
- User(username): Unique index for login lookups
- User(email): Unique index for registration and recovery
- LoginHistory(user_id, timestamp): Composite index for user history queries
- LoginHistory(ip_address, timestamp): Composite index for IP-based queries
- AnomalyAlert(user_id, is_resolved): Composite index for alert management
- IPReputation(ip_address): Unique index for reputation lookups
- OTPVerification(user_id, is_used, expires_at): Composite index for OTP validation

These indexes optimize the most frequent query patterns while balancing the storage overhead and write performance impact of maintaining indexes.

## 4.4 UML Diagrams

Unified Modeling Language (UML) diagrams provide multiple perspectives on system structure and behavior. This section presents use case, class, sequence, and activity diagrams.

### 4.4.1 Use Case Diagram

The use case diagram identifies actors and their interactions with the system, capturing functional requirements from a user perspective.

```
[PLACEHOLDER FOR FIGURE 4.5: Use Case Diagram]

Actors:
- User (end user of the web application)
- Administrator (security operations personnel)
- System (automated processes)
- Email Service (external service)

User Use Cases:
1. Register Account
   - Description: Create new user account with credentials
   - Preconditions: None
   - Postconditions: User account created in database
   
2. Login to System
   - Description: Authenticate with credentials
   - Includes: Anomaly Detection, (Optional) Verify OTP
   - Preconditions: Valid user account exists
   - Postconditions: User authenticated, session token issued

3. Verify OTP
   - Description: Enter one-time password received via email
   - Preconditions: OTP has been requested and delivered
   - Postconditions: Additional authentication factor verified

4. View Dashboard
   - Description: Access personal security information
   - Preconditions: User authenticated
   - Postconditions: Dashboard data displayed

5. View Login History
   - Description: Review past login attempts and locations
   - Preconditions: User authenticated
   - Postconditions: Historical login data displayed

6. Change Password
   - Description: Update account password
   - Preconditions: User authenticated
   - Postconditions: Password hash updated in database

7. Logout
   - Description: End authenticated session
   - Preconditions: User authenticated
   - Postconditions: Session token invalidated

Administrator Use Cases:
1. View System Statistics
   - Description: Monitor aggregate system metrics
   - Preconditions: Administrator authenticated
   - Postconditions: Statistics displayed

2. Review Anomaly Alerts
   - Description: Examine security incidents
   - Preconditions: Administrator authenticated
   - Postconditions: Alerts listed with details

3. Resolve Alert
   - Description: Mark alert as investigated and resolved
   - Preconditions: Administrator authenticated, alert exists
   - Postconditions: Alert marked resolved with timestamp

4. Manage Users
   - Description: View, block, or modify user accounts
   - Preconditions: Administrator authenticated
   - Postconditions: User account modified

5. Block IP Address
   - Description: Add IP to blocklist
   - Preconditions: Administrator authenticated
   - Postconditions: IP marked as blocked in reputation database

6. Configure Thresholds
   - Description: Adjust anomaly detection sensitivity
   - Preconditions: Administrator authenticated
   - Postconditions: Configuration parameters updated

System Use Cases (Automated):
1. Detect Anomaly
   - Description: Analyze login attempt for suspicious patterns
   - Triggered by: User login attempt
   - Includes: Extract Features, Score with ML Models

2. Extract Features
   - Description: Compute behavioral features from login metadata
   - Triggered by: Detect Anomaly
   - Postconditions: Feature vector generated

3. Score with ML Models
   - Description: Execute ensemble models and aggregate scores
   - Triggered by: Detect Anomaly
   - Postconditions: Anomaly score computed

4. Generate OTP
   - Description: Create one-time password and send via email
   - Triggered by: Medium/high risk login
   - Includes: Send Email
   - Postconditions: OTP stored, email dispatched

5. Enforce Rate Limit
   - Description: Block excessive login attempts
   - Triggered by: Login attempt from rate-limited IP
   - Postconditions: Request rejected

6. Update IP Reputation
   - Description: Adjust reputation score based on behavior
   - Triggered by: Failed login, suspicious activity
   - Postconditions: Reputation score modified

Relationships:
- User «performs» Register Account
- User «performs» Login to System
- Login to System «includes» Detect Anomaly
- Detect Anomaly «includes» Extract Features
- Detect Anomaly «includes» Score with ML Models
- Login to System «extends» Verify OTP (conditional)
- Verify OTP «includes» Generate OTP
- Generate OTP «includes» Send Email
- Email Service «performs» Send Email
- User «performs» View Dashboard
- User «performs» View Login History
- Administrator «performs» View System Statistics
- Administrator «performs» Review Anomaly Alerts
- Administrator «performs» Manage Users
```

The use case diagram captures the functional scope of the system from an external perspective, showing what the system does without specifying how it does it.

### 4.4.2 Class Diagram

The class diagram shows the object-oriented structure of the system, including classes, attributes, methods, and relationships.

```
[PLACEHOLDER FOR FIGURE 4.6: Class Diagram]

Classes:

┌─────────────────────────────────┐
│          User                   │
├─────────────────────────────────┤
│ - id: int                       │
│ - username: str                 │
│ - email: str                    │
│ - password_hash: str            │
│ - full_name: str                │
│ - is_active: bool               │
│ - is_blocked: bool              │
│ - created_at: datetime          │
│ - last_login: datetime          │
│ - risk_score: float             │
│ - login_history: List[]         │
│ - anomaly_alerts: List[]        │
├─────────────────────────────────┤
│ + set_password(password: str)   │
│ + check_password(password: str) │
│ + to_dict(): dict               │
└─────────────────────────────────┘

┌─────────────────────────────────┐
│       LoginHistory              │
├─────────────────────────────────┤
│ - id: int                       │
│ - user_id: int                  │
│ - timestamp: datetime           │
│ - ip_address: str               │
│ - country: str                  │
│ - city: str                     │
│ - latitude: float               │
│ - longitude: float              │
│ - device_type: str              │
│ - browser: str                  │
│ - os: str                       │
│ - user_agent: str               │
│ - success: bool                 │
│ - failure_reason: str           │
│ - anomaly_score: float          │
│ - is_anomalous: bool            │
│ - authentication_method: str    │
│ - session_id: str               │
│ - login_velocity: float         │
│ - time_since_last_login: float  │
│ - failed_attempts_before: int   │
│ - device_changed: bool          │
│ - unusual_hour: bool            │
│ - user: User                    │
├─────────────────────────────────┤
│ + to_dict(): dict               │
└─────────────────────────────────┘

┌─────────────────────────────────┐
│      AnomalyAlert               │
├─────────────────────────────────┤
│ - id: int                       │
│ - user_id: int                  │
│ - login_history_id: int         │
│ - timestamp: datetime           │
│ - anomaly_type: str             │
│ - severity: str                 │
│ - anomaly_score: float          │
│ - description: str              │
│ - action_taken: str             │
│ - is_resolved: bool             │
│ - resolved_at: datetime         │
│ - resolved_by: str              │
│ - notes: str                    │
│ - user: User                    │
├─────────────────────────────────┤
│ + to_dict(): dict               │
└─────────────────────────────────┘

┌─────────────────────────────────┐
│      FeatureExtractor           │
├─────────────────────────────────┤
│ - config: Config                │
│ - suspicious_hours: List[int]   │
├─────────────────────────────────┤
│ + __init__(config: Config)      │
│ + extract_features(login_data,  │
│     user_history, db_session)   │
│     : dict                      │
│ - _calculate_distance(lat1,     │
│     lon1, lat2, lon2): float    │
│ - _encode_device_type(device):  │
│     int                         │
│ - _encode_browser(browser): int │
│ - _encode_os(os): int           │
└─────────────────────────────────┘

┌─────────────────────────────────┐
│      AnomalyDetector            │
├─────────────────────────────────┤
│ - config: Config                │
│ - isolation_forest: IsolationF  │
│ - random_forest: RandomForestC  │
│ - one_class_svm: OneClassSVM    │
│ - scaler: StandardScaler        │
│ - is_trained: bool              │
│ - model_path: str               │
├─────────────────────────────────┤
│ + __init__(config: Config)      │
│ + train_models(X_train, y_train)│
│     : AnomalyDetector           │
│ + predict_anomaly_score(X):     │
│     (float, dict)               │
│ + save_models()                 │
│ + load_models()                 │
│ - _normalize_if_score(score)    │
│ - _normalize_svm_score(score)   │
│ - _classify_severity(score)     │
└─────────────────────────────────┘

┌─────────────────────────────────┐
│           Config                │
├─────────────────────────────────┤
│ + SECRET_KEY: str               │
│ + SQLALCHEMY_DATABASE_URI: str  │
│ + JWT_SECRET_KEY: str           │
│ + JWT_ACCESS_TOKEN_EXPIRES: td  │
│ + MAX_LOGIN_ATTEMPTS: int       │
│ + ANOMALY_THRESHOLD_LOW: float  │
│ + ANOMALY_THRESHOLD_HIGH: float │
│ + MODEL_PATH: str               │
│ + MAX_LOGIN_VELOCITY_KM: int    │
│ + SUSPICIOUS_LOGIN_HOURS: List  │
│ + CORS_ORIGINS: List[str]       │
└─────────────────────────────────┘

Relationships:
- User ◆────── LoginHistory (composition, 1:N)
- User ◆────── AnomalyAlert (composition, 1:N)
- FeatureExtractor ◇────── Config (aggregation)
- AnomalyDetector ◇────── Config (aggregation)
- AnomalyDetector *────── IsolationForest (composition)
- AnomalyDetector *────── RandomForestClassifier (composition)
- AnomalyDetector *────── OneClassSVM (composition)
- AnomalyDetector *────── StandardScaler (composition)

Class Stereotypes:
- «entity» User, LoginHistory, AnomalyAlert, IPReputation, OTPVerification
- «service» FeatureExtractor, AnomalyDetector
- «configuration» Config
```

The class diagram reveals the object-oriented structure, showing how data models interact with service components. Entity classes map directly to database tables while service classes encapsulate business logic.

### 4.4.3 Sequence Diagram

Sequence diagrams show interactions between objects over time, illustrating the flow of messages for specific scenarios.

**Scenario: Successful Login with Low Risk**

```
[PLACEHOLDER FOR FIGURE 4.7: Sequence Diagram - Login Process]

Actors/Objects:
- User (actor)
- LoginPage (frontend)
- Flask API (backend)
- Database (data store)
- FeatureExtractor (service)
- AnomalyDetector (service)

Sequence:

1. User → LoginPage: Enter credentials
2. LoginPage → Flask API: POST /api/login {username, password}
3. Flask API → Flask API: get_client_info(request)
4. Flask API → Database: SELECT user WHERE username=?
5. Database → Flask API: User record
6. Flask API → Flask API: user.check_password(password)
7. Flask API → Database: SELECT login_history WHERE user_id=? ORDER BY timestamp DESC
8. Database → Flask API: Historical logins
9. Flask API → FeatureExtractor: extract_features(login_data, history, db)
10. FeatureExtractor → FeatureExtractor: Calculate 19 features
11. FeatureExtractor → Flask API: Feature vector
12. Flask API → AnomalyDetector: predict_anomaly_score(features)
13. AnomalyDetector → AnomalyDetector: Load models, scale features
14. AnomalyDetector → AnomalyDetector: isolation_forest.predict()
15. AnomalyDetector → AnomalyDetector: one_class_svm.predict()
16. AnomalyDetector → AnomalyDetector: random_forest.predict_proba()
17. AnomalyDetector → AnomalyDetector: Aggregate scores with weights
18. AnomalyDetector → Flask API: anomaly_score=0.15, model_scores
19. Flask API → Flask API: Classify risk: LOW (score < 0.3)
20. Flask API → Flask API: create_access_token(user_id, username)
21. Flask API → Database: INSERT INTO login_history (...)
22. Database → Flask API: Success
23. Flask API → Database: UPDATE user SET last_login=?, risk_score=?
24. Database → Flask API: Success
25. Flask API → LoginPage: {success: true, token: "jwt...", risk_score: 0.15}
26. LoginPage → LoginPage: Store token in localStorage
27. LoginPage → User: Redirect to dashboard
```

**Scenario: Medium Risk Login Requiring OTP**

```
Sequence (differs from above after step 18):

19. Flask API → Flask API: Classify risk: MEDIUM (0.3 ≤ score < 0.8)
20. Flask API → Flask API: generate_otp()
21. Flask API → Database: INSERT INTO otp_verification (user_id, code, expires_at)
22. Database → Flask API: Success
23. Flask API → Email Service: Send OTP email
24. Email Service → Flask API: Email queued
25. Flask API → Database: INSERT INTO login_history (success=false, ...)
26. Database → Flask API: Success
27. Flask API → Database: INSERT INTO anomaly_alert (severity='medium', ...)
28. Database → Flask API: Success
29. Flask API → LoginPage: {otp_required: true, message: "Check email for OTP"}
30. LoginPage → User: Display OTP input form
31. User → LoginPage: Enter OTP code
32. LoginPage → Flask API: POST /api/verify-otp {username, otp}
33. Flask API → Database: SELECT otp WHERE user_id=? AND code=? AND is_used=false
34. Database → Flask API: OTP record
35. Flask API → Flask API: Check expiration, validate code
36. Flask API → Database: UPDATE otp SET is_used=true
37. Database → Flask API: Success
38. Flask API → Flask API: create_access_token(user_id, username)
39. Flask API → Database: UPDATE login_history SET success=true
40. Database → Flask API: Success
41. Flask API → LoginPage: {success: true, token: "jwt..."}
42. LoginPage → LoginPage: Store token
43. LoginPage → User: Redirect to dashboard
```

These sequence diagrams illustrate the temporal ordering of interactions, showing how components collaborate to achieve functional objectives.

### 4.4.4 Activity Diagram

Activity diagrams model workflows and business processes, showing decision points, parallel activities, and control flow.

**Anomaly Detection and Response Workflow**

```
[PLACEHOLDER FOR FIGURE 4.8: Activity Diagram - Anomaly Detection]

Activities:

[Start]
  ↓
[Receive Login Request]
  ↓
[Extract Client Info from Headers]
  ↓
<Decision: IP Blocked?>
  Yes → [Return Error: IP Blocked] → [End]
  No ↓
[Check Rate Limit for IP]
  ↓
<Decision: Rate Limit Exceeded?>
  Yes → [Block IP Address] → [Return Error: Too Many Attempts] → [End]
  No ↓
[Retrieve User Record from Database]
  ↓
<Decision: User Exists?>
  No → [Log Failed Attempt] → [Return Error: Invalid Credentials] → [End]
  Yes ↓
[Verify Password Hash]
  ↓
<Decision: Password Correct?>
  No → [Increment Failed Count] → [Update IP Reputation] → [Log Failed Attempt] → [Return Error: Invalid Credentials] → [End]
  Yes ↓
[Retrieve User Login History]
  ↓
[Fork: Parallel Activities]
  ├─[Extract Temporal Features]
  ├─[Extract Geographic Features]
  ├─[Extract Device Features]
  └─[Extract Behavioral Features]
[Join: Combine Features]
  ↓
[Create Feature Vector (19 features)]
  ↓
[Load ML Models and Scaler]
  ↓
[Standardize Features]
  ↓
[Fork: Parallel Model Execution]
  ├─[Isolation Forest Inference] → [IF Score]
  ├─[One-Class SVM Inference] → [SVM Score]
  └─[Random Forest Inference] → [RF Score]
[Join: Collect Model Scores]
  ↓
[Weighted Aggregation: (IF×0.35 + SVM×0.35 + RF×0.30)]
  ↓
[Compute Final Anomaly Score]
  ↓
[Log Login Attempt with Score]
  ↓
<Decision: Anomaly Score?>
  Score < 0.3 (Low Risk):
    ↓
    [Generate JWT Token]
    ↓
    [Update User Last Login]
    ↓
    [Return Success with Token]
    ↓
    [End]
  
  0.3 ≤ Score < 0.8 (Medium Risk):
    ↓
    [Generate OTP Code]
    ↓
    [Store OTP in Database with Expiration]
    ↓
    [Send OTP via Email]
    ↓
    [Create Anomaly Alert (Medium Severity)]
    ↓
    [Return OTP Required Response]
    ↓
    [Wait for OTP Verification]
    ↓
    <Decision: OTP Valid?>
      No → [Return Error: Invalid OTP] → [End]
      Yes ↓
    [Generate JWT Token]
    ↓
    [Update Login Success]
    ↓
    [Return Success with Token]
    ↓
    [End]
  
  Score ≥ 0.8 (High Risk):
    ↓
    [Create Anomaly Alert (High Severity)]
    ↓
    [Notify Administrators]
    ↓
    [Update IP Reputation (Increase Suspicion)]
    ↓
    <Decision: Block Account?>
      Yes → [Mark User as Blocked] → [Return Error: Account Blocked] → [End]
      No ↓
    [Require Enhanced Verification]
    ↓
    [Return Challenge Required]
    ↓
    [End]
```

The activity diagram shows the complete workflow including decision points, parallel processing, and alternative paths based on risk classification.

## 4.5 Database Design

The database design section provides detailed specifications for each table, including field types, constraints, indexes, and design rationale.

```
[PLACEHOLDER FOR FIGURE 4.9: Database Schema Diagram]

Table: users
┌──────────────────┬──────────────┬────────────┬─────────┬─────────┐
│ Column           │ Type         │ Null       │ Default │ Index   │
├──────────────────┼──────────────┼────────────┼─────────┼─────────┤
│ id               │ INTEGER      │ NOT NULL   │ AUTO    │ PK      │
│ username         │ VARCHAR(100) │ NOT NULL   │ -       │ UNIQUE  │
│ email            │ VARCHAR(150) │ NOT NULL   │ -       │ UNIQUE  │
│ password_hash    │ VARCHAR(255) │ NOT NULL   │ -       │ -       │
│ full_name        │ VARCHAR(200) │ NULL       │ -       │ -       │
│ is_active        │ BOOLEAN      │ NOT NULL   │ TRUE    │ -       │
│ is_blocked       │ BOOLEAN      │ NOT NULL   │ FALSE   │ INDEX   │
│ created_at       │ DATETIME     │ NOT NULL   │ NOW()   │ -       │
│ last_login       │ DATETIME     │ NULL       │ -       │ -       │
│ risk_score       │ FLOAT        │ NOT NULL   │ 0.0     │ INDEX   │
└──────────────────┴──────────────┴────────────┴─────────┴─────────┘

Table: login_history
┌────────────────────────┬──────────────┬────────────┬─────────┬─────────┐
│ Column                 │ Type         │ Null       │ Default │ Index   │
├────────────────────────┼──────────────┼────────────┼─────────┼─────────┤
│ id                     │ INTEGER      │ NOT NULL   │ AUTO    │ PK      │
│ user_id                │ INTEGER      │ NULL       │ -       │ FK, IX  │
│ timestamp              │ DATETIME     │ NOT NULL   │ NOW()   │ IX      │
│ ip_address             │ VARCHAR(50)  │ NULL       │ -       │ IX      │
│ country                │ VARCHAR(100) │ NULL       │ -       │ -       │
│ city                   │ VARCHAR(100) │ NULL       │ -       │ -       │
│ latitude               │ FLOAT        │ NULL       │ -       │ -       │
│ longitude              │ FLOAT        │ NULL       │ -       │ -       │
│ device_type            │ VARCHAR(50)  │ NULL       │ -       │ -       │
│ browser                │ VARCHAR(100) │ NULL       │ -       │ -       │
│ os                     │ VARCHAR(100) │ NULL       │ -       │ -       │
│ user_agent             │ TEXT         │ NULL       │ -       │ -       │
│ success                │ BOOLEAN      │ NOT NULL   │ TRUE    │ IX      │
│ failure_reason         │ VARCHAR(200) │ NULL       │ -       │ -       │
│ anomaly_score          │ FLOAT        │ NOT NULL   │ 0.0     │ IX      │
│ is_anomalous           │ BOOLEAN      │ NOT NULL   │ FALSE   │ IX      │
│ authentication_method  │ VARCHAR(50)  │ NOT NULL   │'password'│ -      │
│ session_id             │ VARCHAR(100) │ NULL       │ -       │ -       │
│ login_velocity         │ FLOAT        │ NULL       │ -       │ -       │
│ time_since_last_login  │ FLOAT        │ NULL       │ -       │ -       │
│ failed_attempts_before │ INTEGER      │ NOT NULL   │ 0       │ -       │
│ device_changed         │ BOOLEAN      │ NOT NULL   │ FALSE   │ -       │
│ unusual_hour           │ BOOLEAN      │ NOT NULL   │ FALSE   │ -       │
└────────────────────────┴──────────────┴────────────┴─────────┴─────────┘

Foreign Keys:
- user_id REFERENCES users(id) ON DELETE SET NULL

Indexes:
- idx_login_user_time: (user_id, timestamp DESC)
- idx_login_ip_time: (ip_address, timestamp DESC)
- idx_login_anomaly: (is_anomalous, severity)

Table: anomaly_alerts
┌──────────────────┬──────────────┬────────────┬─────────┬─────────┐
│ Column           │ Type         │ Null       │ Default │ Index   │
├──────────────────┼──────────────┼────────────┼─────────┼─────────┤
│ id               │ INTEGER      │ NOT NULL   │ AUTO    │ PK      │
│ user_id          │ INTEGER      │ NOT NULL   │ -       │ FK, IX  │
│ login_history_id │ INTEGER      │ NULL       │ -       │ FK      │
│ timestamp        │ DATETIME     │ NOT NULL   │ NOW()   │ IX      │
│ anomaly_type     │ VARCHAR(100) │ NULL       │ -       │ -       │
│ severity         │ VARCHAR(20)  │ NULL       │ -       │ IX      │
│ anomaly_score    │ FLOAT        │ NULL       │ -       │ -       │
│ description      │ TEXT         │ NULL       │ -       │ -       │
│ action_taken     │ VARCHAR(100) │ NULL       │ -       │ -       │
│ is_resolved      │ BOOLEAN      │ NOT NULL   │ FALSE   │ IX      │
│ resolved_at      │ DATETIME     │ NULL       │ -       │ -       │
│ resolved_by      │ VARCHAR(100) │ NULL       │ -       │ -       │
│ notes            │ TEXT         │ NULL       │ -       │ -       │
└──────────────────┴──────────────┴────────────┴─────────┴─────────┘

Foreign Keys:
- user_id REFERENCES users(id) ON DELETE CASCADE
- login_history_id REFERENCES login_history(id) ON DELETE SET NULL

Indexes:
- idx_alert_user_resolved: (user_id, is_resolved)
- idx_alert_severity_time: (severity, timestamp DESC)

Table: ip_reputation
┌──────────────────┬──────────────┬────────────┬─────────┬─────────┐
│ Column           │ Type         │ Null       │ Default │ Index   │
├──────────────────┼──────────────┼────────────┼─────────┼─────────┤
│ id               │ INTEGER      │ NOT NULL   │ AUTO    │ PK      │
│ ip_address       │ VARCHAR(50)  │ NOT NULL   │ -       │ UNIQUE  │
│ reputation_score │ FLOAT        │ NOT NULL   │ 0.0     │ -       │
│ is_blocked       │ BOOLEAN      │ NOT NULL   │ FALSE   │ IX      │
│ failed_attempts  │ INTEGER      │ NOT NULL   │ 0       │ -       │
│ last_seen        │ DATETIME     │ NOT NULL   │ NOW()   │ -       │
│ country          │ VARCHAR(100) │ NULL       │ -       │ -       │
│ notes            │ TEXT         │ NULL       │ -       │ -       │
└──────────────────┴──────────────┴────────────┴─────────┴─────────┘

Indexes:
- idx_ip_blocked: (is_blocked, last_seen DESC)

Table: otp_verification
┌──────────────────┬──────────────┬────────────┬─────────┬─────────┐
│ Column           │ Type         │ Null       │ Default │ Index   │
├──────────────────┼──────────────┼────────────┼─────────┼─────────┤
│ id               │ INTEGER      │ NOT NULL   │ AUTO    │ PK      │
│ user_id          │ INTEGER      │ NOT NULL   │ -       │ FK, IX  │
│ otp_code         │ VARCHAR(10)  │ NOT NULL   │ -       │ -       │
│ created_at       │ DATETIME     │ NOT NULL   │ NOW()   │ -       │
│ expires_at       │ DATETIME     │ NOT NULL   │ -       │ IX      │
│ is_used          │ BOOLEAN      │ NOT NULL   │ FALSE   │ IX      │
│ is_valid         │ BOOLEAN      │ NOT NULL   │ TRUE    │ -       │
│ verification_type│ VARCHAR(50)  │ NULL       │ -       │ -       │
└──────────────────┴──────────────┴────────────┴─────────┴─────────┘

Foreign Keys:
- user_id REFERENCES users(id) ON DELETE CASCADE

Indexes:
- idx_otp_user_valid: (user_id, is_used, expires_at)
```

**Design Considerations:**

**Data Types:** VARCHAR lengths are sized to accommodate realistic values with margin for variation. TEXT fields are used for potentially long content like user agents and notes. FLOAT is used for continuous numeric values like scores and geographic coordinates. INTEGER for identifiers and counts. DATETIME for timestamps. BOOLEAN for binary flags.

**Nullability:** Fields are nullable only when legitimately optional. Failed login attempts may not have valid user_id. Geographic coordinates may be unavailable for some IP addresses. Optional foreign keys like login_history_id on anomaly_alerts accommodate alerts not tied to specific logins.

**Defaults:** Sensible defaults reduce application logic complexity. Booleans default to appropriate values (is_active=TRUE, is_blocked=FALSE). Timestamps default to current time for audit fields. Numeric scores default to 0.0.

**Indexes:** Indexes optimize frequent query patterns:
- UNIQUE indexes on username and email enforce business rules at database level
- Composite indexes on (user_id, timestamp) optimize user history queries
- Indexes on boolean flags (is_blocked, is_anomalous, is_resolved) speed up filtered queries
- Indexes on foreign keys improve join performance

**Cascading:** CASCADE delete for anomaly_alerts and otp_verification ensures referential integrity when users are deleted. SET NULL for login_history.user_id preserves attack data even if targeted user is deleted. SET NULL for anomaly_alert.login_history_id allows login history cleanup without losing alerts.

## 4.6 Summary

This chapter has presented comprehensive system design documentation spanning multiple perspectives. The system architecture section described the three-tier structure separating presentation, application, and data layers. The RESTful API design provides clean interfaces between frontend and backend. The machine learning pipeline integrates seamlessly into the authentication flow.

Data Flow Diagrams at context, Level 1, and Level 2 detail illustrate how information moves through the system from login request through feature extraction, model inference, decision making, and response generation. The diagrams reveal the multi-stage processing pipeline and parallel execution opportunities.

The Entity Relationship Diagram documents database structure with five primary entities, their attributes, relationships, and cardinality constraints. Design rationale explains trade-offs between normalization and performance, with intentional denormalization of computed features for efficiency.

UML diagrams provide multiple views: use case diagrams capture functional requirements from user and administrator perspectives; class diagrams show object-oriented structure with entity classes and service components; sequence diagrams illustrate temporal interactions for key scenarios; activity diagrams model workflows including decision points and parallel activities.

Database design specifications detail each table's schema including field types, constraints, indexes, and cascading rules. Indexing strategy optimizes frequent query patterns while managing the overhead of maintaining indexes.

Together, these design artifacts provide a complete blueprint guiding implementation. The next chapter describes how these designs were translated into working code, documenting the implementation environment, module structure, algorithms, and key code excerpts.

---

