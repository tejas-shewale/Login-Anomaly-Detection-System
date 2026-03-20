# Entity Relationship Diagram (ERD)
## Login Anomaly Detection System Database Schema

```
┌─────────────────────────────────────────────────────┐
│                      USER                           │
├─────────────────────────────────────────────────────┤
│ PK │ id (INTEGER, AUTO_INCREMENT)                   │
│ UK │ username (VARCHAR(100))                        │
│ UK │ email (VARCHAR(150))                           │
│    │ password_hash (VARCHAR(255))                   │
│    │ full_name (VARCHAR(200))                       │
│    │ is_active (BOOLEAN, DEFAULT TRUE)              │
│    │ is_blocked (BOOLEAN, DEFAULT FALSE)            │
│    │ created_at (DATETIME, DEFAULT NOW())           │
│    │ last_login (DATETIME, NULL)                    │
│    │ risk_score (FLOAT, DEFAULT 0.0)                │
└─────────────────────────────────────────────────────┘
            │                    │
            │ 1                  │ 1
            │                    │
            │                    │
            │ N                  │ N
            ▼                    ▼
┌───────────────────────────────────┐    ┌──────────────────────────────────┐
│       LOGIN_HISTORY               │    │       ANOMALY_ALERT              │
├───────────────────────────────────┤    ├──────────────────────────────────┤
│ PK │ id (INTEGER, AUTO_INC)       │    │ PK │ id (INTEGER, AUTO_INC)      │
│ FK │ user_id (INTEGER, NULL)      │    │ FK │ user_id (INTEGER, NOT NULL) │
│    │ timestamp (DATETIME)         │    │ FK │ login_history_id (INT, NULL)│
│    │ ip_address (VARCHAR(50))     │    │    │ timestamp (DATETIME)        │
│    │ country (VARCHAR(100))       │    │    │ anomaly_type (VARCHAR(100)) │
│    │ city (VARCHAR(100))          │    │    │ severity (VARCHAR(20))      │
│    │ latitude (FLOAT)             │    │    │   [low, medium, high]       │
│    │ longitude (FLOAT)            │    │    │ anomaly_score (FLOAT)       │
│    │ device_type (VARCHAR(50))    │    │    │ description (TEXT)          │
│    │ browser (VARCHAR(100))       │    │    │ action_taken (VARCHAR(100)) │
│    │ os (VARCHAR(100))            │    │    │ is_resolved (BOOL, FALSE)   │
│    │ user_agent (TEXT)            │    │    │ resolved_at (DATETIME, NULL)│
│    │ success (BOOLEAN, TRUE)      │    │    │ resolved_by (VARCHAR(100))  │
│    │ failure_reason (VARCHAR(200))│    │    │ notes (TEXT)                │
│    │ anomaly_score (FLOAT, 0.0)   │    └──────────────────────────────────┘
│    │ is_anomalous (BOOL, FALSE)   │              ▲
│    │ authentication_method        │              │ 0..1
│    │   (VARCHAR, 'password')      │              │
│    │ session_id (VARCHAR(100))    │              │
│    │ login_velocity (FLOAT)       │              │
│    │ time_since_last_login (FLOAT)│              │
│    │ failed_attempts_before (INT) │              │
│    │ device_changed (BOOLEAN)     │              │
│    │ unusual_hour (BOOLEAN)       │──────────────┘
└───────────────────────────────────┘
            ▲
            │
            │ References
            │
┌───────────────────────────────────┐
│       IP_REPUTATION               │
├───────────────────────────────────┤
│ PK │ id (INTEGER, AUTO_INCREMENT) │
│ UK │ ip_address (VARCHAR(50))     │
│    │ reputation_score (FLOAT, 0.0)│
│    │ is_blocked (BOOLEAN, FALSE)  │
│    │ failed_attempts (INTEGER, 0) │
│    │ last_seen (DATETIME, NOW())  │
│    │ country (VARCHAR(100))       │
│    │ notes (TEXT)                 │
└───────────────────────────────────┘


┌───────────────────────────────────┐
│       OTP_VERIFICATION            │
├───────────────────────────────────┤
│ PK │ id (INTEGER, AUTO_INCREMENT) │
│ FK │ user_id (INTEGER, NOT NULL)  ├──────► USER.id
│    │ otp_code (VARCHAR(10))       │
│    │ created_at (DATETIME, NOW()) │
│    │ expires_at (DATETIME)        │
│    │ is_used (BOOLEAN, FALSE)     │
│    │ is_valid (BOOLEAN, TRUE)     │
│    │ verification_type (VARCHAR)  │
│    │   [email, sms]               │
└───────────────────────────────────┘

═══════════════════════════════════════════════════════════
RELATIONSHIPS:
═══════════════════════════════════════════════════════════

1. USER ←──(1:N)──→ LOGIN_HISTORY
   - One user has many login history records
   - user_id in LOGIN_HISTORY is NULLABLE (failed logins may not have valid user)
   - Cascade: ON DELETE SET NULL

2. USER ←──(1:N)──→ ANOMALY_ALERT
   - One user has many anomaly alerts
   - user_id in ANOMALY_ALERT is NOT NULL
   - Cascade: ON DELETE CASCADE

3. USER ←──(1:N)──→ OTP_VERIFICATION
   - One user has many OTP verification records
   - user_id in OTP_VERIFICATION is NOT NULL
   - Cascade: ON DELETE CASCADE

4. LOGIN_HISTORY ←──(1:0..1)──→ ANOMALY_ALERT
   - One login may have zero or one anomaly alert
   - login_history_id in ANOMALY_ALERT is NULLABLE
   - Cascade: ON DELETE SET NULL

═══════════════════════════════════════════════════════════
INDEXES:
═══════════════════════════════════════════════════════════

USER:
  - PK: id
  - UNIQUE: username
  - UNIQUE: email
  - INDEX: is_blocked
  - INDEX: risk_score

LOGIN_HISTORY:
  - PK: id
  - INDEX: (user_id, timestamp DESC)
  - INDEX: (ip_address, timestamp DESC)
  - INDEX: (is_anomalous, anomaly_score)
  - INDEX: success

ANOMALY_ALERT:
  - PK: id
  - INDEX: (user_id, is_resolved)
  - INDEX: (severity, timestamp DESC)
  - INDEX: timestamp

IP_REPUTATION:
  - PK: id
  - UNIQUE: ip_address
  - INDEX: (is_blocked, last_seen DESC)

OTP_VERIFICATION:
  - PK: id
  - INDEX: (user_id, is_used, expires_at)
  - INDEX: expires_at

═══════════════════════════════════════════════════════════
CARDINALITY NOTATION:
═══════════════════════════════════════════════════════════
│ = One (exactly one)
◊ = Many (zero or more)
◄ = Foreign Key relationship
PK = Primary Key
FK = Foreign Key
UK = Unique Key
```

## Database Design Principles

### Normalization:
- **Third Normal Form (3NF):** The database is normalized to 3NF to eliminate data redundancy and ensure data integrity.
- All non-key attributes are fully dependent on the primary key.
- No transitive dependencies exist.

### Denormalization Decisions:
- **login_velocity, time_since_last_login, etc.** in LOGIN_HISTORY: These computed features are denormalized for performance. While they could be calculated on-the-fly, storing them improves query performance for analytics and model retraining.
- **risk_score** in USER: This aggregate score is denormalized for quick user listing and sorting by risk level.

### Referential Integrity:
- **CASCADE DELETE:** Used for OTP_VERIFICATION and ANOMALY_ALERT to ensure cleanup when users are deleted.
- **SET NULL:** Used for LOGIN_HISTORY.user_id to preserve attack data even when user accounts are deleted.

### Data Types:
- **VARCHAR:** Used for string data with known maximum lengths (usernames, emails, IP addresses).
- **TEXT:** Used for potentially long content (user agents, notes, descriptions).
- **FLOAT:** Used for continuous numeric values (scores, coordinates).
- **DATETIME:** Used for all temporal data with timestamp precision.
- **BOOLEAN:** Used for binary flags with clear true/false semantics.

### Security Considerations:
- **password_hash:** Stores bcrypt hashes, never plaintext passwords.
- **Sensitive data minimization:** Only essential user information is stored.
- **Audit trail:** LOGIN_HISTORY provides comprehensive audit logging.
- **IP reputation tracking:** Enables blocking of known malicious sources.

## Entity Descriptions

### USER
Central entity representing registered user accounts with authentication credentials and aggregate risk assessment.

### LOGIN_HISTORY
Comprehensive audit log of all authentication attempts, capturing metadata, behavioral features, and anomaly detection results.

### ANOMALY_ALERT
Security incident tracking with severity classification, resolution workflow, and administrative notes.

### IP_REPUTATION
Persistent reputation scoring for IP addresses based on observed behavior patterns.

### OTP_VERIFICATION
Two-factor authentication code management with expiration and usage tracking.
