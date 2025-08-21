// NutriStudent Enhanced JavaScript - Interactive Features

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all features
    initializeAnimations();
    initializeFormValidation();
    initializeInteractiveElements();
    initializeLocalStorage();
    initializeServiceWorker();
    
    // Feather icons
    if (typeof feather !== 'undefined') {
        feather.replace();
    }
});

// Animation Initialization
function initializeAnimations() {
    // Intersection Observer for scroll animations
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.animation = 'fadeIn 0.8s ease-out forwards';
                entry.target.style.opacity = '1';
            }
        });
    }, observerOptions);
    
    // Observe all cards and feature elements
    document.querySelectorAll('.card, .feature-card, .step-card').forEach(el => {
        el.style.opacity = '0';
        observer.observe(el);
    });
    
    // Stagger animations for grid items
    document.querySelectorAll('.row .col-md-4, .row .col-lg-4, .row .col-lg-6').forEach((el, index) => {
        el.style.animationDelay = `${index * 0.1}s`;
    });
}

// Form Validation Enhancement
function initializeFormValidation() {
    // Real-time validation for all forms
    const forms = document.querySelectorAll('form');
    
    forms.forEach(form => {
        const inputs = form.querySelectorAll('input, select, textarea');
        
        inputs.forEach(input => {
            // Add input validation
            input.addEventListener('blur', function() {
                validateField(this);
            });
            
            input.addEventListener('input', function() {
                clearFieldError(this);
                
                // Real-time validation for specific fields
                if (this.type === 'email') {
                    validateEmail(this);
                } else if (this.type === 'password') {
                    validatePassword(this);
                } else if (this.type === 'number') {
                    validateNumber(this);
                }
            });
        });
        
        // Form submission validation
        form.addEventListener('submit', function(e) {
            if (!validateForm(this)) {
                e.preventDefault();
                showFormErrors();
            } else {
                showLoadingState(this);
            }
        });
    });
}

function validateField(field) {
    const value = field.value.trim();
    let isValid = true;
    let errorMessage = '';
    
    // Required field validation
    if (field.hasAttribute('required') && !value) {
        isValid = false;
        errorMessage = 'This field is required';
    }
    
    // Specific field validations
    if (value && field.type === 'email' && !isValidEmail(value)) {
        isValid = false;
        errorMessage = 'Please enter a valid email address';
    }
    
    if (value && field.type === 'password' && value.length < 6) {
        isValid = false;
        errorMessage = 'Password must be at least 6 characters long';
    }
    
    // Show/hide error
    if (!isValid) {
        showFieldError(field, errorMessage);
    } else {
        clearFieldError(field);
    }
    
    return isValid;
}

function validateForm(form) {
    const fields = form.querySelectorAll('input[required], select[required], textarea[required]');
    let isValid = true;
    
    fields.forEach(field => {
        if (!validateField(field)) {
            isValid = false;
        }
    });
    
    return isValid;
}

function showFieldError(field, message) {
    clearFieldError(field);
    
    field.classList.add('is-invalid');
    
    const errorDiv = document.createElement('div');
    errorDiv.className = 'invalid-feedback';
    errorDiv.textContent = message;
    
    field.parentNode.appendChild(errorDiv);
}

function clearFieldError(field) {
    field.classList.remove('is-invalid');
    
    const errorDiv = field.parentNode.querySelector('.invalid-feedback');
    if (errorDiv) {
        errorDiv.remove();
    }
}

function validateEmail(field) {
    const email = field.value.trim();
    if (email && !isValidEmail(email)) {
        showFieldError(field, 'Please enter a valid email address');
        return false;
    }
    return true;
}

function validatePassword(field) {
    const password = field.value;
    const strength = calculatePasswordStrength(password);
    
    // Update strength indicator if exists
    const strengthIndicator = document.getElementById('passwordStrength');
    if (strengthIndicator) {
        updatePasswordStrengthIndicator(strengthIndicator, strength, password);
    }
    
    if (password.length > 0 && password.length < 6) {
        showFieldError(field, 'Password must be at least 6 characters long');
        return false;
    }
    
    return true;
}

function validateNumber(field) {
    const value = parseFloat(field.value);
    const min = parseFloat(field.getAttribute('min'));
    const max = parseFloat(field.getAttribute('max'));
    
    if (!isNaN(min) && value < min) {
        showFieldError(field, `Value must be at least ${min}`);
        return false;
    }
    
    if (!isNaN(max) && value > max) {
        showFieldError(field, `Value must not exceed ${max}`);
        return false;
    }
    
    return true;
}

function isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

function calculatePasswordStrength(password) {
    let strength = 0;
    
    if (password.length >= 6) strength += 1;
    if (password.length >= 8) strength += 1;
    if (/[a-z]/.test(password)) strength += 1;
    if (/[A-Z]/.test(password)) strength += 1;
    if (/[0-9]/.test(password)) strength += 1;
    if (/[^A-Za-z0-9]/.test(password)) strength += 1;
    
    return strength;
}

function updatePasswordStrengthIndicator(indicator, strength, password) {
    const levels = ['Very Weak', 'Weak', 'Fair', 'Good', 'Strong', 'Very Strong'];
    const colors = ['danger', 'danger', 'warning', 'info', 'success', 'success'];
    
    if (password.length === 0) {
        indicator.innerHTML = '';
        return;
    }
    
    const level = Math.min(strength, 5);
    indicator.innerHTML = `
        <div class="progress mb-1" style="height: 4px;">
            <div class="progress-bar bg-${colors[level]}" style="width: ${(level + 1) * 16.66}%"></div>
        </div>
        <small class="text-${colors[level]}">Password strength: ${levels[level]}</small>
    `;
}

function showLoadingState(form) {
    const submitBtn = form.querySelector('button[type="submit"]');
    if (submitBtn) {
        const originalText = submitBtn.innerHTML;
        submitBtn.disabled = true;
        submitBtn.innerHTML = `
            <span class="spinner-border spinner-border-sm me-2"></span>
            Processing...
        `;
        
        // Store original text for potential restoration
        submitBtn.dataset.originalText = originalText;
    }
}

function showFormErrors() {
    // Scroll to first error
    const firstError = document.querySelector('.is-invalid');
    if (firstError) {
        firstError.scrollIntoView({ behavior: 'smooth', block: 'center' });
        firstError.focus();
    }
}

// Interactive Elements
function initializeInteractiveElements() {
    // Tooltip initialization
    initializeTooltips();
    
    // Card hover effects
    initializeCardEffects();
    
    // Search functionality
    initializeSearch();
    
    // Budget calculator
    initializeBudgetCalculator();
    
    // Progress tracking
    initializeProgressTracking();
    
    // Keyboard shortcuts
    initializeKeyboardShortcuts();
}

function initializeTooltips() {
    // Add tooltips to badges and icons
    document.querySelectorAll('[title]').forEach(element => {
        element.addEventListener('mouseenter', function() {
            showTooltip(this, this.getAttribute('title'));
        });
        
        element.addEventListener('mouseleave', function() {
            hideTooltip();
        });
    });
}

function showTooltip(element, text) {
    const tooltip = document.createElement('div');
    tooltip.className = 'custom-tooltip';
    tooltip.textContent = text;
    tooltip.style.cssText = `
        position: absolute;
        background: rgba(0,0,0,0.9);
        color: white;
        padding: 8px 12px;
        border-radius: 6px;
        font-size: 12px;
        z-index: 1000;
        pointer-events: none;
        white-space: nowrap;
        animation: fadeIn 0.2s ease-out;
    `;
    
    document.body.appendChild(tooltip);
    
    const rect = element.getBoundingClientRect();
    tooltip.style.left = `${rect.left + rect.width / 2 - tooltip.offsetWidth / 2}px`;
    tooltip.style.top = `${rect.top - tooltip.offsetHeight - 8}px`;
}

function hideTooltip() {
    const tooltip = document.querySelector('.custom-tooltip');
    if (tooltip) {
        tooltip.remove();
    }
}

function initializeCardEffects() {
    // Add ripple effect to cards
    document.querySelectorAll('.card').forEach(card => {
        card.addEventListener('click', function(e) {
            createRipple(e, this);
        });
    });
}

function createRipple(event, element) {
    const ripple = document.createElement('span');
    const rect = element.getBoundingClientRect();
    const size = Math.max(rect.width, rect.height);
    const x = event.clientX - rect.left - size / 2;
    const y = event.clientY - rect.top - size / 2;
    
    ripple.style.cssText = `
        position: absolute;
        border-radius: 50%;
        background: rgba(255,255,255,0.1);
        transform: scale(0);
        animation: ripple 0.6s linear;
        width: ${size}px;
        height: ${size}px;
        left: ${x}px;
        top: ${y}px;
        pointer-events: none;
    `;
    
    element.style.position = 'relative';
    element.style.overflow = 'hidden';
    element.appendChild(ripple);
    
    setTimeout(() => {
        ripple.remove();
    }, 600);
}

function initializeSearch() {
    // Debounced search functionality
    const searchInputs = document.querySelectorAll('input[type="search"], input[placeholder*="search"], input[placeholder*="Search"]');
    
    searchInputs.forEach(input => {
        let searchTimeout;
        
        input.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            const query = this.value.toLowerCase().trim();
            
            searchTimeout = setTimeout(() => {
                performSearch(query, this);
            }, 300);
        });
    });
}

function performSearch(query, input) {
    // Get search targets based on context
    const container = input.closest('.container, .row, .tab-pane') || document;
    const searchTargets = container.querySelectorAll('[data-search], .recommendation-item, .favorite-item');
    
    let visibleCount = 0;
    
    searchTargets.forEach(target => {
        const searchText = (
            target.dataset.search || 
            target.textContent || 
            target.dataset.title || 
            target.dataset.content || 
            ''
        ).toLowerCase();
        
        const isMatch = !query || searchText.includes(query);
        
        if (isMatch) {
            target.style.display = '';
            target.style.animation = 'fadeIn 0.3s ease-out';
            visibleCount++;
        } else {
            target.style.display = 'none';
        }
    });
    
    // Show/hide no results message
    updateSearchResults(visibleCount, query, container);
}

function updateSearchResults(count, query, container) {
    let noResultsMsg = container.querySelector('.no-search-results');
    
    if (count === 0 && query) {
        if (!noResultsMsg) {
            noResultsMsg = document.createElement('div');
            noResultsMsg.className = 'no-search-results text-center py-4';
            noResultsMsg.innerHTML = `
                <i data-feather="search" class="text-muted mb-2" style="width: 48px; height: 48px;"></i>
                <h5 class="text-muted">No results found</h5>
                <p class="text-muted">Try adjusting your search terms</p>
            `;
            container.appendChild(noResultsMsg);
            feather.replace();
        }
        noResultsMsg.style.display = 'block';
    } else if (noResultsMsg) {
        noResultsMsg.style.display = 'none';
    }
}

function initializeBudgetCalculator() {
    // Enhanced budget calculator
    const budgetInputs = document.querySelectorAll('#weeklyBudget, [data-budget-input]');
    
    budgetInputs.forEach(input => {
        input.addEventListener('input', function() {
            calculateBudgetBreakdown(this);
        });
    });
}

function calculateBudgetBreakdown(input) {
    const budget = parseFloat(input.value) || 0;
    const resultContainer = input.closest('.card-body, .container').querySelector('[id$="Result"], .budget-result');
    
    if (!resultContainer || budget <= 0) {
        if (resultContainer) resultContainer.innerHTML = '';
        return;
    }
    
    const breakdown = {
        daily: Math.floor(budget / 7),
        breakfast: Math.floor(budget * 0.25 / 7),
        lunch: Math.floor(budget * 0.35 / 7),
        dinner: Math.floor(budget * 0.35 / 7),
        snacks: Math.floor(budget * 0.05 / 7)
    };
    
    // Budget recommendations based on amount
    let recommendation = '';
    if (budget < 2000) {
        recommendation = '<small class="text-warning">💡 Focus on staples: rice, beans, eggs, vegetables</small>';
    } else if (budget < 4000) {
        recommendation = '<small class="text-info">💡 Good budget for balanced nutrition with occasional protein</small>';
    } else {
        recommendation = '<small class="text-success">💡 Excellent budget for varied, nutritious meals</small>';
    }
    
    resultContainer.innerHTML = `
        <div class="budget-breakdown animate-fade-in">
            <strong>Daily Budget: KES ${breakdown.daily}</strong><br>
            <div class="row g-2 mt-2">
                <div class="col-6">
                    <small class="text-muted">Breakfast:</small> <strong>KES ${breakdown.breakfast}</strong>
                </div>
                <div class="col-6">
                    <small class="text-muted">Lunch:</small> <strong>KES ${breakdown.lunch}</strong>
                </div>
                <div class="col-6">
                    <small class="text-muted">Dinner:</small> <strong>KES ${breakdown.dinner}</strong>
                </div>
                <div class="col-6">
                    <small class="text-muted">Snacks:</small> <strong>KES ${breakdown.snacks}</strong>
                </div>
            </div>
            <hr class="my-2">
            ${recommendation}
        </div>
    `;
}

function initializeProgressTracking() {
    // Animate progress bars on page load
    const progressBars = document.querySelectorAll('.progress-bar');
    
    setTimeout(() => {
        progressBars.forEach(bar => {
            const width = bar.style.width || bar.getAttribute('style')?.match(/width:\s*(\d+)%/)?.[1];
            if (width) {
                bar.style.width = '0%';
                setTimeout(() => {
                    bar.style.width = width + '%';
                }, 100);
            }
        });
    }, 500);
}

function initializeKeyboardShortcuts() {
    document.addEventListener('keydown', function(e) {
        // Ctrl/Cmd + K for search
        if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
            e.preventDefault();
            const searchInput = document.querySelector('input[type="search"], input[placeholder*="search"]');
            if (searchInput) {
                searchInput.focus();
            }
        }
        
        // Escape to close modals
        if (e.key === 'Escape') {
            const activeModal = document.querySelector('.modal.show');
            if (activeModal) {
                const modal = bootstrap.Modal.getInstance(activeModal);
                if (modal) modal.hide();
            }
        }
    });
}

// Local Storage Management
function initializeLocalStorage() {
    // Save user preferences
    saveUserPreferences();
    loadUserPreferences();
    
    // Save form data temporarily
    initializeFormAutoSave();
}

function saveUserPreferences() {
    // Save theme preference, language, etc.
    const preferences = {
        theme: 'dark',
        language: 'en',
        notifications: true,
        lastVisit: new Date().toISOString()
    };
    
    localStorage.setItem('nutristudent_preferences', JSON.stringify(preferences));
}

function loadUserPreferences() {
    try {
        const preferences = JSON.parse(localStorage.getItem('nutristudent_preferences') || '{}');
        
        // Apply preferences
        if (preferences.theme) {
            document.documentElement.setAttribute('data-bs-theme', preferences.theme);
        }
        
        // Update last visit
        if (preferences.lastVisit) {
            const lastVisit = new Date(preferences.lastVisit);
            const daysSinceVisit = Math.floor((new Date() - lastVisit) / (1000 * 60 * 60 * 24));
            
            if (daysSinceVisit >= 7) {
                showWelcomeBackMessage(daysSinceVisit);
            }
        }
    } catch (error) {
        console.log('Could not load user preferences');
    }
}

function showWelcomeBackMessage(days) {
    // Show welcome back notification
    const notification = document.createElement('div');
    notification.className = 'alert alert-info alert-dismissible fade show position-fixed';
    notification.style.cssText = 'top: 80px; right: 20px; z-index: 1050; max-width: 300px;';
    notification.innerHTML = `
        <i data-feather="smile" class="me-2"></i>
        Welcome back! It's been ${days} days since your last visit.
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(notification);
    feather.replace();
    
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, 10000);
}

function initializeFormAutoSave() {
    const forms = document.querySelectorAll('form[data-autosave]');
    
    forms.forEach(form => {
        const formId = form.id || 'default-form';
        
        // Load saved data
        loadFormData(form, formId);
        
        // Save on input
        form.addEventListener('input', function() {
            debounce(() => saveFormData(form, formId), 1000)();
        });
        
        // Clear on successful submit
        form.addEventListener('submit', function() {
            clearFormData(formId);
        });
    });
}

function saveFormData(form, formId) {
    const formData = new FormData(form);
    const data = Object.fromEntries(formData.entries());
    localStorage.setItem(`form_${formId}`, JSON.stringify(data));
}

function loadFormData(form, formId) {
    try {
        const savedData = JSON.parse(localStorage.getItem(`form_${formId}`) || '{}');
        
        Object.keys(savedData).forEach(name => {
            const field = form.querySelector(`[name="${name}"]`);
            if (field) {
                field.value = savedData[name];
            }
        });
    } catch (error) {
        console.log('Could not load form data');
    }
}

function clearFormData(formId) {
    localStorage.removeItem(`form_${formId}`);
}

// Service Worker for Offline Support
function initializeServiceWorker() {
    if ('serviceWorker' in navigator) {
        window.addEventListener('load', function() {
            navigator.serviceWorker.register('/sw.js')
                .then(registration => {
                    console.log('SW registered: ', registration);
                })
                .catch(registrationError => {
                    console.log('SW registration failed: ', registrationError);
                });
        });
    }
}

// Utility Functions
function debounce(func, wait) {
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

function throttle(func, delay) {
    let timeoutId;
    let lastExecTime = 0;
    return function (...args) {
        const currentTime = Date.now();
        
        if (currentTime - lastExecTime > delay) {
            func.apply(this, args);
            lastExecTime = currentTime;
        } else {
            clearTimeout(timeoutId);
            timeoutId = setTimeout(() => {
                func.apply(this, args);
                lastExecTime = Date.now();
            }, delay - (currentTime - lastExecTime));
        }
    };
}

function formatCurrency(amount, currency = 'KES') {
    return new Intl.NumberFormat('en-KE', {
        style: 'currency',
        currency: 'KES',
        minimumFractionDigits: 0,
        maximumFractionDigits: 0
    }).format(amount);
}

// Export functions for use in other scripts
window.NutriStudentApp = {
    formatCurrency,
    calculateBudgetBreakdown,
    showTooltip,
    hideTooltip,
    createRipple,
    debounce,
    throttle
};

// Add custom CSS for animations
const animationCSS = `
@keyframes ripple {
    to {
        transform: scale(4);
        opacity: 0;
    }
}

.budget-breakdown {
    animation: fadeIn 0.5s ease-out;
}

.custom-tooltip {
    transition: opacity 0.2s ease-out;
}
`;

const styleSheet = document.createElement('style');
styleSheet.textContent = animationCSS;
document.head.appendChild(styleSheet);
