# Quick Start Guide

## Login Anomaly Detection System - Quick Start

### Prerequisites
- Python 3.8 or higher installed
- Modern web browser (Chrome, Firefox, Edge, Safari)

### Quick Setup (Windows)

1. **Automated Setup:**
   Simply double-click `start.bat` file. This will:
   - Install all dependencies
   - Initialize the database
   - Start the backend server

2. **Open the Application:**
   - Open your browser
   - Navigate to `frontend/index.html` or use Live Server

### Quick Setup (Manual)

1. **Install Dependencies:**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Initialize Database:**
   ```bash
   python init_database.py
   ```

3. **Start Backend:**
   ```bash
   python app.py
   ```

4. **Open Frontend:**
   - Open `frontend/index.html` in your browser
   - Or use Live Server extension in VS Code

### Test Credentials

**Sample Users:**
- Username: `john_doe` | Password: `password123`
- Username: `jane_smith` | Password: `password123`
- Username: `test_user` | Password: `test123`
- Username: `admin` | Password: `admin123`

### Testing Anomaly Detection

1. **Normal Login (Low Risk):**
   - Login during normal hours (6 AM - 11 PM)
   - Use same device/browser

2. **Trigger Anomaly (Medium/High Risk):**
   - Try logging in during unusual hours
   - Change your browser or device
   - Simulate failed login attempts
   - The system will prompt for OTP verification

3. **View Results:**
   - Check your dashboard for login history
   - View anomaly scores and risk levels
   - Monitor security alerts

### Admin Dashboard

Access the admin panel at `admin.html` to see:
- System-wide statistics
- All anomaly alerts
- User risk scores
- IP reputation data

### Troubleshooting

**Backend Error:**
- Ensure Python 3.8+ is installed
- Run: `pip install -r requirements.txt`
- Check if port 5000 is available

**Frontend Can't Connect:**
- Ensure backend is running on http://localhost:5000
- Check browser console for errors
- Verify CORS settings

**Database Issues:**
- Delete `login_anomaly_detection.db` if it exists
- Run `python init_database.py` again

### API Testing

Test the API using curl or Postman:

```bash
# Health Check
curl http://localhost:5000/api/health

# Register User
curl -X POST http://localhost:5000/api/register \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","email":"test@test.com","password":"test123"}'

# Login
curl -X POST http://localhost:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"test123"}'
```

### Next Steps

1. Explore the user dashboard
2. Try different login scenarios
3. Check admin panel for anomaly alerts
4. Review the research paper implementation
5. Customize thresholds in `backend/config.py`

---

For detailed documentation, see [README.md](README.md)
