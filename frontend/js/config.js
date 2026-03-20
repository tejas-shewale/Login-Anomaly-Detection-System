// API Configuration
const API_BASE_URL = 'http://localhost:5000/api';

// API Endpoints
const API = {
    REGISTER: `${API_BASE_URL}/register`,
    LOGIN: `${API_BASE_URL}/login`,
    VERIFY_OTP: `${API_BASE_URL}/verify-otp`,
    PROFILE: `${API_BASE_URL}/user/profile`,
    LOGIN_HISTORY: `${API_BASE_URL}/user/login-history`,
    ADMIN_ANOMALIES: `${API_BASE_URL}/admin/anomalies`,
    ADMIN_USERS: `${API_BASE_URL}/admin/users`,
    ADMIN_STATS: `${API_BASE_URL}/admin/stats`,
    HEALTH: `${API_BASE_URL}/health`
};

// Local Storage Keys
const STORAGE_KEYS = {
    TOKEN: 'auth_token',
    USER: 'user_data',
    USERNAME: 'username'
};
