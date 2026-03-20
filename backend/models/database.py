"""
Database models for the Login Anomaly Detection System
"""
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Float, Boolean, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
import bcrypt
import json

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
    
    # Relationships
    login_history = relationship('LoginHistory', back_populates='user', cascade='all, delete-orphan')
    anomaly_alerts = relationship('AnomalyAlert', back_populates='user', cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    def check_password(self, password):
        """Verify password"""
        return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))
    
    def to_dict(self):
        """Convert user to dictionary"""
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


class LoginHistory(Base):
    __tablename__ = 'login_history'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    ip_address = Column(String(50))
    country = Column(String(100))
    city = Column(String(100))
    latitude = Column(Float)
    longitude = Column(Float)
    device_type = Column(String(50))
    browser = Column(String(100))
    os = Column(String(100))
    user_agent = Column(Text)
    success = Column(Boolean, default=True)
    failure_reason = Column(String(200))
    anomaly_score = Column(Float, default=0.0)
    is_anomalous = Column(Boolean, default=False)
    authentication_method = Column(String(50), default='password')  # password, otp, biometric
    session_id = Column(String(100))
    
    # Behavioral features (computed)
    login_velocity = Column(Float)  # km from last login
    time_since_last_login = Column(Float)  # hours
    failed_attempts_before = Column(Integer, default=0)
    device_changed = Column(Boolean, default=False)
    unusual_hour = Column(Boolean, default=False)
    
    # Relationships
    user = relationship('User', back_populates='login_history')
    
    def to_dict(self):
        """Convert login history to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'ip_address': self.ip_address,
            'country': self.country,
            'city': self.city,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'device_type': self.device_type,
            'browser': self.browser,
            'os': self.os,
            'success': self.success,
            'failure_reason': self.failure_reason,
            'anomaly_score': self.anomaly_score,
            'is_anomalous': self.is_anomalous,
            'authentication_method': self.authentication_method,
            'login_velocity': self.login_velocity,
            'time_since_last_login': self.time_since_last_login,
            'failed_attempts_before': self.failed_attempts_before,
            'device_changed': self.device_changed,
            'unusual_hour': self.unusual_hour
        }


class AnomalyAlert(Base):
    __tablename__ = 'anomaly_alerts'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    login_history_id = Column(Integer, ForeignKey('login_history.id'))
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    anomaly_type = Column(String(100))  # velocity, device_change, unusual_hour, brute_force, etc.
    severity = Column(String(20))  # low, medium, high
    anomaly_score = Column(Float)
    description = Column(Text)
    action_taken = Column(String(100))  # challenge, block, notify, allow
    is_resolved = Column(Boolean, default=False)
    resolved_at = Column(DateTime)
    resolved_by = Column(String(100))
    notes = Column(Text)
    
    # Relationships
    user = relationship('User', back_populates='anomaly_alerts')
    
    def to_dict(self):
        """Convert anomaly alert to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'login_history_id': self.login_history_id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'anomaly_type': self.anomaly_type,
            'severity': self.severity,
            'anomaly_score': self.anomaly_score,
            'description': self.description,
            'action_taken': self.action_taken,
            'is_resolved': self.is_resolved,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None,
            'resolved_by': self.resolved_by,
            'notes': self.notes
        }


class IPReputation(Base):
    __tablename__ = 'ip_reputation'
    
    id = Column(Integer, primary_key=True)
    ip_address = Column(String(50), unique=True, nullable=False)
    reputation_score = Column(Float, default=0.0)  # 0 = good, 1 = bad
    is_blocked = Column(Boolean, default=False)
    failed_attempts = Column(Integer, default=0)
    last_seen = Column(DateTime, default=datetime.utcnow)
    country = Column(String(100))
    notes = Column(Text)
    
    def to_dict(self):
        """Convert IP reputation to dictionary"""
        return {
            'id': self.id,
            'ip_address': self.ip_address,
            'reputation_score': self.reputation_score,
            'is_blocked': self.is_blocked,
            'failed_attempts': self.failed_attempts,
            'last_seen': self.last_seen.isoformat() if self.last_seen else None,
            'country': self.country,
            'notes': self.notes
        }


class OTPVerification(Base):
    __tablename__ = 'otp_verification'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    otp_code = Column(String(10), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    is_used = Column(Boolean, default=False)
    is_valid = Column(Boolean, default=True)
    verification_type = Column(String(50))  # email, sms
    
    def to_dict(self):
        """Convert OTP to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'is_used': self.is_used,
            'is_valid': self.is_valid,
            'verification_type': self.verification_type
        }


# Database initialization
def init_db(database_uri='sqlite:///login_anomaly_detection.db'):
    """Initialize database and create all tables"""
    engine = create_engine(database_uri, echo=True)
    Base.metadata.create_all(engine)
    return engine


def get_session(engine):
    """Get database session"""
    Session = sessionmaker(bind=engine)
    return Session()
