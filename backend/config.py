"""
Configuration file for the Login Anomaly Detection System
"""
import os
from datetime import timedelta

class Config:
    # Database Configuration
    SQLALCHEMY_DATABASE_URI = 'sqlite:///login_anomaly_detection.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Secret key for JWT
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key-change-in-production'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    
    # ML Model Configuration
    ANOMALY_THRESHOLD_LOW = 0.3
    ANOMALY_THRESHOLD_MEDIUM = 0.6
    ANOMALY_THRESHOLD_HIGH = 0.8
    
    # Rate Limiting
    MAX_LOGIN_ATTEMPTS = 5
    LOGIN_ATTEMPT_WINDOW = 300  # 5 minutes in seconds
    
    # Adaptive Authentication
    ENABLE_ADAPTIVE_AUTH = True
    REQUIRE_OTP_ON_ANOMALY = True
    
    # Feature Engineering
    SUSPICIOUS_LOGIN_HOURS = list(range(0, 6))  # 12 AM to 6 AM
    MAX_LOGIN_VELOCITY_KM = 500  # Max km between logins in short time
    
    # Model paths
    MODEL_PATH = 'backend/ml_models/trained_models/'
    
    # CORS
    CORS_ORIGINS = ['http://localhost:3000', 'http://127.0.0.1:5500', 'http://localhost:8080', 'http://127.0.0.1:8080']
