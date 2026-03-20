"""
Anomaly Detection Models Module
Implements both supervised and unsupervised ML models as per research paper
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.svm import OneClassSVM
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import joblib
import os
from datetime import datetime


class AnomalyDetector:
    """
    Ensemble anomaly detection system combining:
    1. Isolation Forest (unsupervised - for unknown attacks)
    2. Random Forest Classifier (supervised - for known attack patterns)
    3. One-Class SVM (unsupervised - for outlier detection)
    """
    
    def __init__(self, config):
        self.config = config
        self.isolation_forest = None
        self.random_forest = None
        self.one_class_svm = None
        self.scaler = StandardScaler()
        self.is_trained = False
        self.model_path = config.MODEL_PATH
        
        # Create model directory if it doesn't exist
        os.makedirs(self.model_path, exist_ok=True)
    
    def train_models(self, X_train, y_train=None):
        """
        Train all models in the ensemble
        
        Args:
            X_train: Training feature vectors
            y_train: Labels (optional, for supervised model only)
        """
        print("Training Anomaly Detection Models...")
        
        # Standardize features
        X_train_scaled = self.scaler.fit_transform(X_train)
        
        # 1. Train Isolation Forest (unsupervised)
        print("Training Isolation Forest...")
        self.isolation_forest = IsolationForest(
            n_estimators=100,
            contamination=0.1,  # Expected proportion of outliers
            random_state=42,
            n_jobs=-1
        )
        self.isolation_forest.fit(X_train_scaled)
        
        # 2. Train One-Class SVM (unsupervised)
        print("Training One-Class SVM...")
        self.one_class_svm = OneClassSVM(
            kernel='rbf',
            gamma='auto',
            nu=0.1  # Upper bound on fraction of outliers
        )
        self.one_class_svm.fit(X_train_scaled)
        
        # 3. Train Random Forest (supervised - if labels provided)
        if y_train is not None:
            print("Training Random Forest Classifier...")
            self.random_forest = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42,
                n_jobs=-1,
                class_weight='balanced'  # Handle imbalanced data
            )
            self.random_forest.fit(X_train_scaled, y_train)
        
        self.is_trained = True
        print("All models trained successfully!")
        
        return self
    
    def predict_anomaly_score(self, X):
        """
        Predict anomaly score using ensemble of models
        
        Returns:
            anomaly_score: Float between 0 (normal) and 1 (anomalous)
            model_scores: Dictionary of individual model scores
        """
        if not self.is_trained:
            # Load pre-trained models if available
            self.load_models()
        
        # Standardize input
        X_scaled = self.scaler.transform(X)
        
        model_scores = {}
        
        # 1. Isolation Forest score
        if self.isolation_forest is not None:
            # Returns -1 for outliers, 1 for inliers
            if_prediction = self.isolation_forest.predict(X_scaled)
            if_score = self.isolation_forest.score_samples(X_scaled)
            # Normalize to 0-1 range (higher = more anomalous)
            if_anomaly_score = self._normalize_if_score(if_score)
            model_scores['isolation_forest'] = float(if_anomaly_score[0])
        else:
            model_scores['isolation_forest'] = 0.5
        
        # 2. One-Class SVM score
        if self.one_class_svm is not None:
            # Returns -1 for outliers, 1 for inliers
            svm_prediction = self.one_class_svm.predict(X_scaled)
            svm_decision = self.one_class_svm.decision_function(X_scaled)
            # Normalize to 0-1 range
            svm_anomaly_score = self._normalize_svm_score(svm_decision)
            model_scores['one_class_svm'] = float(svm_anomaly_score[0])
        else:
            model_scores['one_class_svm'] = 0.5
        
        # 3. Random Forest score (if available)
        if self.random_forest is not None:
            # Get probability of being anomalous (class 1)
            rf_proba = self.random_forest.predict_proba(X_scaled)
            rf_anomaly_score = rf_proba[0][1] if len(rf_proba[0]) > 1 else 0.5
            model_scores['random_forest'] = float(rf_anomaly_score)
        else:
            model_scores['random_forest'] = 0.5
        
        # Aggregate scores using weighted average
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
        # IF scores are typically in range [-0.5, 0.5]
        # More negative = more anomalous
        normalized = (-score + 0.5)  # Convert to 0-1 range
        return np.clip(normalized, 0, 1)
    
    def _normalize_svm_score(self, score):
        """Normalize One-Class SVM score to 0-1 range"""
        # SVM decision function: positive = inlier, negative = outlier
        # Convert to 0-1 where 1 is anomalous
        # Use sigmoid transformation
        normalized = 1 / (1 + np.exp(score))
        return normalized
    
    def determine_risk_level(self, anomaly_score):
        """
        Determine risk level based on thresholds from config
        
        Returns: 'low', 'medium', or 'high'
        """
        if anomaly_score < self.config.ANOMALY_THRESHOLD_LOW:
            return 'low'
        elif anomaly_score < self.config.ANOMALY_THRESHOLD_HIGH:
            return 'medium'
        else:
            return 'high'
    
    def save_models(self):
        """Save trained models to disk"""
        if not self.is_trained:
            print("Models not trained yet. Cannot save.")
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save each model
        if self.isolation_forest is not None:
            joblib.dump(
                self.isolation_forest, 
                os.path.join(self.model_path, f'isolation_forest_{timestamp}.pkl')
            )
        
        if self.one_class_svm is not None:
            joblib.dump(
                self.one_class_svm,
                os.path.join(self.model_path, f'one_class_svm_{timestamp}.pkl')
            )
        
        if self.random_forest is not None:
            joblib.dump(
                self.random_forest,
                os.path.join(self.model_path, f'random_forest_{timestamp}.pkl')
            )
        
        # Save scaler
        joblib.dump(
            self.scaler,
            os.path.join(self.model_path, f'scaler_{timestamp}.pkl')
        )
        
        print(f"Models saved successfully to {self.model_path}")
    
    def load_models(self, timestamp=None):
        """Load pre-trained models from disk"""
        try:
            if timestamp is None:
                # Load latest models
                files = os.listdir(self.model_path)
                if not files:
                    print("No pre-trained models found. Using default configuration.")
                    self._initialize_default_models()
                    return
                
                # Get latest timestamp
                timestamps = set()
                for f in files:
                    if '_' in f:
                        ts = f.split('_')[2].replace('.pkl', '')
                        timestamps.add(ts)
                
                if timestamps:
                    timestamp = sorted(timestamps)[-1]
                else:
                    print("No valid model files found.")
                    self._initialize_default_models()
                    return
            
            # Load models
            if_path = os.path.join(self.model_path, f'isolation_forest_{timestamp}.pkl')
            svm_path = os.path.join(self.model_path, f'one_class_svm_{timestamp}.pkl')
            rf_path = os.path.join(self.model_path, f'random_forest_{timestamp}.pkl')
            scaler_path = os.path.join(self.model_path, f'scaler_{timestamp}.pkl')
            
            if os.path.exists(if_path):
                self.isolation_forest = joblib.load(if_path)
            
            if os.path.exists(svm_path):
                self.one_class_svm = joblib.load(svm_path)
            
            if os.path.exists(rf_path):
                self.random_forest = joblib.load(rf_path)
            
            if os.path.exists(scaler_path):
                self.scaler = joblib.load(scaler_path)
            
            self.is_trained = True
            print(f"Models loaded successfully from {self.model_path}")
            
        except Exception as e:
            print(f"Error loading models: {e}")
            self._initialize_default_models()
    
    def _initialize_default_models(self):
        """Initialize models with default configuration and dummy training data"""
        print("Initializing default models...")
        
        # Create dummy training data for initialization (19 features as per FeatureExtractor)
        # This is just to fit the scaler and models so they can be used
        np.random.seed(42)
        n_samples = 100
        n_features = 19
        X_dummy = np.random.randn(n_samples, n_features)
        
        # Fit the scaler
        X_scaled = self.scaler.fit_transform(X_dummy)
        
        # Create and fit Isolation Forest
        self.isolation_forest = IsolationForest(
            n_estimators=100,
            contamination=0.1,
            random_state=42
        )
        self.isolation_forest.fit(X_scaled)
        
        # Create and fit One-Class SVM
        self.one_class_svm = OneClassSVM(kernel='rbf', gamma='auto', nu=0.1)
        self.one_class_svm.fit(X_scaled)
        
        # Random Forest will remain None until we have labeled data
        self.random_forest = None
        
        self.is_trained = True
        print("Default models initialized and fitted with dummy data.")


class ModelTrainer:
    """Utility class for training models on historical data"""
    
    @staticmethod
    def prepare_training_data(login_history):
        """
        Prepare training data from login history
        
        Args:
            login_history: List of LoginHistory objects
        
        Returns:
            X: Feature matrix
            y: Labels (1 for anomalous, 0 for normal)
        """
        X = []
        y = []
        
        for login in login_history:
            # Extract features (simplified - should match FeatureExtractor output)
            features = [
                login.timestamp.hour if login.timestamp else 0,
                login.timestamp.weekday() if login.timestamp else 0,
                1 if (login.timestamp and login.timestamp.weekday() >= 5) else 0,
                1 if login.unusual_hour else 0,
                # Add more features as extracted by FeatureExtractor
                login.login_velocity or 0,
                1 if login.device_changed else 0,
                login.failed_attempts_before or 0,
                login.anomaly_score or 0
            ]
            
            X.append(features)
            y.append(1 if login.is_anomalous else 0)
        
        return np.array(X), np.array(y)
