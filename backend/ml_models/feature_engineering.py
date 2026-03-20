"""
Feature Engineering Module for Login Anomaly Detection
Implements the research paper's methodology for extracting behavioral features
"""
import math
from datetime import datetime, timedelta
from user_agents import parse as parse_user_agent


class FeatureExtractor:
    """Extract features from login events for anomaly detection"""
    
    def __init__(self, config):
        self.config = config
        self.suspicious_hours = config.SUSPICIOUS_LOGIN_HOURS
    
    def extract_features(self, login_data, user_history, db_session):
        """
        Extract all features from login event as per research paper methodology
        
        Features extracted:
        1. Login time patterns (unusual hours)
        2. Login velocity (rapid logins across locations)
        3. Device/browser fingerprint changes
        4. Failed login ratios
        5. Time since last login
        6. IP reputation
        7. Geographic location changes
        """
        features = {}
        
        # Extract timestamp features
        timestamp = login_data.get('timestamp', datetime.utcnow())
        features['hour_of_day'] = timestamp.hour
        features['day_of_week'] = timestamp.weekday()
        features['is_weekend'] = 1 if timestamp.weekday() >= 5 else 0
        features['unusual_hour'] = 1 if timestamp.hour in self.suspicious_hours else 0
        
        # Extract device and browser features
        user_agent_string = login_data.get('user_agent', '')
        ua = parse_user_agent(user_agent_string)
        
        features['device_type'] = self._encode_device_type(ua.device.family)
        features['browser_type'] = self._encode_browser(ua.browser.family)
        features['os_type'] = self._encode_os(ua.os.family)
        
        # Calculate behavioral features from history
        if user_history and len(user_history) > 0:
            last_login = user_history[0]
            
            # Time since last login (in hours)
            time_diff = (timestamp - last_login.timestamp).total_seconds() / 3600
            features['time_since_last_login'] = time_diff
            
            # Login velocity (km between locations)
            if login_data.get('latitude') and login_data.get('longitude'):
                if last_login.latitude and last_login.longitude:
                    velocity = self._calculate_distance(
                        last_login.latitude, last_login.longitude,
                        login_data['latitude'], login_data['longitude']
                    )
                    features['login_velocity'] = velocity
                    features['high_velocity'] = 1 if velocity > self.config.MAX_LOGIN_VELOCITY_KM else 0
                else:
                    features['login_velocity'] = 0
                    features['high_velocity'] = 0
            else:
                features['login_velocity'] = 0
                features['high_velocity'] = 0
            
            # Device changed
            device_changed = (
                last_login.device_type != login_data.get('device_type') or
                last_login.browser != login_data.get('browser') or
                last_login.os != login_data.get('os')
            )
            features['device_changed'] = 1 if device_changed else 0
            
            # Country changed
            features['country_changed'] = 1 if last_login.country != login_data.get('country') else 0
            
            # Calculate failed login ratio (last 10 attempts)
            recent_logins = user_history[:10]
            failed_count = sum(1 for login in recent_logins if not login.success)
            features['failed_login_ratio'] = failed_count / len(recent_logins) if recent_logins else 0
            features['failed_attempts_before'] = failed_count
            
            # Login frequency (logins in last 24 hours)
            last_24h = timestamp - timedelta(hours=24)
            recent_24h_logins = [l for l in user_history if l.timestamp >= last_24h]
            features['login_frequency_24h'] = len(recent_24h_logins)
            
            # Average login interval
            if len(user_history) > 1:
                intervals = []
                for i in range(min(9, len(user_history) - 1)):
                    interval = (user_history[i].timestamp - user_history[i + 1].timestamp).total_seconds() / 3600
                    intervals.append(interval)
                features['avg_login_interval'] = sum(intervals) / len(intervals) if intervals else 0
            else:
                features['avg_login_interval'] = 0
        else:
            # First time login - use default values
            features['time_since_last_login'] = 0
            features['login_velocity'] = 0
            features['high_velocity'] = 0
            features['device_changed'] = 0
            features['country_changed'] = 0
            features['failed_login_ratio'] = 0
            features['failed_attempts_before'] = 0
            features['login_frequency_24h'] = 0
            features['avg_login_interval'] = 0
        
        # IP-based features
        ip_address = login_data.get('ip_address')
        if ip_address:
            from models.database import IPReputation
            ip_rep = db_session.query(IPReputation).filter_by(ip_address=ip_address).first()
            if ip_rep:
                features['ip_reputation_score'] = ip_rep.reputation_score
                features['ip_failed_attempts'] = ip_rep.failed_attempts
                features['ip_is_blocked'] = 1 if ip_rep.is_blocked else 0
            else:
                features['ip_reputation_score'] = 0
                features['ip_failed_attempts'] = 0
                features['ip_is_blocked'] = 0
        else:
            features['ip_reputation_score'] = 0
            features['ip_failed_attempts'] = 0
            features['ip_is_blocked'] = 0
        
        return features
    
    def _encode_device_type(self, device):
        """Encode device type to numeric value"""
        device_map = {
            'Other': 0,
            'PC': 1,
            'Mobile': 2,
            'Tablet': 3,
            'Spider': 4
        }
        return device_map.get(device, 0)
    
    def _encode_browser(self, browser):
        """Encode browser to numeric value"""
        browser_map = {
            'Other': 0,
            'Chrome': 1,
            'Firefox': 2,
            'Safari': 3,
            'Edge': 4,
            'IE': 5,
            'Opera': 6
        }
        return browser_map.get(browser, 0)
    
    def _encode_os(self, os):
        """Encode OS to numeric value"""
        os_map = {
            'Other': 0,
            'Windows': 1,
            'Mac OS X': 2,
            'Linux': 3,
            'Android': 4,
            'iOS': 5
        }
        return os_map.get(os, 0)
    
    def _calculate_distance(self, lat1, lon1, lat2, lon2):
        """
        Calculate distance between two coordinates using Haversine formula
        Returns distance in kilometers
        """
        R = 6371  # Earth's radius in kilometers
        
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        delta_lat = math.radians(lat2 - lat1)
        delta_lon = math.radians(lon2 - lon1)
        
        a = math.sin(delta_lat / 2) ** 2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2) ** 2
        c = 2 * math.asin(math.sqrt(a))
        
        distance = R * c
        return distance
    
    def get_feature_vector(self, features):
        """Convert feature dictionary to ordered vector for ML model"""
        feature_order = [
            'hour_of_day', 'day_of_week', 'is_weekend', 'unusual_hour',
            'device_type', 'browser_type', 'os_type',
            'time_since_last_login', 'login_velocity', 'high_velocity',
            'device_changed', 'country_changed',
            'failed_login_ratio', 'failed_attempts_before',
            'login_frequency_24h', 'avg_login_interval',
            'ip_reputation_score', 'ip_failed_attempts', 'ip_is_blocked'
        ]
        
        return [features.get(f, 0) for f in feature_order]
