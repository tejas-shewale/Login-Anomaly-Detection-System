// Dashboard Page JavaScript

document.addEventListener('DOMContentLoaded', async () => {
    // Check authentication
    if (!requireAuth()) {
        return;
    }
    
    // Load user profile and login history
    await loadUserProfile();
    await loadLoginHistory();
    
    // Auto-refresh login history every 30 seconds
    setInterval(async () => {
        await loadLoginHistory();
    }, 30000);
});

/**
 * Load user profile data
 */
async function loadUserProfile() {
    try {
        const response = await authenticatedFetch(API.PROFILE);
        
        if (response.ok) {
            const data = await response.json();
            const user = data.user;
            
            // Update UI with user data
            document.getElementById('username-display').textContent = user.username;
            document.getElementById('user-fullname').textContent = user.full_name || user.username;
            
            // Update risk score
            const riskScore = user.risk_score || 0;
            document.getElementById('user-risk-score').textContent = riskScore.toFixed(3);
            
            // Update risk bar
            const riskBar = document.getElementById('user-risk-bar');
            riskBar.style.width = `${riskScore * 100}%`;
            
            // Set risk level
            let riskClass = 'risk-low';
            let riskText = 'Low';
            
            if (riskScore >= 0.8) {
                riskClass = 'risk-high';
                riskText = 'High';
            } else if (riskScore >= 0.3) {
                riskClass = 'risk-medium';
                riskText = 'Medium';
            }
            
            riskBar.className = `risk-bar-fill ${riskClass}`;
            document.getElementById('risk-badge').textContent = `Risk: ${riskText}`;
            document.getElementById('risk-badge').className = `badge badge-${riskText === 'Low' ? 'success' : riskText === 'Medium' ? 'warning' : 'danger'}`;
            
        } else {
            showAlert('Failed to load profile', 'error');
        }
    } catch (error) {
        console.error('Error loading profile:', error);
        showAlert('Error loading profile', 'error');
    }
}

/**
 * Load login history
 */
async function loadLoginHistory() {
    toggleLoading(true);
    
    try {
        const response = await authenticatedFetch(`${API.LOGIN_HISTORY}?limit=20`);
        
        if (response.ok) {
            const data = await response.json();
            const history = data.login_history || [];
            
            toggleLoading(false);
            
            if (history.length === 0) {
                document.getElementById('no-history').classList.remove('hidden');
                document.getElementById('login-history-container').classList.add('hidden');
            } else {
                document.getElementById('no-history').classList.add('hidden');
                document.getElementById('login-history-container').classList.remove('hidden');
                
                // Populate table
                const tbody = document.getElementById('login-history-tbody');
                tbody.innerHTML = '';
                
                history.forEach(login => {
                    const row = document.createElement('tr');
                    
                    // Highlight anomalous logins
                    if (login.is_anomalous) {
                        row.style.backgroundColor = '#fef3c7';
                    }
                    
                    // Format location display
                    const country = login.country || 'Unknown';
                    const city = login.city || 'Unknown';
                    const locationDisplay = (country === 'Local' && city === 'Development') 
                        ? '🏠 Local Machine' 
                        : `${country}<br><small style="color: #6b7280;">${city}</small>`;
                    
                    row.innerHTML = `
                        <td>${formatDate(login.timestamp)}</td>
                        <td>${locationDisplay}</td>
                        <td>
                            ${login.device_type || 'Unknown'}<br>
                            <small style="color: #6b7280;">${login.browser || ''}</small>
                        </td>
                        <td>${login.ip_address || 'N/A'}</td>
                        <td>${getStatusBadge(login.success)}</td>
                        <td>
                            ${getRiskBadge(login.anomaly_score || 0)}<br>
                            <small style="color: #6b7280;">${(login.anomaly_score || 0).toFixed(3)}</small>
                        </td>
                    `;
                    
                    tbody.appendChild(row);
                });
            }
        } else {
            toggleLoading(false);
            showAlert('Failed to load login history', 'error');
        }
    } catch (error) {
        console.error('Error loading login history:', error);
        toggleLoading(false);
        showAlert('Error loading login history', 'error');
    }
}
