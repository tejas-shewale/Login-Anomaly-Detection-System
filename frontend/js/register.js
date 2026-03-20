// Register Page JavaScript

document.addEventListener('DOMContentLoaded', () => {
    // Redirect if already logged in
    if (isAuthenticated()) {
        window.location.href = 'dashboard.html';
        return;
    }
    
    const registerForm = document.getElementById('register-form');
    const registerBtn = document.getElementById('register-btn');
    
    registerForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const fullName = document.getElementById('full-name').value;
        const username = document.getElementById('username').value;
        const email = document.getElementById('email').value;
        const password = document.getElementById('password').value;
        const confirmPassword = document.getElementById('confirm-password').value;
        
        // Validation
        if (password !== confirmPassword) {
            showAlert('Passwords do not match', 'error');
            return;
        }
        
        if (password.length < 6) {
            showAlert('Password must be at least 6 characters long', 'error');
            return;
        }
        
        // Disable button and show loading
        registerBtn.disabled = true;
        registerBtn.textContent = 'Creating account...';
        toggleLoading(true);
        
        try {
            const response = await fetch(API.REGISTER, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    username,
                    email,
                    password,
                    full_name: fullName
                })
            });
            
            const data = await response.json();
            
            toggleLoading(false);
            
            if (response.ok) {
                // Registration successful
                showAlert('Account created successfully! Redirecting to login...', 'success');
                
                // Redirect to login page after 2 seconds
                setTimeout(() => {
                    window.location.href = 'login.html';
                }, 2000);
            } else {
                // Registration failed
                showAlert(data.error || 'Registration failed', 'error');
                registerBtn.disabled = false;
                registerBtn.textContent = 'Create Account';
            }
        } catch (error) {
            console.error('Registration error:', error);
            showAlert('Network error. Please check if the backend server is running.', 'error');
            toggleLoading(false);
            registerBtn.disabled = false;
            registerBtn.textContent = 'Create Account';
        }
    });
});
