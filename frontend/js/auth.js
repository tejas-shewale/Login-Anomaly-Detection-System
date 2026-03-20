// Authentication Helper Functions

/**
 * Save authentication token and user data to local storage
 */
function saveAuthData(token, userData) {
    localStorage.setItem(STORAGE_KEYS.TOKEN, token);
    localStorage.setItem(STORAGE_KEYS.USER, JSON.stringify(userData));
    if (userData.username) {
        localStorage.setItem(STORAGE_KEYS.USERNAME, userData.username);
    }
}

/**
 * Get authentication token from local storage
 */
function getAuthToken() {
    return localStorage.getItem(STORAGE_KEYS.TOKEN);
}

/**
 * Get user data from local storage
 */
function getUserData() {
    const userData = localStorage.getItem(STORAGE_KEYS.USER);
    return userData ? JSON.parse(userData) : null;
}

/**
 * Clear authentication data (logout)
 */
function clearAuthData() {
    localStorage.removeItem(STORAGE_KEYS.TOKEN);
    localStorage.removeItem(STORAGE_KEYS.USER);
    localStorage.removeItem(STORAGE_KEYS.USERNAME);
}

/**
 * Check if user is authenticated
 */
function isAuthenticated() {
    return getAuthToken() !== null;
}

/**
 * Redirect to login if not authenticated
 */
function requireAuth() {
    if (!isAuthenticated()) {
        window.location.href = 'login.html';
        return false;
    }
    return true;
}

/**
 * Make authenticated API request
 */
async function authenticatedFetch(url, options = {}) {
    const token = getAuthToken();
    
    if (!token) {
        throw new Error('No authentication token found');
    }
    
    const headers = {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`,
        ...options.headers
    };
    
    const response = await fetch(url, {
        ...options,
        headers
    });
    
    // If unauthorized, redirect to login
    if (response.status === 401) {
        clearAuthData();
        window.location.href = 'login.html';
        throw new Error('Session expired. Please login again.');
    }
    
    return response;
}

/**
 * Display alert message
 */
function showAlert(message, type = 'info') {
    const container = document.getElementById('alert-container');
    if (!container) return;
    
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} fade-in`;
    alertDiv.innerHTML = `
        ${message}
        <button class="close-btn" onclick="this.parentElement.remove()">&times;</button>
    `;
    
    container.innerHTML = '';
    container.appendChild(alertDiv);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        alertDiv.remove();
    }, 5000);
}

/**
 * Show/hide loading indicator
 */
function toggleLoading(show = true, elementId = 'loading') {
    const loading = document.getElementById(elementId);
    if (loading) {
        if (show) {
            loading.classList.remove('hidden');
        } else {
            loading.classList.add('hidden');
        }
    }
}

/**
 * Format date string
 */
function formatDate(dateString) {
    if (!dateString) return 'N/A';
    const date = new Date(dateString);
    return date.toLocaleString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

/**
 * Get risk badge HTML
 */
function getRiskBadge(score) {
    if (score < 0.3) {
        return '<span class="badge badge-success">Low</span>';
    } else if (score < 0.8) {
        return '<span class="badge badge-warning">Medium</span>';
    } else {
        return '<span class="badge badge-danger">High</span>';
    }
}

/**
 * Get status badge HTML
 */
function getStatusBadge(success) {
    if (success) {
        return '<span class="badge badge-success">Success</span>';
    } else {
        return '<span class="badge badge-danger">Failed</span>';
    }
}

/**
 * Get severity badge HTML for anomaly alerts
 */
function getSeverityBadge(severity) {
    const severityLower = (severity || '').toLowerCase();
    
    if (severityLower === 'low') {
        return '<span class="badge badge-success">Low</span>';
    } else if (severityLower === 'medium') {
        return '<span class="badge badge-warning">Medium</span>';
    } else if (severityLower === 'high') {
        return '<span class="badge badge-danger">High</span>';
    } else {
        return '<span class="badge badge-secondary">Unknown</span>';
    }
}

/**
 * Logout function
 */
function logout() {
    clearAuthData();
    window.location.href = 'login.html';
}

// Add logout event listener if button exists
document.addEventListener('DOMContentLoaded', () => {
    const logoutBtn = document.getElementById('logout-btn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', logout);
    }
});
