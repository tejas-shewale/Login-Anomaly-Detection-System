"""
Initialize database and create sample data for testing
"""
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.database import init_db, get_session, User, LoginHistory, IPReputation
from datetime import datetime, timedelta
import random

def create_sample_data():
    """Create sample users and data for testing"""
    
    print("Initializing database...")
    engine = init_db('sqlite:///login_anomaly_detection.db')
    session = get_session(engine)
    
    print("Creating sample users...")
    
    # Create admin user
    admin = User(
        username='admin',
        email='admin@example.com',
        full_name='System Administrator',
        is_active=True
    )
    admin.set_password('admin123')
    session.add(admin)
    
    # Create sample users
    users_data = [
        {'username': 'john_doe', 'email': 'john@example.com', 'full_name': 'John Doe', 'password': 'password123'},
        {'username': 'jane_smith', 'email': 'jane@example.com', 'full_name': 'Jane Smith', 'password': 'password123'},
        {'username': 'test_user', 'email': 'test@example.com', 'full_name': 'Test User', 'password': 'test123'},
    ]
    
    for user_data in users_data:
        user = User(
            username=user_data['username'],
            email=user_data['email'],
            full_name=user_data['full_name'],
            is_active=True
        )
        user.set_password(user_data['password'])
        session.add(user)
    
    session.commit()
    
    print("Creating sample login history...")
    
    # Create sample login history for testing
    users = session.query(User).all()
    
    devices = ['PC', 'Mobile', 'Tablet']
    browsers = ['Chrome', 'Firefox', 'Safari', 'Edge']
    oses = ['Windows', 'Mac OS X', 'Android', 'iOS', 'Linux']
    countries = ['USA', 'UK', 'India', 'Germany', 'France']
    cities = ['New York', 'London', 'Mumbai', 'Berlin', 'Paris']
    
    for user in users:
        # Create 10 login records per user
        for i in range(10):
            timestamp = datetime.utcnow() - timedelta(days=random.randint(0, 30), hours=random.randint(0, 23))
            
            login = LoginHistory(
                user_id=user.id,
                timestamp=timestamp,
                ip_address=f"192.168.{random.randint(0, 255)}.{random.randint(1, 255)}",
                country=random.choice(countries),
                city=random.choice(cities),
                latitude=random.uniform(-90, 90),
                longitude=random.uniform(-180, 180),
                device_type=random.choice(devices),
                browser=random.choice(browsers),
                os=random.choice(oses),
                user_agent=f"Mozilla/5.0 ({random.choice(oses)})",
                success=random.random() > 0.1,  # 90% success rate
                anomaly_score=random.uniform(0, 0.5),  # Most are low risk
                is_anomalous=False,
                unusual_hour=(timestamp.hour in range(0, 6)),
                login_velocity=random.uniform(0, 100) if i > 0 else 0,
                time_since_last_login=random.uniform(1, 48) if i > 0 else 0,
                failed_attempts_before=random.randint(0, 2),
                device_changed=False
            )
            session.add(login)
        
        # Add 1-2 anomalous logins per user
        for i in range(random.randint(1, 2)):
            timestamp = datetime.utcnow() - timedelta(days=random.randint(0, 7))
            
            anomalous_login = LoginHistory(
                user_id=user.id,
                timestamp=timestamp,
                ip_address=f"185.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 255)}",
                country='Unknown',
                city='Unknown',
                latitude=random.uniform(-90, 90),
                longitude=random.uniform(-180, 180),
                device_type=random.choice(devices),
                browser=random.choice(browsers),
                os=random.choice(oses),
                user_agent=f"Mozilla/5.0 ({random.choice(oses)})",
                success=True,
                anomaly_score=random.uniform(0.6, 0.95),  # High risk
                is_anomalous=True,
                unusual_hour=True,
                login_velocity=random.uniform(500, 2000),  # High velocity
                time_since_last_login=random.uniform(0.1, 1),
                failed_attempts_before=random.randint(0, 5),
                device_changed=True
            )
            session.add(anomalous_login)
    
    print("Creating sample IP reputation data...")
    
    # Create some IP reputation entries
    good_ips = [
        {'ip': '192.168.1.1', 'score': 0.1, 'blocked': False},
        {'ip': '192.168.1.100', 'score': 0.0, 'blocked': False},
    ]
    
    bad_ips = [
        {'ip': '185.220.101.1', 'score': 0.9, 'blocked': True},
        {'ip': '185.220.101.2', 'score': 0.8, 'blocked': True},
    ]
    
    for ip_data in good_ips + bad_ips:
        ip_rep = IPReputation(
            ip_address=ip_data['ip'],
            reputation_score=ip_data['score'],
            is_blocked=ip_data['blocked'],
            failed_attempts=random.randint(0, 10) if ip_data['blocked'] else 0,
            last_seen=datetime.utcnow(),
            country='Unknown'
        )
        session.add(ip_rep)
    
    session.commit()
    
    print("\n" + "="*60)
    print("Database initialized successfully!")
    print("="*60)
    print("\nSample Users Created:")
    print("-" * 60)
    print("Username: admin | Password: admin123 | Email: admin@example.com")
    print("Username: john_doe | Password: password123 | Email: john@example.com")
    print("Username: jane_smith | Password: password123 | Email: jane@example.com")
    print("Username: test_user | Password: test123 | Email: test@example.com")
    print("-" * 60)
    print("\nYou can now start the application:")
    print("1. Backend: python app.py")
    print("2. Frontend: Open index.html in browser")
    print("="*60)
    
    session.close()

if __name__ == '__main__':
    create_sample_data()
