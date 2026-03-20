// Admin Dashboard JavaScript

document.addEventListener('DOMContentLoaded', async () => {
    // Check authentication
    if (!isAuthenticated()) {
        showAlert('Please login to access the admin dashboard', 'error');
        setTimeout(() => {
            window.location.href = 'login.html';
        }, 1000);
        return;
    }
    
    // Check admin role
    const userData = getUserData();
    if (!userData || userData.username !== 'admin') {
        showAlert('Access denied. Admin privileges required.', 'error');
        setTimeout(() => {
            window.location.href = 'dashboard.html';
        }, 1500);
        return;
    }
    
    // Authentication successful - show content
    document.body.classList.remove('auth-checking');
    
    // Load all data
    await loadStats();
    await loadAnomalies();
    await loadUsers();
});

/**
 * Load system statistics
 */
async function loadStats() {
    try {
        const response = await fetch(API.ADMIN_STATS);
        
        if (response.ok) {
            const stats = await response.json();
            
            // Create stat cards
            const statsGrid = document.getElementById('stats-grid');
            statsGrid.innerHTML = `
                <div class="stat-card">
                    <h3>Total Users</h3>
                    <div class="stat-value">${stats.total_users}</div>
                </div>
                
                <div class="stat-card">
                    <h3>Total Logins</h3>
                    <div class="stat-value">${stats.total_logins}</div>
                    <div class="stat-change" style="color: #6b7280;">
                        ${stats.recent_logins_24h} in last 24h
                    </div>
                </div>
                
                <div class="stat-card">
                    <h3>Failed Logins</h3>
                    <div class="stat-value" style="color: ${stats.failed_logins > 0 ? '#ef4444' : '#10b981'};">
                        ${stats.failed_logins}
                    </div>
                </div>
                
                <div class="stat-card">
                    <h3>Anomalous Logins</h3>
                    <div class="stat-value" style="color: #f59e0b;">
                        ${stats.anomalous_logins}
                    </div>
                    <div class="stat-change" style="color: #6b7280;">
                        ${stats.recent_anomalies_24h} in last 24h
                    </div>
                </div>
                
                <div class="stat-card">
                    <h3>Blocked IPs</h3>
                    <div class="stat-value" style="color: #ef4444;">
                        ${stats.blocked_ips}
                    </div>
                </div>
                
                <div class="stat-card">
                    <h3>Unresolved Alerts</h3>
                    <div class="stat-value" style="color: ${stats.unresolved_alerts > 0 ? '#f59e0b' : '#10b981'};">
                        ${stats.unresolved_alerts}
                    </div>
                </div>
            `;
        }
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

/**
 * Load anomaly alerts
 */
async function loadAnomalies() {
    const loadingEl = document.getElementById('loading-anomalies');
    const containerEl = document.getElementById('anomalies-container');
    const noAnomaliesEl = document.getElementById('no-anomalies');
    
    loadingEl.classList.remove('hidden');
    containerEl.classList.add('hidden');
    noAnomaliesEl.classList.add('hidden');
    
    try {
        const response = await fetch(`${API.ADMIN_ANOMALIES}?limit=50`);
        
        if (response.ok) {
            const data = await response.json();
            const anomalies = data.anomalies || [];
            
            loadingEl.classList.add('hidden');
            
            if (anomalies.length === 0) {
                noAnomaliesEl.classList.remove('hidden');
            } else {
                containerEl.classList.remove('hidden');
                
                const tbody = document.getElementById('anomalies-tbody');
                tbody.innerHTML = '';
                
                anomalies.forEach(anomaly => {
                    const row = document.createElement('tr');
                    
                    // Get severity badge
                    let severityBadge = '';
                    if (anomaly.severity === 'high') {
                        severityBadge = '<span class="badge badge-danger">High</span>';
                    } else if (anomaly.severity === 'medium') {
                        severityBadge = '<span class="badge badge-warning">Medium</span>';
                    } else {
                        severityBadge = '<span class="badge badge-primary">Low</span>';
                    }
                    
                    // Action buttons for pending alerts
                    let actionButtons = '';
                    if (!anomaly.is_resolved) {
                        actionButtons = `
                            <button class="btn btn-sm btn-success" onclick="resolveAlert(${anomaly.id})" style="margin-right: 5px;">
                                ✓ Resolve
                            </button>
                            <button class="btn btn-sm btn-danger" onclick="dismissAlert(${anomaly.id})">
                                ✗ Dismiss
                            </button>
                        `;
                    } else {
                        // Show who resolved and when
                        const resolvedInfo = `
                            <div style="color: #6b7280; font-size: 0.875rem;">
                                <div style="color: #10b981;">✓ Resolved</div>
                                <div style="font-size: 0.75rem; margin-top: 2px;">
                                    by ${anomaly.resolved_by || 'system'}<br>
                                    ${anomaly.resolved_at ? formatDate(anomaly.resolved_at) : ''}
                                </div>
                            </div>
                        `;
                        actionButtons = resolvedInfo;
                    }
                    
                    row.innerHTML = `
                        <td>${anomaly.id}</td>
                        <td>${anomaly.user_id}</td>
                        <td>${formatDate(anomaly.timestamp)}</td>
                        <td>${anomaly.anomaly_type || 'N/A'}</td>
                        <td>${severityBadge}</td>
                        <td>${(anomaly.anomaly_score || 0).toFixed(3)}</td>
                        <td>${anomaly.action_taken || 'N/A'}</td>
                        <td>
                            ${anomaly.is_resolved 
                                ? `<span class="badge badge-success" title="${anomaly.notes || 'Resolved'}">Resolved</span>` 
                                : '<span class="badge badge-warning">Pending</span>'}
                        </td>
                        <td>${actionButtons}</td>
                    `;
                    
                    // Add click handler for resolved alerts to show details
                    if (anomaly.is_resolved && anomaly.notes) {
                        row.style.cursor = 'pointer';
                        row.title = `Click to view resolution notes`;
                        row.onclick = () => showResolutionDetails(anomaly);
                    }
                    
                    tbody.appendChild(row);
                });
            }
        }
    } catch (error) {
        console.error('Error loading anomalies:', error);
        loadingEl.classList.add('hidden');
    }
}

/**
 * Load all users
 */
async function loadUsers() {
    const loadingEl = document.getElementById('loading-users');
    const containerEl = document.getElementById('users-container');
    
    loadingEl.classList.remove('hidden');
    containerEl.classList.add('hidden');
    
    try {
        const response = await fetch(API.ADMIN_USERS);
        
        if (response.ok) {
            const data = await response.json();
            const users = data.users || [];
            
            loadingEl.classList.add('hidden');
            containerEl.classList.remove('hidden');
            
            const tbody = document.getElementById('users-tbody');
            tbody.innerHTML = '';
            
            users.forEach(user => {
                const row = document.createElement('tr');
                
                row.innerHTML = `
                    <td>${user.id}</td>
                    <td>${user.username}</td>
                    <td>${user.email}</td>
                    <td>${user.full_name || 'N/A'}</td>
                    <td>
                        ${getRiskBadge(user.risk_score || 0)}<br>
                        <small style="color: #6b7280;">${(user.risk_score || 0).toFixed(3)}</small>
                    </td>
                    <td>${formatDate(user.last_login)}</td>
                    <td>
                        ${user.is_blocked 
                            ? '<span class="badge badge-danger">Blocked</span>' 
                            : user.is_active 
                                ? '<span class="badge badge-success">Active</span>' 
                                : '<span class="badge badge-warning">Inactive</span>'}
                    </td>
                    <td>
                        ${user.username !== 'admin' ? `
                            <button class="btn btn-sm ${user.is_blocked ? 'btn-success' : 'btn-warning'}" 
                                    onclick="toggleUserBlock(${user.id}, ${user.is_blocked})"
                                    title="${user.is_blocked ? 'Unblock User' : 'Block User'}"
                                    style="margin-bottom: 8px;">
                                ${user.is_blocked ? '✓ Unblock' : '🚫 Block'}
                            </button>
                            <br>
                            <button class="btn btn-sm btn-primary" 
                                    onclick="viewUserDetails(${user.id})"
                                    title="View Full History">
                                📊 Details
                            </button>
                        ` : '<em style="color: #6b7280;">System Admin</em>'}
                    </td>
                `;
                
                tbody.appendChild(row);
            });
        }
    } catch (error) {
        console.error('Error loading users:', error);
        loadingEl.classList.add('hidden');
    }
}

/**
 * Toggle user block status (Admin only)
 */
async function toggleUserBlock(userId, isCurrentlyBlocked) {
    const action = isCurrentlyBlocked ? 'unblock' : 'block';
    
    if (!confirm(`Are you sure you want to ${action} this user?`)) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/admin/users/${userId}/${action}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showAlert(`User ${action}ed successfully`, 'success');
            await loadUsers(); // Reload users table
        } else {
            showAlert(data.error || `Failed to ${action} user`, 'error');
        }
    } catch (error) {
        console.error('Error toggling user block:', error);
        showAlert('Failed to update user status', 'error');
    }
}

/**
 * View detailed user information (Admin only)
 */
async function viewUserDetails(userId) {
    try {
        const response = await fetch(`${API_BASE_URL}/admin/users/${userId}/details`);
        
        if (!response.ok) {
            const data = await response.json();
            showAlert(data.error || 'Failed to load user details', 'error');
            return;
        }
        
        const data = await response.json();
        showUserDetailsModal(data);
    } catch (error) {
        console.error('Error loading user details:', error);
        showAlert('Failed to load user details', 'error');
    }
}

/**
 * Show user details in a modal
 */
function showUserDetailsModal(data) {
    const user = data.user;
    const history = data.login_history || [];
    const alerts = data.anomaly_alerts || [];
    const stats = data.statistics || {};
    
    // Create modal HTML
    const modalHTML = `
        <div id="user-details-modal" style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.5); z-index: 1000; display: flex; align-items: center; justify-content: center; overflow-y: auto; padding: 20px;">
            <div style="background: white; border-radius: 12px; max-width: 1200px; width: 100%; max-height: 90vh; overflow-y: auto; padding: 0;">
                <!-- Header -->
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 25px; border-radius: 12px 12px 0 0; position: sticky; top: 0; z-index: 10;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <h2 style="margin: 0; color: white;">👤 User Details: ${user.username}</h2>
                            <p style="margin: 5px 0 0 0; opacity: 0.9;">${user.email}</p>
                        </div>
                        <button onclick="closeUserDetailsModal()" style="background: rgba(255,255,255,0.2); border: none; color: white; font-size: 24px; cursor: pointer; width: 40px; height: 40px; border-radius: 50%; transition: all 0.3s;" onmouseover="this.style.background='rgba(255,255,255,0.3)'" onmouseout="this.style.background='rgba(255,255,255,0.2)'">&times;</button>
                    </div>
                </div>
                
                <div style="padding: 25px;">
                    <!-- User Info -->
                    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-bottom: 30px;">
                        <div style="background: #f3f4f6; padding: 15px; border-radius: 8px;">
                            <div style="color: #6b7280; font-size: 14px;">Full Name</div>
                            <div style="font-size: 18px; font-weight: 600; margin-top: 5px;">${user.full_name || 'N/A'}</div>
                        </div>
                        <div style="background: #f3f4f6; padding: 15px; border-radius: 8px;">
                            <div style="color: #6b7280; font-size: 14px;">Risk Score</div>
                            <div style="font-size: 18px; font-weight: 600; margin-top: 5px;">${(user.risk_score || 0).toFixed(3)}</div>
                        </div>
                        <div style="background: #f3f4f6; padding: 15px; border-radius: 8px;">
                            <div style="color: #6b7280; font-size: 14px;">Status</div>
                            <div style="margin-top: 5px;">${user.is_blocked ? '<span class="badge badge-danger">Blocked</span>' : user.is_active ? '<span class="badge badge-success">Active</span>' : '<span class="badge badge-warning">Inactive</span>'}</div>
                        </div>
                        <div style="background: #f3f4f6; padding: 15px; border-radius: 8px;">
                            <div style="color: #6b7280; font-size: 14px;">Last Login</div>
                            <div style="font-size: 14px; margin-top: 5px;">${formatDate(user.last_login)}</div>
                        </div>
                    </div>
                    
                    <!-- Statistics -->
                    <div style="margin-bottom: 30px;">
                        <h3 style="margin-bottom: 15px;">📊 Login Statistics</h3>
                        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 15px;">
                            <div class="stat-card">
                                <h3>Total Logins</h3>
                                <div class="stat-value">${stats.total_logins || 0}</div>
                            </div>
                            <div class="stat-card">
                                <h3>Successful</h3>
                                <div class="stat-value" style="color: #10b981;">${stats.successful_logins || 0}</div>
                            </div>
                            <div class="stat-card">
                                <h3>Failed</h3>
                                <div class="stat-value" style="color: #ef4444;">${stats.failed_logins || 0}</div>
                            </div>
                            <div class="stat-card">
                                <h3>Anomalous</h3>
                                <div class="stat-value" style="color: #f59e0b;">${stats.anomalous_logins || 0}</div>
                            </div>
                            <div class="stat-card">
                                <h3>Alerts</h3>
                                <div class="stat-value" style="color: #ef4444;">${stats.total_alerts || 0}</div>
                            </div>
                        </div>
                    </div>
                    
                    <!-- Login History -->
                    <div style="margin-bottom: 30px;">
                        <h3 style="margin-bottom: 15px;">🕐 Complete Login History (${history.length} records)</h3>
                        <div style="max-height: 400px; overflow-y: auto; border: 1px solid #e5e7eb; border-radius: 8px;">
                            <table class="table" style="margin: 0;">
                                <thead style="position: sticky; top: 0; background: white; z-index: 5;">
                                    <tr>
                                        <th>Date & Time</th>
                                        <th>Location</th>
                                        <th>Device</th>
                                        <th>IP</th>
                                        <th>Status</th>
                                        <th>Risk</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    ${history.map(login => `
                                        <tr ${login.is_anomalous ? 'style="background-color: #fef3c7;"' : ''}>
                                            <td>${formatDate(login.timestamp)}</td>
                                            <td>${login.country || 'Unknown'}<br><small style="color: #6b7280;">${login.city || ''}</small></td>
                                            <td>${login.device_type || 'Unknown'}<br><small style="color: #6b7280;">${login.browser || ''}</small></td>
                                            <td>${login.ip_address}</td>
                                            <td>${getStatusBadge(login.success)}</td>
                                            <td>${getRiskBadge(login.anomaly_score || 0)}<br><small style="color: #6b7280;">${(login.anomaly_score || 0).toFixed(3)}</small></td>
                                        </tr>
                                    `).join('')}
                                </tbody>
                            </table>
                        </div>
                    </div>
                    
                    <!-- Anomaly Alerts -->
                    ${alerts.length > 0 ? `
                        <div>
                            <h3 style="margin-bottom: 15px;">🚨 Anomaly Alerts (${alerts.length})</h3>
                            <div style="max-height: 300px; overflow-y: auto; border: 1px solid #e5e7eb; border-radius: 8px;">
                                <table class="table" style="margin: 0;">
                                    <thead style="position: sticky; top: 0; background: white;">
                                        <tr>
                                            <th>Timestamp</th>
                                            <th>Type</th>
                                            <th>Severity</th>
                                            <th>Score</th>
                                            <th>Action</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        ${alerts.map(alert => `
                                            <tr>
                                                <td>${formatDate(alert.timestamp)}</td>
                                                <td>${alert.anomaly_type || 'N/A'}</td>
                                                <td>${getSeverityBadge(alert.severity)}</td>
                                                <td>${(alert.anomaly_score || 0).toFixed(3)}</td>
                                                <td>${alert.action_taken || 'N/A'}</td>
                                            </tr>
                                        `).join('')}
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    ` : '<p style="text-align: center; color: #6b7280; padding: 20px;">No anomaly alerts for this user</p>'}
                    
                    <!-- Close Button -->
                    <div style="text-align: center; margin-top: 30px;">
                        <button onclick="closeUserDetailsModal()" class="btn btn-primary btn-lg">Close</button>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    // Add modal to page
    document.body.insertAdjacentHTML('beforeend', modalHTML);
    
    // Prevent body scroll
    document.body.style.overflow = 'hidden';
}

/**
 * Close user details modal
 */
function closeUserDetailsModal() {
    const modal = document.getElementById('user-details-modal');
    if (modal) {
        modal.remove();
        document.body.style.overflow = '';
    }
}

/**
 * Highlight a resolved alert row with animation
 */
function highlightResolvedAlert(alertId, action) {
    // Find all rows in the anomalies table
    const tbody = document.getElementById('anomalies-tbody');
    if (!tbody) return;
    
    const rows = tbody.getElementsByTagName('tr');
    for (let row of rows) {
        const firstCell = row.getElementsByTagName('td')[0];
        if (firstCell && firstCell.textContent == alertId) {
            // Add highlight animation
            const highlightColor = action === 'dismissed' ? '#fef3c7' : '#d1fae5';
            row.style.transition = 'background-color 0.5s ease';
            row.style.backgroundColor = highlightColor;
            
            // Remove highlight after 3 seconds
            setTimeout(() => {
                row.style.backgroundColor = '';
            }, 3000);
            
            // Scroll to the row
            row.scrollIntoView({ behavior: 'smooth', block: 'center' });
            break;
        }
    }
}

/**
 * Show resolution details in a modal
 */
function showResolutionDetails(anomaly) {
    const modalHTML = `
        <div id="resolution-details-modal" style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.5); z-index: 9999; display: flex; align-items: center; justify-content: center;">
            <div style="background: white; border-radius: 12px; padding: 30px; max-width: 600px; width: 90%; box-shadow: 0 10px 40px rgba(0,0,0,0.3);">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
                    <h2 style="margin: 0; color: #10b981;">📋 Resolution Details</h2>
                    <button onclick="closeResolutionModal()" style="background: #ef4444; border: none; color: white; font-size: 24px; cursor: pointer; width: 40px; height: 40px; border-radius: 50%;">&times;</button>
                </div>
                
                <div style="background: #f3f4f6; padding: 20px; border-radius: 8px; margin-bottom: 20px;">
                    <div style="margin-bottom: 15px;">
                        <strong>Alert ID:</strong> #${anomaly.id}
                    </div>
                    <div style="margin-bottom: 15px;">
                        <strong>Anomaly Type:</strong> ${anomaly.anomaly_type || 'N/A'}
                    </div>
                    <div style="margin-bottom: 15px;">
                        <strong>Severity:</strong> ${getSeverityBadge(anomaly.severity)}
                    </div>
                    <div style="margin-bottom: 15px;">
                        <strong>Original Description:</strong><br>
                        <span style="color: #6b7280;">${anomaly.description || 'N/A'}</span>
                    </div>
                </div>
                
                <div style="background: #d1fae5; padding: 20px; border-radius: 8px; border-left: 4px solid #10b981;">
                    <div style="margin-bottom: 15px;">
                        <strong style="color: #10b981;">✓ Resolved By:</strong> ${anomaly.resolved_by || 'system'}
                    </div>
                    <div style="margin-bottom: 15px;">
                        <strong style="color: #10b981;">Resolved At:</strong> ${formatDate(anomaly.resolved_at)}
                    </div>
                    <div>
                        <strong style="color: #10b981;">Resolution Notes:</strong><br>
                        <span style="color: #047857; margin-top: 5px; display: block;">${anomaly.notes || 'No notes provided'}</span>
                    </div>
                </div>
                
                <div style="text-align: center; margin-top: 20px;">
                    <button onclick="closeResolutionModal()" class="btn btn-primary">Close</button>
                </div>
            </div>
        </div>
    `;
    
    document.body.insertAdjacentHTML('beforeend', modalHTML);
}

/**
 * Close resolution details modal
 */
function closeResolutionModal() {
    const modal = document.getElementById('resolution-details-modal');
    if (modal) {
        modal.remove();
    }
}

/**
 * Resolve an anomaly alert
 */
async function resolveAlert(alertId) {
    if (!confirm('Are you sure you want to mark this alert as resolved?')) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/admin/resolve-alert/${alertId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${getAuthToken()}`
            },
            body: JSON.stringify({
                notes: 'Manually resolved by admin'
            })
        });
        
        if (response.ok) {
            const result = await response.json();
            showAlert(`✓ Alert #${alertId} has been resolved successfully!`, 'success');
            await loadAnomalies(); // Reload the anomalies table
            
            // Highlight the resolved row briefly
            setTimeout(() => {
                highlightResolvedAlert(alertId, 'resolved');
            }, 100);
        } else {
            const error = await response.json();
            showAlert(error.error || 'Failed to resolve alert', 'error');
        }
    } catch (error) {
        console.error('Error resolving alert:', error);
        showAlert('Failed to resolve alert', 'error');
    }
}

/**
 * Dismiss an anomaly alert as false positive
 */
async function dismissAlert(alertId) {
    const reason = prompt('Why are you dismissing this alert? (Optional)');
    if (reason === null) {
        return; // User cancelled
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/admin/dismiss-alert/${alertId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${getAuthToken()}`
            },
            body: JSON.stringify({
                notes: reason || 'No reason provided'
            })
        });
        
        if (response.ok) {
            const result = await response.json();
            showAlert(`✗ Alert #${alertId} has been dismissed as false positive!`, 'success');
            await loadAnomalies(); // Reload the anomalies table
            
            // Highlight the dismissed row briefly
            setTimeout(() => {
                highlightResolvedAlert(alertId, 'dismissed');
            }, 100);
        } else {
            const error = await response.json();
            showAlert(error.error || 'Failed to dismiss alert', 'error');
        }
    } catch (error) {
        console.error('Error dismissing alert:', error);
        showAlert('Failed to dismiss alert', 'error');
    }
}

