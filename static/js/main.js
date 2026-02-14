// Main JavaScript file for Face Recognition Attendance System

// Utility functions
const Utils = {
    // Show toast notification
    showToast: function(message, type = 'info') {
        // Create toast element
        const toast = document.createElement('div');
        toast.className = `fixed top-4 right-4 p-4 rounded-md shadow-lg z-50 max-w-md ${
            type === 'success' ? 'bg-green-100 text-green-800 border border-green-300' :
            type === 'error' ? 'bg-red-100 text-red-800 border border-red-300' :
            type === 'warning' ? 'bg-yellow-100 text-yellow-800 border border-yellow-300' :
            'bg-blue-100 text-blue-800 border border-blue-300'
        }`;
        toast.textContent = message;
        
        document.body.appendChild(toast);
        
        // Remove toast after 5 seconds
        setTimeout(() => {
            toast.remove();
        }, 5000);
    },
    
    // Format date as YYYY-MM-DD
    formatDate: function(date) {
        const d = new Date(date);
        let month = '' + (d.getMonth() + 1);
        let day = '' + d.getDate();
        const year = d.getFullYear();
        
        if (month.length < 2) month = '0' + month;
        if (day.length < 2) day = '0' + day;
        
        return [year, month, day].join('-');
    },
    
    // Format time as HH:MM:SS
    formatTime: function(date) {
        const d = new Date(date);
        let hours = '' + d.getHours();
        let minutes = '' + d.getMinutes();
        let seconds = '' + d.getSeconds();
        
        if (hours.length < 2) hours = '0' + hours;
        if (minutes.length < 2) minutes = '0' + minutes;
        if (seconds.length < 2) seconds = '0' + seconds;
        
        return hours + ':' + minutes + ':' + seconds;
    },
    
    // Debounce function to limit API calls
    debounce: function(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }
};

// Auth utility functions
const AuthUtils = {
    // Check if user is authenticated
    isAuthenticated: function() {
        const token = localStorage.getItem('access_token');
        return token !== null && token !== undefined && token !== '';
    },
    
    // Get auth token
    getToken: function() {
        return localStorage.getItem('access_token');
    },
    
    // Set auth token
    setToken: function(token) {
        localStorage.setItem('access_token', token);
    },
    
    // Clear auth token
    clearToken: function() {
        localStorage.removeItem('access_token');
    },
    
    // Set auth header for axios
    setAuthHeader: function() {
        const token = this.getToken();
        if (token) {
            axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
        } else {
            delete axios.defaults.headers.common['Authorization'];
        }
    }
};

// Initialize auth header if token exists
if (AuthUtils.isAuthenticated()) {
    AuthUtils.setAuthHeader();
}

// Global error handler for axios
axios.interceptors.response.use(
    response => response,
    error => {
        if (error.response && error.response.status === 401) {
            // Unauthorized - redirect to login
            AuthUtils.clearToken();
            window.location.href = '/login';
        }
        return Promise.reject(error);
    }
);

// Page-specific scripts
document.addEventListener('DOMContentLoaded', function() {
    // Add any page-specific initialization here
    
    // Example: Add loading states to buttons
    const buttons = document.querySelectorAll('button[type="submit"]');
    buttons.forEach(button => {
        button.addEventListener('click', function() {
            const originalText = this.textContent;
            this.innerHTML = '<span class="loading mr-2"></span> Processing...';
            this.disabled = true;
            
            // Reset button after form submission
            setTimeout(() => {
                this.textContent = originalText;
                this.disabled = false;
            }, 3000);
        });
    });
});

// Export utilities if using modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { Utils, AuthUtils };
}