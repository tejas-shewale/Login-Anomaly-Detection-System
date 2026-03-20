// Login Page JavaScript

console.log('Login.js loaded');

document.addEventListener('DOMContentLoaded', () => {
    console.log('DOM Content Loaded - Login Page');
    
    // Redirect if already logged in
    try {
        if (isAuthenticated()) {
            window.location.href = 'dashboard.html';
            return;
        }
    } catch (error) {
        console.error('Auth check error:', error);
    }
    
    const loginForm = document.getElementById('login-form');
    const otpForm = document.getElementById('otp-form');
    const loginBtn = document.getElementById('login-btn');
    
    console.log('Login form element:', loginForm);
    
    // Handle login button click
    if (loginBtn) {
        loginBtn.addEventListener('click', async (e) => {
            // CRITICAL: Prevent any default behavior
            e.preventDefault();
            e.stopPropagation();
            
            console.log('Login button clicked - default prevented');
            
            try {
                const username = document.getElementById('username').value;
                const password = document.getElementById('password').value;
                
                console.log('Attempting login for:', username);
                
                // Disable button and show loading
                loginBtn.disabled = true;
                loginBtn.textContent = 'Logging in...';
                
                console.log('Fetching API.LOGIN:', API.LOGIN);
                
                const response = await fetch(API.LOGIN, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ username, password })
                });
                
                console.log('Response received:', response.status);
                
                const data = await response.json();
                
                console.log('Response data:', data);
                
                if (response.ok) {
                    console.log('Response OK, checking requires_otp:', data.requires_otp);
                    if (data.requires_otp) {
                        console.log('Calling showOTPSection...');
                        // Show OTP section
                        showOTPSection(data, username);
                        console.log('showOTPSection completed');
                    } else {
                        console.log('Calling handleSuccessfulLogin...');
                        // Login successful without OTP
                        handleSuccessfulLogin(data);
                    }
                } else {
                    console.log('Response not OK, showing error');
                    // Login failed
                    showAlert(data.error || 'Login failed', 'error');
                    loginBtn.disabled = false;
                    loginBtn.textContent = 'Login';
                }
            } catch (error) {
                console.error('Login error:', error);
                showAlert('Network error. Please check if the backend server is running.', 'error');
                loginBtn.disabled = false;
                loginBtn.textContent = 'Login';
            }
        });
    }
    
    // Handle OTP form submission
    if (otpForm) {
        otpForm.addEventListener('submit', async (e) => {
            // CRITICAL: Prevent default form submission first
            e.preventDefault();
            e.stopPropagation();
            
            try {
                const username = localStorage.getItem('temp_username');
                const otpCode = document.getElementById('otp-code').value;
            
                const response = await fetch(API.VERIFY_OTP, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ username, otp_code: otpCode })
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    // OTP verified successfully
                    localStorage.removeItem('temp_username');
                    handleSuccessfulLogin(data);
                } else {
                    showAlert(data.error || 'Invalid OTP', 'error');
                }
            } catch (error) {
                console.error('OTP verification error:', error);
                showAlert('Network error. Please try again.', 'error');
            }
        });
    }
});

/**
 * Show OTP verification section
 */
function showOTPSection(data, username) {
    try {
        console.log('showOTPSection START');
        
        // Hide login form
        const loginForm = document.getElementById('login-form');
        console.log('Login form to hide:', loginForm);
        if (loginForm) {
            loginForm.classList.add('hidden');
        }
        
        // Show OTP section
        const otpSection = document.getElementById('otp-section');
        console.log('OTP section to show:', otpSection);
        if (otpSection) {
            otpSection.classList.remove('hidden');
        }
        
        // Store username temporarily
        localStorage.setItem('temp_username', username);
        
        // Display OTP (in production, this would be sent via email/SMS)
        if (data.otp_code) {
            const otpDisplay = document.getElementById('otp-display');
            console.log('OTP display element:', otpDisplay);
            if (otpDisplay) {
                otpDisplay.textContent = data.otp_code;
            }
        }
        
        // Display risk information
        const riskLevel = data.risk_level || 'medium';
        const anomalyScore = data.anomaly_score || 0.5;
        
        // Update risk bar
        const riskBarFill = document.getElementById('risk-bar-fill');
        const riskLevelText = document.getElementById('risk-level-text');
        const anomalyScoreText = document.getElementById('anomaly-score');
        
        console.log('Risk UI elements:', { riskBarFill, riskLevelText, anomalyScoreText });
        
        if (riskBarFill) {
            riskBarFill.style.width = `${anomalyScore * 100}%`;
            
            // Set color based on risk level
            riskBarFill.className = 'risk-bar-fill';
            if (riskLevel === 'high') {
                riskBarFill.classList.add('risk-high');
            } else if (riskLevel === 'medium') {
                riskBarFill.classList.add('risk-medium');
            } else {
                riskBarFill.classList.add('risk-low');
            }
        }
        
        if (riskLevelText) {
            if (riskLevel === 'high') {
                riskLevelText.className = 'badge badge-danger';
                riskLevelText.textContent = 'High Risk';
            } else if (riskLevel === 'medium') {
                riskLevelText.className = 'badge badge-warning';
                riskLevelText.textContent = 'Medium Risk';
            } else {
                riskLevelText.className = 'badge badge-success';
                riskLevelText.textContent = 'Low Risk';
            }
        }
        
        if (anomalyScoreText) {
            anomalyScoreText.textContent = anomalyScore.toFixed(3);
        }
        
        // Show alert message
        showAlert(
            `Anomaly detected! Risk level: ${riskLevel.toUpperCase()}. ${data.message}`,
            'warning'
        );
        
        console.log('showOTPSection END - success');
    } catch (error) {
        console.error('Error in showOTPSection:', error);
        throw error;
    }
}

/**
 * Handle successful login
 */
function handleSuccessfulLogin(data) {
    // Save authentication data
    saveAuthData(data.token, data.user);
    
    // Show success message
    showAlert('Login successful! Redirecting...', 'success');
    
    // Show anomaly detection results if available
    if (data.anomaly_score !== undefined) {
        console.log('Login Anomaly Detection Results:');
        console.log('Risk Level:', data.risk_level);
        console.log('Anomaly Score:', data.anomaly_score);
        if (data.model_scores) {
            console.log('Model Scores:', data.model_scores);
        }
    }
    
    // Redirect based on user role
    setTimeout(() => {
        if (data.user && data.user.username === 'admin') {
            window.location.href = 'admin.html';
        } else {
            window.location.href = 'dashboard.html';
        }
    }, 1500);
}
