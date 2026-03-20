# CHAPTER 5
# IMPLEMENTATION

## 5.1 Implementation Environment

The Login Anomaly Detection System was implemented using a carefully selected technology stack optimized for machine learning integration, web application development, and database management. The development environment provides a robust foundation supporting both rapid prototyping during development and reliable operation in production deployment scenarios.

**Development Platform and Operating System:**

The primary development was conducted on Windows 10/11 Professional edition with Windows Subsystem for Linux (WSL2) configured for testing cross-platform compatibility. Ubuntu 20.04 LTS running within WSL2 provided a Linux environment for validating deployment procedures and ensuring consistency with typical production server configurations. This dual-platform approach enabled identification and resolution of platform-specific issues early in the development cycle, reducing deployment risks.

**Python Runtime Environment:**

Python 3.9.7 serves as the core runtime environment, selected for its maturity, extensive library ecosystem, and strong support for machine learning frameworks. The choice of Python 3.9 specifically balances access to modern language features with stability and compatibility across the dependency stack. Virtual environment isolation using venv ensures dependency management clarity and prevents conflicts between project requirements and system-wide Python packages.

The Python environment includes pip 21.3+ for package management, enabling efficient installation and updating of dependencies. Requirements are pinned to specific versions in requirements.txt to ensure reproducible builds and consistent behavior across development, testing, and production environments. This version pinning prevents unexpected breaking changes from dependency updates while allowing controlled upgrades during maintenance cycles.

**Web Framework and Server:**

Flask 2.0.2 provides the web application framework, offering a lightweight yet powerful foundation for REST API development. Flask's minimalist philosophy aligns well with the project's microservices-inspired architecture, avoiding unnecessary complexity while providing essential features including routing, request handling, and template rendering. The framework's extensive ecosystem of extensions enables selective enhancement with capabilities like CORS support, rate limiting, and session management.

During development, Flask's built-in development server facilitates rapid iteration with automatic code reloading and detailed error reporting. For production deployment, Gunicorn 20.1.0 serves as the WSGI HTTP server, providing robust process management, worker scaling, and performance optimization. Nginx 1.18+ acts as a reverse proxy, handling SSL termination, static file serving, load balancing, and additional security controls.

**Database Systems:**

SQLite 3.35+ serves as the development database, providing zero-configuration setup, file-based storage, and excellent tooling for rapid prototyping. The serverless architecture simplifies development workflows and enables straightforward testing without requiring separate database server processes. SQLite's ACID compliance and full SQL support ensure that development accurately reflects production behavior despite the architectural differences.

For production deployment, PostgreSQL 13+ is recommended as the primary database system. PostgreSQL provides enterprise-grade features including advanced indexing, full-text search, JSON support, and robust transaction management. The migration from SQLite to PostgreSQL requires minimal code changes due to SQLAlchemy's database abstraction layer. Migration scripts handle any PostgreSQL-specific optimizations including index tuning and constraint adjustments.

**Machine Learning Framework:**

scikit-learn 1.0.1 provides the machine learning infrastructure, offering production-ready implementations of Isolation Forest, One-Class SVM, Random Forest, and StandardScaler. The library's consistent API design enables straightforward model training, evaluation, and deployment. scikit-learn's efficient implementations leverage NumPy and SciPy for numerical computation, delivering performance suitable for real-time inference during authentication flows.

NumPy 1.21.4 and pandas 1.3.4 support data manipulation and numerical computation. NumPy provides the foundation for efficient array operations, while pandas facilitates data loading, transformation, and analysis during model training and evaluation. These libraries form the core data science stack enabling feature engineering and model development.

**Frontend Technologies:**

The frontend employs standard HTML5, CSS3, and ECMAScript 6+ (JavaScript), avoiding complex build systems or single-page application frameworks. This approach reduces complexity, improves accessibility, and ensures broad browser compatibility. HTML5 semantic elements provide structure and accessibility, while CSS3 Flexbox and Grid enable responsive layouts supporting desktop and mobile devices.

JavaScript modules organize frontend code logically, separating concerns across authentication, dashboard rendering, API communication, and configuration management. The Fetch API handles asynchronous HTTP requests, providing a modern alternative to XMLHttpRequest with promise-based interfaces. This vanilla JavaScript approach avoids framework lock-in and reduces the learning curve for future maintainers.

**Development Tools and Utilities:**

Visual Studio Code 1.63+ serves as the primary integrated development environment (IDE), offering excellent Python support through the Python extension, integrated terminal access, Git integration, and powerful debugging capabilities. Alternative IDEs including PyCharm and Sublime Text are fully supported due to the project's standard structure and lack of IDE-specific dependencies.

Git 2.33+ provides version control, enabling collaboration, change tracking, and rollback capabilities. The repository structure follows conventional practices with separate directories for backend, frontend, and documentation. Meaningful commit messages and branch naming conventions facilitate understanding of development history and feature evolution.

Postman 9.4+ enables API testing and documentation during development. Collections define all endpoints with example requests and responses, facilitating both manual testing and automated API validation. This approach ensures API contracts remain stable as implementation evolves.

**Security and Cryptography:**

bcrypt 3.2.0 handles password hashing with configurable work factors enabling adjustment of computational cost as hardware capabilities evolve. The library implements industry-standard password hashing protecting credentials even if database contents are compromised.

PyJWT 2.3.0 manages JSON Web Token creation and validation for session management. Tokens include signed claims preventing forgery and configurable expiration limiting the window of vulnerability if tokens are intercepted.

**Testing Framework:**

pytest 6.2.5 provides the testing infrastructure supporting unit tests, integration tests, and fixtures. The framework's simple assertion syntax and powerful fixture system enable comprehensive test coverage without excessive boilerplate. pytest plugins extend capabilities with coverage reporting, parameterized testing, and parallel execution.

**Deployment and Operations:**

Docker 20.10+ enables containerized deployment, packaging the application with all dependencies into portable images. Docker Compose orchestrates multi-container deployments including the application server, database, and reverse proxy. This approach simplifies deployment across development, staging, and production environments while ensuring consistency.

Systemd manages service lifecycle on Linux servers, providing automatic restart on failure, logging integration, and dependency management. Service unit files define execution parameters, environment variables, and resource limits.

**Monitoring and Logging:**

Python's built-in logging module provides structured logging with configurable levels, handlers, and formatters. Logs capture authentication attempts, anomaly detections, errors, and administrative actions. Log rotation prevents unbounded disk usage while retaining historical data for auditing and troubleshooting.

Application metrics including request latency, error rates, and resource utilization can be exposed via Prometheus exporters or similar monitoring integrations. This enables proactive identification of performance degradation or capacity constraints.

The implementation environment balances developer productivity with production reliability, utilizing mature technologies with proven track records in similar applications. The modular architecture and standard interfaces enable component replacement or enhancement as requirements evolve without requiring wholesale rewrites.

## 5.2 Module Description

The system architecture comprises several cohesive modules, each encapsulating specific functionality with well-defined interfaces. This modular design promotes maintainability, testability, and potential reuse of components across projects.

### 5.2.1 User Authentication Module

The User Authentication Module manages the complete authentication lifecycle from registration through session termination. This module serves as the primary entry point for user interactions and orchestrates calls to other modules for anomaly detection and decision making.

**Registration Functionality:**

The registration process accepts user-provided information including username, email address, password, and optional full name. Input validation ensures data integrity and security:

- Username validation checks length constraints (3-50 characters), permitted character sets (alphanumeric plus underscore and hyphen), and uniqueness within the user database.
- Email validation verifies format conformance using regular expressions and checks uniqueness to prevent duplicate accounts.
- Password validation enforces minimum complexity requirements including minimum length (8 characters), presence of uppercase and lowercase letters, inclusion of digits, and optionally special characters.

Upon successful validation, the system hashes the password using bcrypt with an automatically generated per-user salt. The computational cost factor (work factor) is configured at 12 rounds by default, providing strong protection against brute force attacks while maintaining acceptable performance for legitimate authentication attempts. The hashed password, never the plaintext, is stored in the database alongside user profile information.

**Login Workflow Implementation:**

The login workflow implements the multi-stage pipeline described in the research paper, integrating pre-filtering, feature extraction, anomaly detection, and adaptive authentication:

1. **Client Information Extraction:** HTTP headers including User-Agent, X-Forwarded-For, and Accept-Language are parsed to extract device type, browser, operating system, and IP address. The user-agents library facilitates parsing of complex User-Agent strings into structured data.

2. **Geolocation Lookup:** The IP address is resolved to geographic coordinates and location information. In development, a simplified lookup returns mock data. Production deployments integrate MaxMind GeoIP2 or similar services for accurate geolocation.

3. **Pre-filtering Checks:** Before expensive machine learning inference, lightweight checks validate that the login attempt should proceed:
   - IP reputation lookup determines if the source IP is on the block list
   - Rate limiting enforces maximum failed attempts per IP per time window
   - User account status verification ensures the account is not administratively blocked

4. **Credential Verification:** Username lookup retrieves the user record, and bcrypt validates the provided password against the stored hash. Failed attempts are logged with metadata for security auditing and IP reputation updates.

5. **Historical Data Retrieval:** Upon successful credential verification, the system retrieves the user's recent login history (last 50 successful logins) providing context for behavioral analysis.

6. **Feature Extraction Invocation:** Login metadata and historical data are passed to the Feature Extraction Module (described in 5.2.2) which computes the 19-dimensional behavioral feature vector.

7. **Anomaly Detection Execution:** The feature vector is submitted to the Anomaly Detection Module (5.2.3) which executes the machine learning ensemble and returns an anomaly score between 0.0 (safe) and 1.0 (highly suspicious).

8. **Decision Engine Evaluation:** The Decision Engine Module (5.2.4) classifies risk level based on the anomaly score and configuration thresholds, determining the appropriate response:
   - Low risk (score < 0.3): Generate JWT access token and return success
   - Medium risk (0.3 ≤ score < 0.8): Initiate OTP challenge workflow
   - High risk (score ≥ 0.8): Potentially block login, create high-severity alert, and notify administrators

9. **Login Recording:** Regardless of outcome, all login attempts are recorded in the login_history table with complete metadata, computed features, anomaly scores, and success/failure status. This comprehensive logging supports audit requirements, incident investigation, and future model retraining.

**OTP Challenge Workflow:**

When medium or high-risk logins trigger OTP requirements, the authentication flow extends to include two-factor verification:

1. **OTP Generation:** A cryptographically random 6-digit code is generated using Python's secrets module ensuring unpredictability. Alternative implementations could use time-based OTP (TOTP) algorithms for enhanced security.

2. **Database Storage:** The OTP code, user ID, creation timestamp, and expiration time (5 minutes from creation) are stored in the otp_verification table. The is_used flag prevents code reuse, and is_valid enables administrative invalidation if needed.

3. **Email Delivery:** The OTP code is dispatched to the user's registered email address via SMTP integration or email service provider API. Production deployments utilize reliable email services like SendGrid, Amazon SES, or similar.

4. **Challenge Response:** The API returns a 200 OK response with `otp_required: true`, prompting the frontend to display the OTP entry form.

5. **OTP Verification:** When the user submits the OTP code, a separate /api/verify-otp endpoint validates the code against stored records, checking code match, expiration status, and usage status. Upon successful verification, the code is marked used, and a JWT token is generated granting access.

6. **Failure Handling:** Invalid or expired OTP codes return error responses allowing retry up to a maximum threshold before requiring re-authentication. This prevents brute force OTP guessing while accommodating legitimate entry errors.

**Session Management:**

JWT (JSON Web Tokens) provide stateless session management enabling horizontal scaling without shared session storage. Token structure includes:

- **Header:** Algorithm (HS256) and token type (JWT)
- **Payload:** User ID, username, issued-at timestamp, and expiration time
- **Signature:** HMAC-SHA256 signature using secret key ensuring tamper detection

Tokens expire after configurable duration (default 24 hours) balancing security and user convenience. The frontend stores tokens in browser localStorage and includes them in Authorization headers for subsequent authenticated requests. Token validation middleware verifies signatures, expiration, and payload integrity before processing protected endpoints.

**Logout Functionality:**

The logout process invalidates client-side tokens by removing them from localStorage. The stateless JWT design means server-side token revocation requires additional infrastructure (token blacklisting or Redis-based session storage). For most use cases, client-side removal combined with short token lifespans provides adequate security.

### 5.2.2 Feature Extraction Module

The Feature Extraction Module transforms raw login metadata into structured numerical features suitable for machine learning model input. This module implements the feature engineering methodology from the research paper, computing 19 distinct features across temporal, geographic, device, and behavioral dimensions.

**Temporal Feature Extraction:**

Temporal features capture patterns in login timing that may indicate suspicious activity:

1. **hour_of_day (0-23):** Extracted from login timestamp, representing the hour in which the login occurred. This feature enables detection of unusual access times for users with regular schedules.

2. **day_of_week (0-6):** Monday=0 through Sunday=6, enabling identification of weekend vs. weekday patterns. Business users typically show strong weekday bias while personal accounts may exhibit different patterns.

3. **is_weekend (0 or 1):** Binary feature flagging Saturday/Sunday logins, providing a simplified alternative to full day_of_week for models that benefit from categorical reduction.

4. **unusual_hour (0 or 1):** Computed by comparing current hour against the user's historical distribution. Hours falling outside the 90th percentile of typical login times are flagged. Configuration allows manual specification of suspicious hours (e.g., 2-5 AM for business accounts).

**Geographic Feature Extraction:**

Geographic features detect impossible travel scenarios and location changes:

1. **latitude and longitude:** Decimal degree coordinates extracted from geolocation service or stored from previous successful login.

2. **country and city:** String location identifiers encoded to numeric values using label encoding or one-hot encoding depending on cardinality.

3. **login_velocity (km):** Calculated using the Haversine formula to determine great-circle distance between current login coordinates and previous login coordinates. Impossibly high velocities (e.g., 1000+ km in 1 hour) indicate either credential compromise or geolocation error.

4. **country_changed (0 or 1):** Binary flag indicating whether the login originates from a different country than the previous successful login. International travel is legitimate but less common than domestic access, warranting higher scrutiny.

**Haversine Distance Calculation:**

The module implements the Haversine formula for computing distance between geographic coordinate pairs:

```python
def _calculate_distance(self, lat1, lon1, lat2, lon2):
    """Calculate distance in kilometers using Haversine formula"""
    R = 6371  # Earth's radius in kilometers
    
    # Convert to radians
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    
    # Haversine formula
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    return R * c
```

**Device Feature Extraction:**

Device characteristics help identify account takeover attempts where attackers use different devices than legitimate users:

1. **device_type:** Extracted from User-Agent string, categorized as mobile, tablet, desktop, or unknown. Encoded as integers 0-3 for model consumption.

2. **browser_type:** Browser identification (Chrome, Firefox, Safari, Edge, etc.) encoded numerically. The user-agents library handles parsing of complex User-Agent strings.

3. **os_type:** Operating system (Windows, macOS, Linux, iOS, Android) encoded numerically.

4. **device_changed (0 or 1):** Binary feature flagging whether device_type, browser, or OS differs from the previous successful login. Legitimate users occasionally change devices, but unexpected device changes warrant scrutiny.

**User-Agent Parsing:**

The user-agents library provides robust parsing despite the complexity and inconsistency of User-Agent strings:

```python
from user_agents import parse as parse_user_agent

user_agent_string = request.headers.get('User-Agent', '')
ua = parse_user_agent(user_agent_string)

device_type = ua.device.family
browser = ua.browser.family
os = ua.os.family
```

**Behavioral Feature Extraction:**

Behavioral features analyze patterns in the user's authentication history:

1. **time_since_last_login (hours):** Elapsed time between current login and most recent successful login. Extended absences might indicate compromised dormant accounts.

2. **failed_login_ratio:** Proportion of failed attempts among the last 10 login attempts. High failure rates suggest brute force attacks or password guessing.

3. **failed_attempts_before:** Count of failed attempts since last successful login. Rapid sequences of failures followed by success may indicate credential stuffing with multiple username/password combinations.

4. **login_frequency_24h:** Number of successful logins in the past 24 hours. Abnormally high frequency might indicate automated access or credential sharing.

5. **avg_login_interval:** Average time between consecutive logins across recent history. Deviations from typical patterns may indicate behavior change.

**IP Reputation Features:**

Features derived from IP address reputation:

1. **ip_reputation_score (0.0-1.0):** Retrieved from ip_reputation table, representing cumulative assessment based on historical behavior. Higher scores indicate more suspicious sources.

2. **ip_failed_attempts:** Recent failed login count from this IP across all user accounts. High values indicate potential attacker probing.

**Feature Vector Assembly:**

After computing individual features, the module assembles them into a 19-dimensional NumPy array maintaining consistent feature ordering. Missing values (e.g., for first-time logins without history) are handled through default values (zeros or medians). The feature vector is returned to the calling authentication module for submission to anomaly detection.

**Encoding Strategies:**

Categorical variables (device_type, browser, os, country) require numeric encoding for machine learning models. The implementation uses label encoding, assigning consecutive integers to categories. An alternative approach would use one-hot encoding, creating binary features for each category, but this increases dimensionality which can impact model performance with limited training data.

### 5.2.3 Machine Learning Module

The Machine Learning Module implements the ensemble anomaly detection architecture, combining three complementary models: Isolation Forest for unsupervised outlier detection, One-Class SVM for boundary-based anomaly identification, and Random Forest Classifier for supervised pattern recognition.

**Model Architecture:**

Each model provides a different perspective on the feature space:

**Isolation Forest** operates on the principle that anomalies are "few and different," thus easier to isolate through random partitioning. The algorithm constructs multiple decision trees by randomly selecting features and split values. Anomalous instances require fewer splits to isolate than normal instances. The anomaly score is derived from the average path length across all trees.

Configuration parameters:
- `n_estimators=100`: Number of trees in the forest
- `contamination=0.1`: Expected proportion of outliers in training data
- `random_state=42`: Seed for reproducibility
- `n_jobs=-1`: Parallel processing using all available CPU cores

**One-Class SVM** learns a decision boundary around the normal class in feature space. The algorithm maps features to high-dimensional space via kernel functions (RBF kernel by default) and finds the hyperplane that best separates normal instances from the origin. The signed distance from a point to the boundary serves as the anomaly score.

Configuration parameters:
- `kernel='rbf'`: Radial Basis Function kernel for non-linear boundaries
- `gamma='auto'`: Kernel coefficient (automatically computed as 1/n_features)
- `nu=0.1`: Upper bound on fraction of training errors and lower bound on fraction of support vectors

**Random Forest Classifier** operates as a supervised ensemble of decision trees, each trained on bootstrap samples of the training data. During prediction, each tree votes for a class label, and the proportion of votes serves as a probability estimate. This model requires labeled training data with both normal and anomalous examples.

Configuration parameters:
- `n_estimators=100`: Number of decision trees
- `max_depth=10`: Maximum tree depth preventing overfitting
- `random_state=42`: Reproducibility seed
- `n_jobs=-1`: Parallel execution
- `class_weight='balanced'`: Adjust for imbalanced training data

**Training Workflow:**

Model training follows a standardized workflow:

1. **Data Loading:** Historical login data with labeled anomaly status is loaded from the database. Normal logins are labeled 0, anomalous logins labeled 1.

2. **Feature Extraction:** The feature extraction logic processes each historical login, generating feature vectors matching the 19-dimensional structure used during inference.

3. **Train-Test Split:** Data is partitioned (typically 80% training, 20% testing) for evaluation.

4. **Feature Scaling:** StandardScaler computes mean and standard deviation for each feature across the training set, then transforms features to zero mean and unit variance. This normalization prevents features with large numeric ranges from dominating distance calculations.

```python
from sklearn.preprocessing import StandardScaler

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)
```

5. **Unsupervised Model Training:** Isolation Forest and One-Class SVM train on normal (non-anomalous) examples only, learning the characteristics of legitimate logins.

6. **Supervised Model Training:** Random Forest trains on both normal and anomalous examples, learning decision boundaries that separate the classes.

7. **Model Persistence:** Trained models and the scaler are serialized to disk using joblib, enabling loading during application startup.

**Inference Workflow:**

During real-time login processing, inference proceeds as follows:

1. **Model Loading:** If not already in memory, trained models and scaler are loaded from persistent storage.

2. **Feature Scaling:** The input feature vector is transformed using the saved scaler's parameters.

3. **Parallel Model Execution:** All three models execute inference concurrently:
   - Isolation Forest returns anomaly score via score_samples()
   - One-Class SVM returns decision function value
   - Random Forest returns class probabilities via predict_proba()

4. **Score Normalization:** Each model's raw output is normalized to the [0, 1] range where 0 represents completely normal and 1 represents highly anomalous:

```python
def _normalize_if_score(self, score):
    """Normalize Isolation Forest score to 0-1 range"""
    # IF scores are typically in range [-0.5, 0.5]
    # More negative = more anomalous
    normalized = (-score + 0.5)
    return np.clip(normalized, 0, 1)

def _normalize_svm_score(self, score):
    """Normalize One-Class SVM score to 0-1 range"""
    # SVM: positive = inlier, negative = outlier
    # Use sigmoid transformation
    normalized = 1 / (1 + np.exp(score))
    return normalized
```

5. **Score Aggregation:** Normalized scores are combined using weighted averaging:

```python
weights = {
    'isolation_forest': 0.35,
    'one_class_svm': 0.35,
    'random_forest': 0.30
}

aggregated_score = (
    model_scores['isolation_forest'] * 0.35 +
    model_scores['one_class_svm'] * 0.35 +
    model_scores['random_forest'] * 0.30
)
```

6. **Result Return:** The aggregated anomaly score and individual model scores are returned to the calling module for decision making.

**Model Retraining:**

Periodic retraining ensures models adapt to evolving user behavior and attack patterns. Retraining can be triggered:
- On schedule (weekly, monthly)
- When accumulated new data exceeds threshold (e.g., 1000 new labeled examples)
- After detection accuracy metrics degrade below threshold
- Manually by administrators

The retraining process follows the same workflow as initial training but includes newly accumulated data. Model versioning preserves previous model generations enabling rollback if new models exhibit degraded performance.

### 5.2.4 Decision Engine Module

The Decision Engine translates anomaly scores into actionable authentication decisions, implementing the adaptive authentication framework. This module encapsulates the business logic determining how the system responds to various risk levels.

**Risk Classification:**

Anomaly scores are classified into three tiers based on configurable thresholds:

```python
def classify_risk(anomaly_score, config):
    if anomaly_score < config.ANOMALY_THRESHOLD_LOW:
        return 'low', 'Allow'
    elif anomaly_score < config.ANOMALY_THRESHOLD_HIGH:
        return 'medium', 'Challenge'
    else:
        return 'high', 'Block'
```

Default thresholds:
- ANOMALY_THRESHOLD_LOW = 0.3
- ANOMALY_THRESHOLD_HIGH = 0.8

These values were empirically determined through testing with representative data but can be adjusted based on organizational risk tolerance and observed false positive/negative rates.

**Low Risk Response (score < 0.3):**

Low-risk logins proceed without additional verification:

1. Generate JWT access token with user claims and expiration
2. Update user.last_login timestamp
3. Update user.risk_score with the current anomaly score
4. Record login in history with success=True
5. Return success response with token to client

This streamlined flow preserves user experience for clearly legitimate access attempts.

**Medium Risk Response (0.3 ≤ score < 0.8):**

Medium-risk logins trigger two-factor authentication via OTP:

1. Generate cryptographically random 6-digit OTP code
2. Calculate expiration time (5 minutes from current time)
3. Store OTP record in database with user_id, code, created_at, expires_at
4. Send OTP code to user's registered email address
5. Create anomaly alert with severity='medium' documenting the suspicious characteristics
6. Record login attempt with success=False (pending OTP verification)
7. Return response indicating OTP required: `{otp_required: true, message: "Check your email"}`

The frontend presents an OTP entry form. Upon OTP submission, the verification endpoint validates the code and, if correct, completes the login process by issuing a JWT token and updating the login record to success=True.

**High Risk Response (score ≥ 0.8):**

High-risk logins receive the most restrictive treatment:

1. Create anomaly alert with severity='high' including detailed description of suspicious factors
2. Notify administrators via email, Slack, or configured alerting mechanism
3. Update IP reputation, increasing suspicion score significantly
4. Optionally block user account (is_blocked=True) requiring administrator intervention for unlock
5. Record login attempt with success=False and failure_reason indicating high-risk detection
6. Return error response indicating access denied

Administrators review high-risk alerts through the admin dashboard, investigating whether the attempt represents a genuine threat or a false positive. Account unblocking requires administrative action ensuring human oversight of highest-risk scenarios.

**Alert Generation:**

For medium and high-risk classifications, anomaly alerts are created documenting:

- user_id: Affected user account
- login_history_id: Reference to specific login attempt
- timestamp: When alert was created
- anomaly_type: Categorization (e.g., "velocity", "device_change", "unusual_hour")
- severity: low/medium/high
- anomaly_score: Numeric score from ML models
- description: Human-readable explanation of suspicious factors
- action_taken: System response (challenged, blocked, etc.)

Alerts remain in the database for audit trails and pattern analysis.

**Adaptive Threshold Tuning:**

Organizations can adjust thresholds based on their specific security requirements and tolerance for false positives:

- **High Security Context** (e.g., financial services, healthcare): Lower thresholds (0.2 and 0.6) increasing sensitivity
- **Standard Security Context**: Default thresholds (0.3 and 0.8)
- **User-Friendly Context** (e.g., consumer applications): Higher thresholds (0.4 and 0.9) reducing friction

Threshold selection balances security effectiveness with user experience impact. Organizations should monitor false positive rates and adjust accordingly.

### 5.2.5 Admin Dashboard Module

The Admin Dashboard Module provides security operations teams with comprehensive visibility, control, and management capabilities. This web-based interface aggregates system data, presents analytics, and enables administrative actions.

**System Statistics Overview:**

The statistics dashboard presents key metrics:

- **Total Users:** Count of registered user accounts
- **Active Users:** Users who logged in within past 30 days
- **Blocked Users:** Accounts flagged for administrative review
- **Total Logins (24h/7d/30d):** Login attempt counts across time periods
- **Success Rate:** Percentage of successful authentications
- **Anomaly Detection Rate:** Percentage of logins flagged as suspicious
- **Average Risk Score:** Mean anomaly score across recent logins
- **High-Risk Alerts:** Count of unresolved high-severity alerts

These metrics are computed via SQL queries aggregating data from users, login_history, and anomaly_alerts tables. Results are cached briefly (5 minutes) to reduce database load during repeated dashboard views.

**Anomaly Alert Management:**

The alert management interface lists anomaly alerts with filtering, sorting, and detail views:

**List View** displays alerts in tabular format showing:
- Timestamp
- Username
- Severity (color-coded)
- Anomaly score
- Brief description
- Status (resolved/unresolved)

**Filters** enable narrowing display:
- Severity (low/medium/high)
- Status (resolved/unresolved)
- Date range
- Specific user

**Detail View** for individual alerts shows:
- Complete description of suspicious factors
- Login metadata (IP, location, device)
- Historical context comparing to user's typical patterns
- Individual model scores from the ensemble
- Timeline of related events
- Resolution actions available

**Resolution Actions:**
- Mark as resolved with notes documenting investigation findings
- Dismiss as false positive
- Escalate for further investigation
- Block user account if confirmed malicious
- Block source IP address

**User Management:**

The user management interface provides search, filtering, and administrative actions:

**User List** displays all accounts with:
- Username and email
- Registration date
- Last login timestamp
- Current risk score
- Account status (active/blocked)

**Search and Filter:**
- Text search by username or email
- Filter by risk score range
- Filter by account status
- Sort by various columns

**User Detail View** shows:
- Complete profile information
- Login history (last 50 logins with locations and devices)
- Anomaly alerts associated with the user
- Risk score trend over time
- Administrative notes

**User Actions:**
- Block account (preventing further logins)
- Unblock account (restoring access)
- Reset password (forcing password change on next login)
- View detailed login history
- Export user data for compliance (GDPR)

**IP Reputation Management:**

The IP management interface tracks and controls source IP addresses:

**IP List** shows:
- IP address
- Reputation score
- Failed attempt count
- Last seen timestamp
- Country of origin
- Block status

**IP Actions:**
- Block IP (preventing any logins from this address)
- Unblock IP
- Add to allowlist (trusted IP, skip anomaly detection)
- Add notes (documenting reason for blocking)

**Configuration Management:**

Administrators can adjust system parameters via the configuration interface:

**Threshold Settings:**
- ANOMALY_THRESHOLD_LOW (default 0.3)
- ANOMALY_THRESHOLD_HIGH (default 0.8)
- MAX_LOGIN_ATTEMPTS (default 5)
- RATE_LIMIT_WINDOW (default 300 seconds)

**Model Settings:**
- Enable/disable individual models
- Adjust ensemble weights
- Schedule retraining

**Email Settings:**
- SMTP configuration
- Email templates for OTPs and alerts

Changes to configuration are validated before application and logged for audit purposes.

## 5.3 Algorithm Implementation

This section details the core algorithms implemented in the system, providing pseudocode and explanation of key computational procedures.

**Algorithm 1: Login Anomaly Detection (Main Workflow)**

```
ALGORITHM: DetectLoginAnomaly
INPUT: username, password, client_metadata
OUTPUT: authentication_result, anomaly_score

1. EXTRACT client_info from client_metadata
   - ip_address ← client_metadata.ip
   - user_agent ← client_metadata.user_agent
   - Parse device_type, browser, os from user_agent
   - Lookup geolocation (latitude, longitude, country, city) from ip_address

2. PRE-FILTERING
   - ip_rep ← Query IPReputation WHERE ip_address = client_info.ip
   - IF ip_rep.is_blocked THEN
       RETURN {error: "IP blocked", success: false}
   - failed_count ← Count recent failed attempts from client_info.ip
   - IF failed_count > MAX_LOGIN_ATTEMPTS THEN
       Block ip_address
       RETURN {error: "Too many attempts", success: false}

3. CREDENTIAL VERIFICATION
   - user ← Query User WHERE username = username
   - IF user is NULL THEN
       Log failed attempt
       RETURN {error: "Invalid credentials", success: false}
   - IF NOT user.check_password(password) THEN
       Update IP reputation (increase suspicion)
       Log failed attempt
       RETURN {error: "Invalid credentials", success: false}

4. FEATURE EXTRACTION
   - user_history ← Query recent successful logins for user
   - login_data ← {client_info, geolocation, timestamp: now()}
   - features ← ExtractFeatures(login_data, user_history)

5. ANOMALY DETECTION
   - anomaly_score, model_scores ← PredictAnomalyScore(features)

6. DECISION ENGINE
   - risk_level, action ← ClassifyRisk(anomaly_score)
   
   CASE risk_level:
       WHEN 'low':
           token ← GenerateJWT(user)
           UpdateUser(last_login: now(), risk_score: anomaly_score)
           LogLogin(success: true, anomaly_score: anomaly_score)
           RETURN {success: true, token: token, risk_score: anomaly_score}
       
       WHEN 'medium':
           otp ← GenerateOTP()
           StoreOTP(user, otp, expires: now() + 5 minutes)
           SendEmail(user.email, otp)
           CreateAlert(severity: 'medium', user: user, score: anomaly_score)
           LogLogin(success: false, reason: "OTP required")
           RETURN {otp_required: true, message: "Check email for OTP"}
       
       WHEN 'high':
           CreateAlert(severity: 'high', user: user, score: anomaly_score)
           NotifyAdmins(user, anomaly_score)
           UpdateIPReputation(ip_address, increase_significantly: true)
           OPTIONALLY BlockUser(user)
           LogLogin(success: false, reason: "High risk detected")
           RETURN {error: "Access denied. Contact administrator.", success: false}

7. RETURN result
```

**Algorithm 2: Feature Extraction**

```
ALGORITHM: ExtractFeatures
INPUT: login_data (current login metadata), user_history (past logins)
OUTPUT: feature_vector (19-dimensional array)

1. INITIALIZE features ← empty dictionary

2. TEMPORAL FEATURES
   - features.hour_of_day ← login_data.timestamp.hour
   - features.day_of_week ← login_data.timestamp.weekday()
   - features.is_weekend ← 1 if day_of_week in [5,6] else 0
   - historical_hours ← [h.timestamp.hour for h in user_history]
   - unusual_threshold ← 90th percentile of historical_hours
   - features.unusual_hour ← 1 if hour_of_day not in typical range else 0

3. GEOGRAPHIC FEATURES
   - features.latitude ← login_data.latitude
   - features.longitude ← login_data.longitude
   - features.country ← EncodeCountry(login_data.country)
   - features.city ← EncodeCity(login_data.city)
   
   - IF user_history is not empty THEN
       last_login ← user_history[0]
       features.login_velocity ← HaversineDistance(
           last_login.latitude, last_login.longitude,
           login_data.latitude, login_data.longitude
       )
       features.country_changed ← 1 if last_login.country ≠ login_data.country else 0
   - ELSE
       features.login_velocity ← 0
       features.country_changed ← 0

4. DEVICE FEATURES
   - features.device_type ← EncodeDevice(login_data.device_type)
   - features.browser_type ← EncodeBrowser(login_data.browser)
   - features.os_type ← EncodeOS(login_data.os)
   
   - IF user_history is not empty THEN
       last_login ← user_history[0]
       device_changed ← (
           last_login.device_type ≠ login_data.device_type OR
           last_login.browser ≠ login_data.browser OR
           last_login.os ≠ login_data.os
       )
       features.device_changed ← 1 if device_changed else 0
   - ELSE
       features.device_changed ← 0

5. BEHAVIORAL FEATURES
   - IF user_history is not empty THEN
       last_login ← user_history[0]
       time_diff ← (login_data.timestamp - last_login.timestamp) in hours
       features.time_since_last_login ← time_diff
       
       recent_10 ← user_history[0:10]
       failed_count ← Count where h.success = false in recent_10
       features.failed_login_ratio ← failed_count / length(recent_10)
       features.failed_attempts_before ← failed_count
       
       last_24h ← Filter user_history where timestamp > (now() - 24 hours)
       features.login_frequency_24h ← Count(last_24h)
       
       intervals ← []
       FOR i in range(min(9, length(user_history)-1)):
           interval ← (user_history[i].timestamp - user_history[i+1].timestamp) in hours
           intervals.append(interval)
       features.avg_login_interval ← Mean(intervals) if intervals else 0
   - ELSE
       # First-time login - use defaults
       features.time_since_last_login ← 0
       features.failed_login_ratio ← 0
       features.failed_attempts_before ← 0
       features.login_frequency_24h ← 0
       features.avg_login_interval ← 0

6. IP REPUTATION FEATURES
   - ip_rep ← Query IPReputation WHERE ip_address = login_data.ip_address
   - IF ip_rep exists THEN
       features.ip_reputation_score ← ip_rep.reputation_score
       features.ip_failed_attempts ← ip_rep.failed_attempts
   - ELSE
       features.ip_reputation_score ← 0
       features.ip_failed_attempts ← 0

7. ASSEMBLE FEATURE VECTOR
   - feature_array ← [
       features.hour_of_day,
       features.day_of_week,
       features.is_weekend,
       features.unusual_hour,
       features.login_velocity,
       features.country_changed,
       features.device_type,
       features.browser_type,
       features.os_type,
       features.device_changed,
       features.time_since_last_login,
       features.failed_login_ratio,
       features.failed_attempts_before,
       features.login_frequency_24h,
       features.avg_login_interval,
       features.ip_reputation_score,
       features.ip_failed_attempts,
       features.latitude,
       features.longitude
   ]

8. RETURN feature_array (19 dimensions)
```

**Algorithm 3: Ensemble Anomaly Score Prediction**

```
ALGORITHM: PredictAnomalyScore
INPUT: feature_vector (19-dimensional array)
OUTPUT: aggregated_score (float 0.0-1.0), individual_scores (dictionary)

1. LOAD MODELS (if not already in memory)
   - isolation_forest ← Load from disk
   - one_class_svm ← Load from disk
   - random_forest ← Load from disk
   - scaler ← Load StandardScaler from disk

2. SCALE FEATURES
   - scaled_features ← scaler.transform(feature_vector)
   - # Applies: (feature - mean) / std_deviation

3. PARALLEL MODEL EXECUTION

   3a. ISOLATION FOREST
   - if_raw_score ← isolation_forest.score_samples(scaled_features)
   - # Raw scores typically in [-0.5, 0.5], more negative = more anomalous
   - if_normalized ← (-if_raw_score + 0.5)
   - if_score ← CLIP(if_normalized, min=0, max=1)
   
   3b. ONE-CLASS SVM
   - svm_decision ← one_class_svm.decision_function(scaled_features)
   - # Positive = inlier, negative = outlier
   - svm_normalized ← 1 / (1 + exp(svm_decision))  # Sigmoid transformation
   - svm_score ← CLIP(svm_normalized, min=0, max=1)
   
   3c. RANDOM FOREST CLASSIFIER
   - rf_probabilities ← random_forest.predict_proba(scaled_features)
   - # Returns [prob_normal, prob_anomalous]
   - rf_score ← rf_probabilities[1]  # Probability of anomalous class
   - rf_score ← CLIP(rf_score, min=0, max=1)

4. WEIGHTED AGGREGATION
   - weights ← {
       'isolation_forest': 0.35,
       'one_class_svm': 0.35,
       'random_forest': 0.30
   }
   
   - aggregated_score ← (
       if_score * weights['isolation_forest'] +
       svm_score * weights['one_class_svm'] +
       rf_score * weights['random_forest']
   )
   
   - individual_scores ← {
       'isolation_forest': if_score,
       'one_class_svm': svm_score,
       'random_forest': rf_score
   }

5. RETURN aggregated_score, individual_scores
```

**Algorithm 4: Haversine Distance Calculation**

```
ALGORITHM: HaversineDistance
INPUT: lat1, lon1, lat2, lon2 (coordinates in decimal degrees)
OUTPUT: distance (float, in kilometers)

1. CONSTANTS
   - R ← 6371  # Earth's radius in kilometers

2. CONVERT TO RADIANS
   - lat1_rad ← lat1 * π / 180
   - lon1_rad ← lon1 * π / 180
   - lat2_rad ← lat2 * π / 180
   - lon2_rad ← lon2 * π / 180

3. COMPUTE DIFFERENCES
   - dlat ← lat2_rad - lat1_rad
   - dlon ← lon2_rad - lon1_rad

4. HAVERSINE FORMULA
   - a ← sin²(dlat/2) + cos(lat1_rad) * cos(lat2_rad) * sin²(dlon/2)
   - c ← 2 * asin(√a)
   - distance ← R * c

5. RETURN distance
```

**Algorithm 5: OTP Generation and Verification**

```
ALGORITHM: GenerateOTP
OUTPUT: otp_code (6-digit string)

1. IMPORT cryptographic random number generator
2. otp_code ← Generate random 6-digit number (100000-999999)
   - Use cryptographically secure random (secrets module in Python)
3. RETURN otp_code

ALGORITHM: VerifyOTP
INPUT: user_id, submitted_otp
OUTPUT: verification_result (boolean)

1. current_time ← now()
2. otp_record ← Query OTPVerification WHERE
       user_id = user_id AND
       is_used = false AND
       expires_at > current_time
   ORDER BY created_at DESC
   LIMIT 1

3. IF otp_record is NULL THEN
       RETURN false  # No valid OTP found

4. IF otp_record.otp_code ≠ submitted_otp THEN
       RETURN false  # Code mismatch

5. # OTP is valid
   - Update otp_record SET is_used = true
   - RETURN true
```

These algorithms represent the core computational logic of the system, translating the research paper's methodology into executable procedures. The implementations balance accuracy, performance, and maintainability while adhering to the theoretical framework.

## 5.4 Code Snippets

This section presents key code excerpts illustrating important implementation details.

**Snippet 1: User Model with Password Hashing**

```python
from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean
from sqlalchemy.ext.declarative import declarative_base
import bcrypt
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(200))
    is_active = Column(Boolean, default=True)
    is_blocked = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime)
    risk_score = Column(Float, default=0.0)
    
    def set_password(self, password):
        """Hash and set password using bcrypt"""
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        self.password_hash = hashed.decode('utf-8')
    
    def check_password(self, password):
        """Verify password against stored hash"""
        return bcrypt.checkpw(
            password.encode('utf-8'),
            self.password_hash.encode('utf-8')
        )
    
    def to_dict(self):
        """Convert user to dictionary for JSON serialization"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'full_name': self.full_name,
            'is_active': self.is_active,
            'is_blocked': self.is_blocked,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'risk_score': self.risk_score
        }
```

**Snippet 2: Feature Extraction Core Logic**

```python
import math
from datetime import datetime, timedelta
from user_agents import parse as parse_user_agent

class FeatureExtractor:
    def __init__(self, config):
        self.config = config
        self.suspicious_hours = config.SUSPICIOUS_LOGIN_HOURS
    
    def extract_features(self, login_data, user_history, db_session):
        """Extract 19 behavioral features from login event"""
        features = {}
        timestamp = login_data.get('timestamp', datetime.utcnow())
        
        # Temporal features
        features['hour_of_day'] = timestamp.hour
        features['day_of_week'] = timestamp.weekday()
        features['is_weekend'] = 1 if timestamp.weekday() >= 5 else 0
        features['unusual_hour'] = 1 if timestamp.hour in self.suspicious_hours else 0
        
        # Geographic features
        if user_history and len(user_history) > 0:
            last_login = user_history[0]
            time_diff = (timestamp - last_login.timestamp).total_seconds() / 3600
            features['time_since_last_login'] = time_diff
            
            if login_data.get('latitude') and login_data.get('longitude'):
                if last_login.latitude and last_login.longitude:
                    velocity = self._calculate_distance(
                        last_login.latitude, last_login.longitude,
                        login_data['latitude'], login_data['longitude']
                    )
                    features['login_velocity'] = velocity
                else:
                    features['login_velocity'] = 0
            else:
                features['login_velocity'] = 0
            
            # Device changed detection
            device_changed = (
                last_login.device_type != login_data.get('device_type') or
                last_login.browser != login_data.get('browser') or
                last_login.os != login_data.get('os')
            )
            features['device_changed'] = 1 if device_changed else 0
            features['country_changed'] = 1 if last_login.country != login_data.get('country') else 0
            
            # Behavioral patterns
            recent_logins = user_history[:10]
            failed_count = sum(1 for login in recent_logins if not login.success)
            features['failed_login_ratio'] = failed_count / len(recent_logins)
            features['failed_attempts_before'] = failed_count
        else:
            # First-time login defaults
            features['time_since_last_login'] = 0
            features['login_velocity'] = 0
            features['device_changed'] = 0
            features['country_changed'] = 0
            features['failed_login_ratio'] = 0
            features['failed_attempts_before'] = 0
        
        # Device features (encoded)
        features['device_type'] = self._encode_device_type(login_data.get('device_type'))
        features['browser_type'] = self._encode_browser(login_data.get('browser'))
        features['os_type'] = self._encode_os(login_data.get('os'))
        
        # IP features
        ip_rep = db_session.query(IPReputation).filter_by(
            ip_address=login_data.get('ip_address')
        ).first()
        
        features['ip_reputation_score'] = ip_rep.reputation_score if ip_rep else 0.0
        features['ip_failed_attempts'] = ip_rep.failed_attempts if ip_rep else 0
        
        # Return as ordered list (19 features)
        return [
            features['hour_of_day'],
            features['day_of_week'],
            features['is_weekend'],
            features['unusual_hour'],
            features['login_velocity'],
            features['country_changed'],
            features['device_type'],
            features['browser_type'],
            features['os_type'],
            features['device_changed'],
            features['time_since_last_login'],
            features['failed_login_ratio'],
            features['failed_attempts_before'],
            features.get('login_frequency_24h', 0),
            features.get('avg_login_interval', 0),
            features['ip_reputation_score'],
            features['ip_failed_attempts'],
            login_data.get('latitude', 0) or 0,
            login_data.get('longitude', 0) or 0
        ]
    
    def _calculate_distance(self, lat1, lon1, lat2, lon2):
        """Calculate great-circle distance using Haversine formula"""
        R = 6371  # Earth's radius in km
        lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        return R * c
    
    def _encode_device_type(self, device):
        """Encode device type to numeric"""
        mapping = {'Mobile': 0, 'Tablet': 1, 'Desktop': 2}
        return mapping.get(device, 3)
    
    def _encode_browser(self, browser):
        """Encode browser to numeric"""
        mapping = {'Chrome': 0, 'Firefox': 1, 'Safari': 2, 'Edge': 3}
        return mapping.get(browser, 4)
    
    def _encode_os(self, os):
        """Encode OS to numeric"""
        mapping = {'Windows': 0, 'macOS': 1, 'Linux': 2, 'iOS': 3, 'Android': 4}
        return mapping.get(os, 5)
```

**Snippet 3: Anomaly Detector Ensemble**

```python
import numpy as np
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.svm import OneClassSVM
from sklearn.preprocessing import StandardScaler
import joblib
import os

class AnomalyDetector:
    def __init__(self, config):
        self.config = config
        self.isolation_forest = None
        self.random_forest = None
        self.one_class_svm = None
        self.scaler = StandardScaler()
        self.is_trained = False
        self.model_path = config.MODEL_PATH
        os.makedirs(self.model_path, exist_ok=True)
    
    def train_models(self, X_train, y_train=None):
        """Train all models in the ensemble"""
        print("Training Anomaly Detection Models...")
        
        # Standardize features
        X_train_scaled = self.scaler.fit_transform(X_train)
        
        # Train Isolation Forest (unsupervised)
        print("Training Isolation Forest...")
        self.isolation_forest = IsolationForest(
            n_estimators=100,
            contamination=0.1,
            random_state=42,
            n_jobs=-1
        )
        self.isolation_forest.fit(X_train_scaled)
        
        # Train One-Class SVM (unsupervised)
        print("Training One-Class SVM...")
        self.one_class_svm = OneClassSVM(
            kernel='rbf',
            gamma='auto',
            nu=0.1
        )
        self.one_class_svm.fit(X_train_scaled)
        
        # Train Random Forest (supervised - if labels provided)
        if y_train is not None:
            print("Training Random Forest Classifier...")
            self.random_forest = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42,
                n_jobs=-1,
                class_weight='balanced'
            )
            self.random_forest.fit(X_train_scaled, y_train)
        
        self.is_trained = True
        print("All models trained successfully!")
        return self
    
    def predict_anomaly_score(self, X):
        """Predict anomaly score using ensemble of models"""
        if not self.is_trained:
            self.load_models()
        
        # Standardize input
        X_scaled = self.scaler.transform(X)
        model_scores = {}
        
        # Isolation Forest score
        if self.isolation_forest is not None:
            if_score = self.isolation_forest.score_samples(X_scaled)
            if_anomaly_score = self._normalize_if_score(if_score)
            model_scores['isolation_forest'] = float(if_anomaly_score[0])
        else:
            model_scores['isolation_forest'] = 0.5
        
        # One-Class SVM score
        if self.one_class_svm is not None:
            svm_decision = self.one_class_svm.decision_function(X_scaled)
            svm_anomaly_score = self._normalize_svm_score(svm_decision)
            model_scores['one_class_svm'] = float(svm_anomaly_score[0])
        else:
            model_scores['one_class_svm'] = 0.5
        
        # Random Forest score (if available)
        if self.random_forest is not None:
            rf_proba = self.random_forest.predict_proba(X_scaled)
            rf_anomaly_score = rf_proba[0][1] if len(rf_proba[0]) > 1 else 0.5
            model_scores['random_forest'] = float(rf_anomaly_score)
        else:
            model_scores['random_forest'] = 0.5
        
        # Weighted aggregation
        weights = {
            'isolation_forest': 0.35,
            'one_class_svm': 0.35,
            'random_forest': 0.30
        }
        
        aggregated_score = sum(
            model_scores[model] * weights[model] 
            for model in model_scores
        )
        
        return aggregated_score, model_scores
    
    def _normalize_if_score(self, score):
        """Normalize Isolation Forest score to 0-1 range"""
        normalized = (-score + 0.5)
        return np.clip(normalized, 0, 1)
    
    def _normalize_svm_score(self, score):
        """Normalize One-Class SVM score to 0-1 range"""
        normalized = 1 / (1 + np.exp(score))
        return normalized
    
    def save_models(self):
        """Save trained models to disk"""
        if not self.is_trained:
            print("Models not trained yet. Cannot save.")
            return
        
        joblib.dump(self.isolation_forest, 
                   os.path.join(self.model_path, 'isolation_forest.pkl'))
        joblib.dump(self.one_class_svm,
                   os.path.join(self.model_path, 'one_class_svm.pkl'))
        joblib.dump(self.random_forest,
                   os.path.join(self.model_path, 'random_forest.pkl'))
        joblib.dump(self.scaler,
                   os.path.join(self.model_path, 'scaler.pkl'))
        
        print(f"Models saved to {self.model_path}")
    
    def load_models(self):
        """Load pre-trained models from disk"""
        try:
            if_path = os.path.join(self.model_path, 'isolation_forest.pkl')
            svm_path = os.path.join(self.model_path, 'one_class_svm.pkl')
            rf_path = os.path.join(self.model_path, 'random_forest.pkl')
            scaler_path = os.path.join(self.model_path, 'scaler.pkl')
            
            if os.path.exists(if_path):
                self.isolation_forest = joblib.load(if_path)
            if os.path.exists(svm_path):
                self.one_class_svm = joblib.load(svm_path)
            if os.path.exists(rf_path):
                self.random_forest = joblib.load(rf_path)
            if os.path.exists(scaler_path):
                self.scaler = joblib.load(scaler_path)
            
            self.is_trained = True
            print("Models loaded successfully")
        except Exception as e:
            print(f"Error loading models: {e}")
            print("Using default model configuration")
```

**Snippet 4: Flask Login Endpoint**

```python
from flask import Flask, request, jsonify
from datetime import datetime, timedelta
import jwt

@app.route('/api/login', methods=['POST'])
def login():
    """Main login endpoint implementing the anomaly detection workflow"""
    db_session = Session()
    
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        # Extract client information
        client_info = get_client_info(request)
        ip_address = client_info['ip_address']
        geo_info = get_geolocation(ip_address)
        
        # Pre-filtering: Check rate limits
        rate_ok, rate_msg = check_rate_limit(ip_address, db_session)
        if not rate_ok:
            return jsonify({'error': rate_msg}), 429
        
        # Find user
        user = db_session.query(User).filter_by(username=username).first()
        if not user:
            return jsonify({'error': 'Invalid credentials'}), 401
        
        if user.is_blocked:
            return jsonify({'error': 'Account blocked'}), 403
        
        # Verify password
        if not user.check_password(password):
            # Update IP reputation
            ip_rep = db_session.query(IPReputation).filter_by(
                ip_address=ip_address
            ).first()
            if not ip_rep:
                ip_rep = IPReputation(ip_address=ip_address)
                db_session.add(ip_rep)
            ip_rep.failed_attempts += 1
            ip_rep.reputation_score = min(1.0, ip_rep.reputation_score + 0.1)
            db_session.commit()
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Password correct - perform anomaly detection
        user_history = db_session.query(LoginHistory).filter_by(
            user_id=user.id,
            success=True
        ).order_by(desc(LoginHistory.timestamp)).limit(50).all()
        
        # Prepare login data for feature extraction
        login_data = {
            'timestamp': datetime.utcnow(),
            **client_info,
            **geo_info
        }
        
        # Extract features
        features = feature_extractor.extract_features(
            login_data, user_history, db_session
        )
        features_array = np.array(features).reshape(1, -1)
        
        # Predict anomaly score
        anomaly_score, model_scores = anomaly_detector.predict_anomaly_score(
            features_array
        )
        
        # Determine risk level
        risk_level = anomaly_detector.determine_risk_level(anomaly_score)
        
        # Create login history record
        login_record = LoginHistory(
            user_id=user.id,
            anomaly_score=anomaly_score,
            is_anomalous=(risk_level != 'low'),
            **login_data,
            **{f'feature_{i}': features[i] for i in range(len(features))}
        )
        
        if risk_level == 'low':
            # Low risk - grant access
            token = create_access_token(user.id, user.username)
            user.last_login = datetime.utcnow()
            user.risk_score = anomaly_score
            login_record.success = True
            db_session.add(login_record)
            db_session.commit()
            
            return jsonify({
                'success': True,
                'token': token,
                'risk_score': anomaly_score,
                'user': user.to_dict()
            }), 200
            
        elif risk_level == 'medium':
            # Medium risk - require OTP
            otp = generate_otp()
            otp_record = OTPVerification(
                user_id=user.id,
                otp_code=otp,
                created_at=datetime.utcnow(),
                expires_at=datetime.utcnow() + timedelta(minutes=5)
            )
            db_session.add(otp_record)
            
            # Create alert
            alert = AnomalyAlert(
                user_id=user.id,
                severity='medium',
                anomaly_score=anomaly_score,
                description=f"Medium risk login detected. Score: {anomaly_score:.2f}"
            )
            db_session.add(alert)
            
            login_record.success = False
            db_session.add(login_record)
            db_session.commit()
            
            # Send OTP email
            send_otp_email(user.email, otp)
            
            return jsonify({
                'otp_required': True,
                'message': 'Please check your email for verification code',
                'risk_score': anomaly_score
            }), 200
            
        else:  # high risk
            # High risk - block/challenge
            alert = AnomalyAlert(
                user_id=user.id,
                severity='high',
                anomaly_score=anomaly_score,
                description=f"High risk login blocked. Score: {anomaly_score:.2f}"
            )
            db_session.add(alert)
            
            login_record.success = False
            login_record.failure_reason = 'High risk detected'
            db_session.add(login_record)
            db_session.commit()
            
            # Notify admins
            notify_admins_high_risk(user, anomaly_score)
            
            return jsonify({
                'error': 'Suspicious activity detected. Contact support.',
                'risk_score': anomaly_score
            }), 403
            
    except Exception as e:
        db_session.rollback()
        print(f"Login error: {e}")
        return jsonify({'error': 'Internal server error'}), 500
    finally:
        db_session.close()
```

## 5.5 Summary

This chapter documented the complete implementation of the Login Anomaly Detection System, covering the development environment, module architecture, algorithm implementations, and key code excerpts. The implementation translates the research paper's theoretical framework into a functional, deployable system using modern web technologies and machine learning frameworks.

The development environment balances productivity with production readiness, utilizing Python 3.9, Flask for web services, SQLAlchemy for database management, and scikit-learn for machine learning. The modular architecture separates concerns across user authentication, feature extraction, anomaly detection, decision making, and administrative functions.

Detailed algorithm descriptions provide pseudocode for the main workflows including login anomaly detection, feature extraction, ensemble scoring, and OTP management. Code snippets illustrate critical implementations including bcrypt password hashing, 19-dimensional feature engineering, ensemble model prediction, and Flask API endpoints.

The next chapter addresses testing methodologies employed to validate system correctness, performance, and security.
