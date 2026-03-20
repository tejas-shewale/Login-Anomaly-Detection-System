"""
Main Flask Application - Login Anomaly Detection System
Implements the research paper's algorithm workflow
"""
from flask import Flask, request, jsonify, session
from flask_cors import CORS
from datetime import datetime, timedelta
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine, desc
import jwt
import os
import random
import string

from config import Config
from models.database import (
    Base, User, LoginHistory, AnomalyAlert, 
    IPReputation, OTPVerification, init_db, get_session
)
from ml_models.feature_engineering import FeatureExtractor
from ml_models.anomaly_detector import AnomalyDetector
from user_agents import parse as parse_user_agent

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)
CORS(app, origins=Config.CORS_ORIGINS, supports_credentials=True)

# Initialize database
engine = init_db(app.config['SQLALCHEMY_DATABASE_URI'])
Session = sessionmaker(bind=engine)

# Initialize ML components
feature_extractor = FeatureExtractor(Config)
anomaly_detector = AnomalyDetector(Config)

# Try to load pre-trained models
try:
    anomaly_detector.load_models()
except:
    print("No pre-trained models found. Will use default models.")


def get_client_info(request):
    """Extract client information from request"""
    user_agent = request.headers.get('User-Agent', '')
    ua = parse_user_agent(user_agent)
    
    # Get IP address (handle proxy/forwarded cases)
    ip_address = request.headers.get('X-Forwarded-For', request.remote_addr)
    if ip_address and ',' in ip_address:
        ip_address = ip_address.split(',')[0].strip()
    
    return {
        'ip_address': ip_address,
        'user_agent': user_agent,
        'device_type': ua.device.family,
        'browser': ua.browser.family,
        'os': ua.os.family
    }


def get_geolocation(ip_address):
    """Get geolocation from IP address (simplified version)"""
    # In production, use MaxMind GeoIP2 or similar service
    
    # Handle localhost/private IPs
    if ip_address in ['127.0.0.1', 'localhost', '::1']:
        return {
            'country': 'Local',
            'city': 'Development',
            'latitude': None,
            'longitude': None
        }
    
    # For demo, return mock data based on IP pattern
    # In production, replace with actual GeoIP lookup
    return {
        'country': 'Unknown',
        'city': 'Unknown',
        'latitude': None,
        'longitude': None
    }


def check_rate_limit(ip_address, db_session):
    """Check if IP has exceeded rate limit"""
    ip_rep = db_session.query(IPReputation).filter_by(ip_address=ip_address).first()
    
    if ip_rep and ip_rep.is_blocked:
        return False, "IP address is blocked due to suspicious activity"
    
    # Check recent failed attempts
    time_window = datetime.utcnow() - timedelta(seconds=Config.MAX_LOGIN_ATTEMPTS)
    recent_attempts = db_session.query(LoginHistory).filter(
        LoginHistory.ip_address == ip_address,
        LoginHistory.timestamp >= time_window,
        LoginHistory.success == False
    ).count()
    
    if recent_attempts >= Config.MAX_LOGIN_ATTEMPTS:
        # Update IP reputation
        if not ip_rep:
            ip_rep = IPReputation(ip_address=ip_address)
            db_session.add(ip_rep)
        
        ip_rep.is_blocked = True
        ip_rep.failed_attempts = recent_attempts
        ip_rep.reputation_score = min(1.0, ip_rep.reputation_score + 0.2)
        db_session.commit()
        
        return False, f"Too many failed attempts. Please try again later."
    
    return True, None


def generate_otp():
    """Generate 6-digit OTP"""
    return ''.join(random.choices(string.digits, k=6))


def create_access_token(user_id, username):
    """Create JWT access token"""
    payload = {
        'user_id': user_id,
        'username': username,
        'exp': datetime.utcnow() + Config.JWT_ACCESS_TOKEN_EXPIRES
    }
    return jwt.encode(payload, Config.JWT_SECRET_KEY, algorithm='HS256')


def verify_token(token):
    """Verify JWT token"""
    try:
        payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


# ==================== API ENDPOINTS ====================

@app.route('/api/register', methods=['POST'])
def register():
    """User registration endpoint"""
    db_session = Session()
    
    try:
        data = request.get_json()
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        full_name = data.get('full_name', '')
        
        # Validation
        if not username or not email or not password:
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Check if user already exists
        existing_user = db_session.query(User).filter(
            (User.username == username) | (User.email == email)
        ).first()
        
        if existing_user:
            return jsonify({'error': 'Username or email already exists'}), 409
        
        # Create new user
        new_user = User(
            username=username,
            email=email,
            full_name=full_name
        )
        new_user.set_password(password)
        
        db_session.add(new_user)
        db_session.commit()
        
        return jsonify({
            'message': 'User registered successfully',
            'user': new_user.to_dict()
        }), 201
        
    except Exception as e:
        db_session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        db_session.close()


@app.route('/api/login', methods=['POST'])
def login():
    """
    Main login endpoint - implements the research paper's algorithm workflow
    
    Steps:
    1. Login Event Capture
    2. Pre-filtering & Rate Limits
    3. Feature Extraction
    4. Model Scoring
    5. Risk Aggregation
    6. Decision Engine
    7. Adaptive Authentication / Response
    """
    db_session = Session()
    
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        # Step 1: Login Event Capture - Get client metadata
        client_info = get_client_info(request)
        ip_address = client_info['ip_address']
        
        # Get geolocation
        geo_info = get_geolocation(ip_address)
        
        # Step 2: Pre-filtering & Rate Limits
        rate_ok, rate_msg = check_rate_limit(ip_address, db_session)
        if not rate_ok:
            # Log failed attempt
            login_record = LoginHistory(
                user_id=None,
                timestamp=datetime.utcnow(),
                success=False,
                failure_reason=rate_msg,
                **client_info,
                **geo_info
            )
            db_session.add(login_record)
            db_session.commit()
            
            return jsonify({'error': rate_msg, 'requires_captcha': True}), 429
        
        # Find user
        user = db_session.query(User).filter_by(username=username).first()
        
        if not user:
            # User not found - log attempt
            login_record = LoginHistory(
                user_id=None,
                timestamp=datetime.utcnow(),
                success=False,
                failure_reason='Invalid username',
                **client_info,
                **geo_info
            )
            db_session.add(login_record)
            db_session.commit()
            
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Check if user is blocked
        if user.is_blocked:
            return jsonify({'error': 'Account is blocked. Contact administrator.'}), 403
        
        # Verify password
        if not user.check_password(password):
            # Failed login - update IP reputation
            ip_rep = db_session.query(IPReputation).filter_by(ip_address=ip_address).first()
            if not ip_rep:
                ip_rep = IPReputation(ip_address=ip_address, reputation_score=0.0, failed_attempts=0)
                db_session.add(ip_rep)
            
            ip_rep.failed_attempts += 1
            ip_rep.reputation_score = min(1.0, (ip_rep.reputation_score or 0.0) + 0.1)
            ip_rep.last_seen = datetime.utcnow()
            
            # Log failed attempt
            user_history = db_session.query(LoginHistory).filter_by(
                user_id=user.id
            ).order_by(desc(LoginHistory.timestamp)).limit(10).all()
            
            failed_before = sum(1 for h in user_history if not h.success)
            
            login_record = LoginHistory(
                user_id=user.id,
                timestamp=datetime.utcnow(),
                success=False,
                failure_reason='Invalid password',
                failed_attempts_before=failed_before + 1,
                **client_info,
                **geo_info
            )
            db_session.add(login_record)
            db_session.commit()
            
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Password is correct - now perform anomaly detection
        
        # Step 3: Feature Extraction
        user_history = db_session.query(LoginHistory).filter_by(
            user_id=user.id,
            success=True
        ).order_by(desc(LoginHistory.timestamp)).limit(50).all()
        
        login_data = {
            **client_info,
            **geo_info
        }
        
        features = feature_extractor.extract_features(login_data, user_history, db_session)
        
        # Step 4 & 5: Model Scoring & Risk Aggregation
        feature_vector = [feature_extractor.get_feature_vector(features)]
        anomaly_score, model_scores = anomaly_detector.predict_anomaly_score(feature_vector)
        
        # Step 6: Decision Engine
        risk_level = anomaly_detector.determine_risk_level(anomaly_score)
        
        # Determine action based on risk level
        requires_additional_auth = False
        action_taken = 'allow'
        
        if risk_level == 'high':
            # High risk - require additional authentication
            requires_additional_auth = True
            action_taken = 'challenge'
            
            # Generate OTP
            otp_code = generate_otp()
            otp_expiry = datetime.utcnow() + timedelta(minutes=5)
            
            otp_record = OTPVerification(
                user_id=user.id,
                otp_code=otp_code,
                created_at=datetime.utcnow(),
                expires_at=otp_expiry,
                verification_type='email'
            )
            db_session.add(otp_record)
            
            # Determine specific anomaly type based on features
            anomaly_types = []
            if features.get('device_changed'):
                anomaly_types.append('new_device')
            if features.get('unusual_hour'):
                anomaly_types.append('unusual_hour')
            if features.get('login_velocity', 0) > 500:  # More than 500 km
                anomaly_types.append('impossible_travel')
            if features.get('failed_attempts_before', 0) > 3:
                anomaly_types.append('brute_force_attempt')
            
            anomaly_type = ', '.join(anomaly_types) if anomaly_types else 'high_risk_login'
            
            # Create anomaly alert
            alert = AnomalyAlert(
                user_id=user.id,
                timestamp=datetime.utcnow(),
                anomaly_type=anomaly_type,
                severity='high',
                anomaly_score=anomaly_score,
                description=f"High-risk login detected from {ip_address}. Anomalies: {anomaly_type}. Model scores: {model_scores}",
                action_taken=action_taken
            )
            db_session.add(alert)
            
        elif risk_level == 'medium':
            # Medium risk - may require CAPTCHA or notification
            if Config.ENABLE_ADAPTIVE_AUTH:
                requires_additional_auth = True
                action_taken = 'challenge'
                
                # Generate OTP
                otp_code = generate_otp()
                otp_expiry = datetime.utcnow() + timedelta(minutes=5)
                
                otp_record = OTPVerification(
                    user_id=user.id,
                    otp_code=otp_code,
                    created_at=datetime.utcnow(),
                    expires_at=otp_expiry,
                    verification_type='email'
                )
                db_session.add(otp_record)
            
            # Determine specific anomaly type based on features
            anomaly_types = []
            if features.get('device_changed'):
                anomaly_types.append('device_change')
            if features.get('unusual_hour'):
                anomaly_types.append('unusual_time')
            if features.get('login_velocity', 0) > 100:  # 100-500 km
                anomaly_types.append('location_change')
            if features.get('time_since_last_login', 0) > 720:  # More than 30 days
                anomaly_types.append('long_absence')
            
            anomaly_type = ', '.join(anomaly_types) if anomaly_types else 'medium_risk_login'
            
            # Create anomaly alert
            alert = AnomalyAlert(
                user_id=user.id,
                timestamp=datetime.utcnow(),
                anomaly_type=anomaly_type,
                severity='medium',
                anomaly_score=anomaly_score,
                description=f"Medium-risk login detected from {ip_address}. Anomalies: {anomaly_type}",
                action_taken=action_taken
            )
            db_session.add(alert)
        
        # Log successful login attempt (or pending if requires auth)
        login_record = LoginHistory(
            user_id=user.id,
            timestamp=datetime.utcnow(),
            success=not requires_additional_auth,  # Success only if no additional auth needed
            anomaly_score=anomaly_score,
            is_anomalous=(risk_level in ['medium', 'high']),
            login_velocity=features.get('login_velocity'),
            time_since_last_login=features.get('time_since_last_login'),
            failed_attempts_before=features.get('failed_attempts_before'),
            device_changed=bool(features.get('device_changed')),
            unusual_hour=bool(features.get('unusual_hour')),
            **client_info,
            **geo_info
        )
        db_session.add(login_record)
        
        # Update user's last login and risk score
        if not requires_additional_auth:
            user.last_login = datetime.utcnow()
            user.risk_score = anomaly_score
        
        # Update IP reputation (positive)
        ip_rep = db_session.query(IPReputation).filter_by(ip_address=ip_address).first()
        if not ip_rep:
            ip_rep = IPReputation(ip_address=ip_address, country=geo_info.get('country'), reputation_score=0.0, failed_attempts=0)
            db_session.add(ip_rep)
        
        ip_rep.reputation_score = max(0, (ip_rep.reputation_score or 0.0) - 0.05)
        ip_rep.last_seen = datetime.utcnow()
        
        db_session.commit()
        
        # Step 7: Adaptive Authentication / Response
        if requires_additional_auth:
            return jsonify({
                'message': 'Additional authentication required',
                'requires_otp': True,
                'otp_sent_to': user.email,
                'risk_level': risk_level,
                'anomaly_score': round(anomaly_score, 3),
                # In production, don't send OTP in response - send via email/SMS
                'otp_code': otp_code  # Only for demo purposes
            }), 202
        else:
            # Generate JWT token
            token = create_access_token(user.id, user.username)
            
            return jsonify({
                'message': 'Login successful',
                'token': token,
                'user': user.to_dict(),
                'risk_level': risk_level,
                'anomaly_score': round(anomaly_score, 3),
                'model_scores': {k: round(v, 3) for k, v in model_scores.items()}
            }), 200
        
    except Exception as e:
        db_session.rollback()
        print(f"Login error: {e}")
        return jsonify({'error': 'Internal server error'}), 500
    finally:
        db_session.close()


@app.route('/api/verify-otp', methods=['POST'])
def verify_otp():
    """Verify OTP for adaptive authentication"""
    db_session = Session()
    
    try:
        data = request.get_json()
        username = data.get('username')
        otp_code = data.get('otp_code')
        
        # Find user
        user = db_session.query(User).filter_by(username=username).first()
        if not user:
            return jsonify({'error': 'Invalid user'}), 404
        
        # Find OTP
        otp_record = db_session.query(OTPVerification).filter_by(
            user_id=user.id,
            otp_code=otp_code,
            is_used=False,
            is_valid=True
        ).order_by(desc(OTPVerification.created_at)).first()
        
        if not otp_record:
            return jsonify({'error': 'Invalid OTP'}), 401
        
        # Check if expired
        if datetime.utcnow() > otp_record.expires_at:
            otp_record.is_valid = False
            db_session.commit()
            return jsonify({'error': 'OTP expired'}), 401
        
        # Mark OTP as used
        otp_record.is_used = True
        
        # Update user's last login
        user.last_login = datetime.utcnow()
        
        # Update login history
        latest_login = db_session.query(LoginHistory).filter_by(
            user_id=user.id
        ).order_by(desc(LoginHistory.timestamp)).first()
        
        if latest_login:
            latest_login.success = True
            latest_login.authentication_method = 'otp'
            # Update user's risk score from the login record
            user.risk_score = latest_login.anomaly_score
        
        # Auto-resolve the anomaly alert after successful OTP verification
        latest_alert = db_session.query(AnomalyAlert).filter_by(
            user_id=user.id,
            is_resolved=False
        ).order_by(desc(AnomalyAlert.timestamp)).first()
        
        if latest_alert:
            latest_alert.is_resolved = True
            latest_alert.resolved_at = datetime.utcnow()
            latest_alert.resolved_by = 'user'
            latest_alert.notes = 'User successfully verified OTP'
        
        db_session.commit()
        
        # Generate JWT token
        token = create_access_token(user.id, user.username)
        
        return jsonify({
            'message': 'OTP verified successfully',
            'token': token,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db_session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        db_session.close()


@app.route('/api/user/profile', methods=['GET'])
def get_profile():
    """Get user profile (requires authentication)"""
    db_session = Session()
    
    try:
        # Get token from header
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Missing or invalid authorization header'}), 401
        
        token = auth_header.split(' ')[1]
        payload = verify_token(token)
        
        if not payload:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        user_id = payload['user_id']
        user = db_session.query(User).filter_by(id=user_id).first()
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({'user': user.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db_session.close()


@app.route('/api/user/login-history', methods=['GET'])
def get_login_history():
    """Get user's login history (requires authentication)"""
    db_session = Session()
    
    try:
        # Get token from header
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Missing or invalid authorization header'}), 401
        
        token = auth_header.split(' ')[1]
        payload = verify_token(token)
        
        if not payload:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        user_id = payload['user_id']
        
        # Get login history
        limit = request.args.get('limit', 20, type=int)
        history = db_session.query(LoginHistory).filter_by(
            user_id=user_id
        ).order_by(desc(LoginHistory.timestamp)).limit(limit).all()
        
        return jsonify({
            'login_history': [h.to_dict() for h in history]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db_session.close()


@app.route('/api/admin/anomalies', methods=['GET'])
def get_anomalies():
    """Get all anomaly alerts (admin endpoint)"""
    db_session = Session()
    
    try:
        # In production, verify admin role
        limit = request.args.get('limit', 50, type=int)
        resolved = request.args.get('resolved', 'false')
        
        query = db_session.query(AnomalyAlert)
        
        if resolved.lower() == 'false':
            query = query.filter_by(is_resolved=False)
        
        alerts = query.order_by(desc(AnomalyAlert.timestamp)).limit(limit).all()
        
        return jsonify({
            'anomalies': [alert.to_dict() for alert in alerts]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db_session.close()


@app.route('/api/admin/users', methods=['GET'])
def get_all_users():
    """Get all users with their risk scores (admin endpoint)"""
    db_session = Session()
    
    try:
        users = db_session.query(User).all()
        
        return jsonify({
            'users': [user.to_dict() for user in users]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db_session.close()


@app.route('/api/admin/stats', methods=['GET'])
def get_stats():
    """Get system statistics (admin endpoint)"""
    db_session = Session()
    
    try:
        total_users = db_session.query(User).count()
        total_logins = db_session.query(LoginHistory).count()
        failed_logins = db_session.query(LoginHistory).filter_by(success=False).count()
        anomalous_logins = db_session.query(LoginHistory).filter_by(is_anomalous=True).count()
        blocked_ips = db_session.query(IPReputation).filter_by(is_blocked=True).count()
        unresolved_alerts = db_session.query(AnomalyAlert).filter_by(is_resolved=False).count()
        
        # Recent activity (last 24 hours)
        last_24h = datetime.utcnow() - timedelta(hours=24)
        recent_logins = db_session.query(LoginHistory).filter(
            LoginHistory.timestamp >= last_24h
        ).count()
        recent_anomalies = db_session.query(AnomalyAlert).filter(
            AnomalyAlert.timestamp >= last_24h
        ).count()
        
        return jsonify({
            'total_users': total_users,
            'total_logins': total_logins,
            'failed_logins': failed_logins,
            'anomalous_logins': anomalous_logins,
            'blocked_ips': blocked_ips,
            'unresolved_alerts': unresolved_alerts,
            'recent_logins_24h': recent_logins,
            'recent_anomalies_24h': recent_anomalies
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db_session.close()


@app.route('/api/admin/users/<int:user_id>/block', methods=['POST'])
def block_user(user_id):
    """Block a user account (Admin only)"""
    db_session = Session()
    
    try:
        user = db_session.query(User).filter_by(id=user_id).first()
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Prevent blocking admin account
        if user.username == 'admin':
            return jsonify({'error': 'Cannot block admin account'}), 403
        
        user.is_blocked = True
        user.is_active = False
        db_session.commit()
        
        return jsonify({
            'message': f'User {user.username} has been blocked',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db_session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        db_session.close()


@app.route('/api/admin/users/<int:user_id>/unblock', methods=['POST'])
def unblock_user(user_id):
    """Unblock a user account (Admin only)"""
    db_session = Session()
    
    try:
        user = db_session.query(User).filter_by(id=user_id).first()
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        user.is_blocked = False
        user.is_active = True
        db_session.commit()
        
        return jsonify({
            'message': f'User {user.username} has been unblocked',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db_session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        db_session.close()


@app.route('/api/admin/users/<int:user_id>/details', methods=['GET'])
def get_user_details(user_id):
    """Get detailed user information including full login history (Admin only)"""
    db_session = Session()
    
    try:
        user = db_session.query(User).filter_by(id=user_id).first()
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Get all login history for this user
        login_history = db_session.query(LoginHistory).filter_by(
            user_id=user_id
        ).order_by(desc(LoginHistory.timestamp)).all()
        
        # Get anomaly alerts for this user
        anomaly_alerts = db_session.query(AnomalyAlert).filter_by(
            user_id=user_id
        ).order_by(desc(AnomalyAlert.timestamp)).all()
        
        # Calculate statistics
        total_logins = len(login_history)
        successful_logins = sum(1 for login in login_history if login.success)
        failed_logins = total_logins - successful_logins
        anomalous_logins = sum(1 for login in login_history if login.is_anomalous)
        
        return jsonify({
            'user': user.to_dict(),
            'login_history': [login.to_dict() for login in login_history],
            'anomaly_alerts': [alert.to_dict() for alert in anomaly_alerts],
            'statistics': {
                'total_logins': total_logins,
                'successful_logins': successful_logins,
                'failed_logins': failed_logins,
                'anomalous_logins': anomalous_logins,
                'total_alerts': len(anomaly_alerts)
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db_session.close()


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'models_loaded': anomaly_detector.is_trained
    }), 200


@app.route('/api/admin/resolve-alert/<int:alert_id>', methods=['POST'])
def resolve_alert(alert_id):
    """Resolve an anomaly alert (admin only)"""
    db_session = Session()
    
    try:
        # Admin-only endpoint - check credentials from request
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Unauthorized'}), 401
        
        data = request.get_json() or {}
        notes = data.get('notes', '')
        
        # Find the alert
        alert = db_session.query(AnomalyAlert).filter_by(id=alert_id).first()
        
        if not alert:
            return jsonify({'error': 'Alert not found'}), 404
        
        if alert.is_resolved:
            return jsonify({'error': 'Alert already resolved'}), 400
        
        # Mark as resolved
        alert.is_resolved = True
        alert.resolved_at = datetime.utcnow()
        alert.resolved_by = 'admin'
        alert.notes = notes or 'Manually resolved by admin'
        
        db_session.commit()
        
        return jsonify({
            'message': 'Alert resolved successfully',
            'alert': alert.to_dict()
        }), 200
        
    except Exception as e:
        db_session.rollback()
        print(f"Error resolving alert: {e}")
        return jsonify({'error': 'Internal server error'}), 500
    finally:
        db_session.close()


@app.route('/api/admin/dismiss-alert/<int:alert_id>', methods=['POST'])
def dismiss_alert(alert_id):
    """Dismiss an anomaly alert as false positive (admin only)"""
    db_session = Session()
    
    try:
        # Admin-only endpoint
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Unauthorized'}), 401
        
        data = request.get_json() or {}
        notes = data.get('notes', '')
        
        # Find the alert
        alert = db_session.query(AnomalyAlert).filter_by(id=alert_id).first()
        
        if not alert:
            return jsonify({'error': 'Alert not found'}), 404
        
        if alert.is_resolved:
            return jsonify({'error': 'Alert already resolved'}), 400
        
        # Mark as resolved with false positive note
        alert.is_resolved = True
        alert.resolved_at = datetime.utcnow()
        alert.resolved_by = 'admin'
        alert.notes = f'False positive - dismissed by admin. {notes}'
        
        db_session.commit()
        
        return jsonify({
            'message': 'Alert dismissed successfully',
            'alert': alert.to_dict()
        }), 200
        
    except Exception as e:
        db_session.rollback()
        print(f"Error dismissing alert: {e}")
        return jsonify({'error': 'Internal server error'}), 500
    finally:
        db_session.close()


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
