/**
 * NutriStudent - Client-side JavaScript
 * Enhances user experience with interactive features
 */

document.addEventListener('DOMContentLoaded', function() {
    
    // Initialize tooltips if Bootstrap tooltips are used
    initializeTooltips();
    
    // Initialize form enhancements
    initializeFormEnhancements();
    
    // Initialize recommendation interactions
    initializeRecommendationFeatures();
    
    // Initialize meal plan interactions
    initializeMealPlanFeatures();
    
    // Initialize loading states
    initializeLoadingStates();
    
    // Initialize animations
    initializeAnimations();
});

/**
 * Initialize Bootstrap tooltips
 */
function initializeTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

/**
 * Form enhancements and validation
 */
function initializeFormEnhancements() {
    
    // Profile form BMI calculation
    const heightInput = document.getElementById('height');
    const weightInput = document.getElementById('weight');
    
    if (heightInput && weightInput) {
        function calculateBMI() {
            const height = parseFloat(heightInput.value);
            const weight = parseFloat(weightInput.value);
            
            if (height && weight && height > 0) {
                const bmi = weight / Math.pow(height / 100, 2);
                const bmiDisplay = document.getElementById('bmi-display');
                
                if (!bmiDisplay) {
                    const bmiDiv = document.createElement('div');
                    bmiDiv.id = 'bmi-display';
                    bmiDiv.className = 'alert alert-info mt-2';
                    bmiDiv.innerHTML = `<small><strong>BMI:</strong> ${bmi.toFixed(1)} ${getBMICategory(bmi)}</small>`;
                    weightInput.parentNode.appendChild(bmiDiv);
                } else {
                    bmiDisplay.innerHTML = `<small><strong>BMI:</strong> ${bmi.toFixed(1)} ${getBMICategory(bmi)}</small>`;
                }
            }
        }
        
        heightInput.addEventListener('input', calculateBMI);
        weightInput.addEventListener('input', calculateBMI);
        
        // Calculate on page load if values exist
        calculateBMI();
    }
    
    // Form submission loading states
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn && !submitBtn.disabled) {
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<i data-feather="loader" class="me-2 spin"></i>Processing...';
                
                // Re-enable after 10 seconds as failsafe
                setTimeout(() => {
                    submitBtn.disabled = false;
                    submitBtn.innerHTML = submitBtn.dataset.originalText || 'Submit';
                }, 10000);
            }
        });
    });
    
    // Character count for textareas
    const textareas = document.querySelectorAll('textarea');
    textareas.forEach(textarea => {
        const maxLength = textarea.getAttribute('maxlength');
        if (maxLength) {
            addCharacterCounter(textarea, parseInt(maxLength));
        }
    });
}

/**
 * Get BMI category for display
 */
function getBMICategory(bmi) {
    if (bmi < 18.5) return '(Underweight)';
    if (bmi < 25) return '(Normal weight)';
    if (bmi < 30) return '(Overweight)';
    return '(Obese)';
}

/**
 * Add character counter to textarea
 */
function addCharacterCounter(textarea, maxLength) {
    const counter = document.createElement('div');
    counter.className = 'form-text text-end';
    counter.innerHTML = `<small>${textarea.value.length}/${maxLength} characters</small>`;
    textarea.parentNode.appendChild(counter);
    
    textarea.addEventListener('input', function() {
        const remaining = maxLength - this.value.length;
        counter.innerHTML = `<small>${this.value.length}/${maxLength} characters</small>`;
        
        if (remaining < 50) {
            counter.classList.add('text-warning');
        } else {
            counter.classList.remove('text-warning');
        }
        
        if (remaining < 0) {
            counter.classList.add('text-danger');
            counter.classList.remove('text-warning');
        } else {
            counter.classList.remove('text-danger');
        }
    });
}

/**
 * Recommendation-specific features
 */
function initializeRecommendationFeatures() {
    
    // Expand/collapse for long recommendations
    const recommendations = document.querySelectorAll('.card-text');
    recommendations.forEach(rec => {
        const content = rec.textContent.trim();
        if (content.length > 300) {
            const shortContent = content.substring(0, 300) + '...';
            rec.dataset.fullContent = content;
            rec.dataset.shortContent = shortContent;
            rec.innerHTML = shortContent;
            
            const expandBtn = document.createElement('button');
            expandBtn.className = 'btn btn-link btn-sm p-0 mt-1 text-decoration-none';
            expandBtn.innerHTML = '<small>Read more</small>';
            expandBtn.addEventListener('click', function() {
                if (rec.innerHTML === shortContent) {
                    rec.innerHTML = content;
                    this.innerHTML = '<small>Read less</small>';
                } else {
                    rec.innerHTML = shortContent;
                    this.innerHTML = '<small>Read more</small>';
                }
            });
            
            rec.parentNode.appendChild(expandBtn);
        }
    });
    
    // Favorite button animations
    const favoriteButtons = document.querySelectorAll('form[action*="toggle-favorite"] button');
    favoriteButtons.forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            
            const form = this.closest('form');
            const heartIcon = this.querySelector('[data-feather="heart"]');
            
            // Add loading state
            this.disabled = true;
            this.innerHTML = '<i data-feather="loader" class="spin" style="width: 16px; height: 16px;"></i>';
            
            // Submit form via fetch to avoid page reload
            fetch(form.action, {
                method: 'POST',
                body: new FormData(form),
                headers: {
                    'X-Requested-With': 'XMLHttpRequest'
                }
            })
            .then(response => {
                if (response.ok) {
                    // Toggle heart appearance
                    if (heartIcon && heartIcon.classList.contains('text-success')) {
                        this.innerHTML = '<i data-feather="heart" style="width: 16px; height: 16px;" class="me-1"></i>Save';
                        this.classList.remove('btn-outline-danger');
                        this.classList.add('btn-outline-primary');
                    } else {
                        this.innerHTML = '<i data-feather="heart" style="width: 16px; height: 16px;" class="me-1 text-success"></i>Saved';
                        this.classList.remove('btn-outline-primary');
                        this.classList.add('btn-outline-success');
                    }
                    
                    // Re-initialize feather icons
                    feather.replace();
                    
                    // Show toast notification
                    showToast('Favorite updated successfully!', 'success');
                } else {
                    throw new Error('Network response was not ok');
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showToast('Error updating favorite. Please try again.', 'danger');
                
                // Reset button
                this.innerHTML = '<i data-feather="heart" style="width: 16px; height: 16px;" class="me-1"></i>Save';
            })
            .finally(() => {
                this.disabled = false;
                feather.replace();
            });
        });
    });
}

/**
 * Meal plan specific features
 */
function initializeMealPlanFeatures() {
    
    // Collapsible meal details
    const mealCards = document.querySelectorAll('.card-body');
    mealCards.forEach(card => {
        const mealDetails = card.querySelectorAll('.border-start');
        mealDetails.forEach(detail => {
            detail.addEventListener('click', function() {
                this.classList.toggle('expanded');
                
                const instructions = this.querySelector('.instructions');
                if (instructions) {
                    instructions.style.display = instructions.style.display === 'none' ? 'block' : 'none';
                }
            });
        });
    });
    
    // Meal plan generation progress
    const generatePlanForm = document.querySelector('form[action*="generate-meal-plan"]');
    if (generatePlanForm) {
        generatePlanForm.addEventListener('submit', function(e) {
            const modal = document.getElementById('generatePlanModal');
            const submitBtn = this.querySelector('button[type="submit"]');
            
            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<i data-feather="loader" class="me-2 spin"></i>Generating Plan...';
                
                // Show progress message
                const progressDiv = document.createElement('div');
                progressDiv.className = 'alert alert-info mt-3';
                progressDiv.innerHTML = '<i data-feather="info" class="me-2"></i>This may take a moment while our AI creates your personalized meal plan...';
                this.appendChild(progressDiv);
            }
        });
    }
}

/**
 * Initialize loading states for async operations
 */
function initializeLoadingStates() {
    
    // Add loading overlay utility
    window.showLoadingOverlay = function(message = 'Loading...') {
        const overlay = document.createElement('div');
        overlay.id = 'loading-overlay';
        overlay.className = 'position-fixed top-0 start-0 w-100 h-100 d-flex align-items-center justify-content-center';
        overlay.style.backgroundColor = 'rgba(0, 0, 0, 0.5)';
        overlay.style.zIndex = '9999';
        overlay.innerHTML = `
            <div class="card">
                <div class="card-body text-center p-4">
                    <i data-feather="loader" class="spin text-primary mb-3" style="width: 48px; height: 48px;"></i>
                    <p class="mb-0">${message}</p>
                </div>
            </div>
        `;
        
        document.body.appendChild(overlay);
        feather.replace();
    };
    
    window.hideLoadingOverlay = function() {
        const overlay = document.getElementById('loading-overlay');
        if (overlay) {
            overlay.remove();
        }
    };
}

/**
 * Initialize subtle animations
 */
function initializeAnimations() {
    
    // Fade in cards on scroll
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);
    
    // Observe cards for animation
    const cards = document.querySelectorAll('.card');
    cards.forEach(card => {
        observer.observe(card);
    });
    
    // Add hover effects to interactive elements
    const interactiveElements = document.querySelectorAll('.btn, .card, .nav-link');
    interactiveElements.forEach(element => {
        element.addEventListener('mouseenter', function() {
            if (!this.disabled) {
                this.style.transition = 'transform 0.2s ease-in-out';
            }
        });
    });
}

/**
 * Show toast notification
 */
function showToast(message, type = 'info', duration = 3000) {
    // Create toast container if it doesn't exist
    let toastContainer = document.getElementById('toast-container');
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.id = 'toast-container';
        toastContainer.className = 'position-fixed top-0 end-0 p-3';
        toastContainer.style.zIndex = '9999';
        document.body.appendChild(toastContainer);
    }
    
    // Create toast
    const toast = document.createElement('div');
    toast.className = `toast align-items-center text-white bg-${type} border-0`;
    toast.setAttribute('role', 'alert');
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">
                <i data-feather="${type === 'success' ? 'check-circle' : type === 'danger' ? 'alert-circle' : 'info'}" class="me-2"></i>
                ${message}
            </div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    
    toastContainer.appendChild(toast);
    feather.replace();
    
    // Show toast
    const bsToast = new bootstrap.Toast(toast, { delay: duration });
    bsToast.show();
    
    // Remove toast element after it's hidden
    toast.addEventListener('hidden.bs.toast', function() {
        this.remove();
    });
}

/**
 * Utility function to format dates
 */
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}

/**
 * Utility function to truncate text
 */
function truncateText(text, maxLength) {
    if (text.length <= maxLength) return text;
    return text.substring(0, maxLength) + '...';
}

/**
 * Add CSS for animations
 */
const style = document.createElement('style');
style.textContent = `
    .spin {
        animation: spin 1s linear infinite;
    }
    
    @keyframes spin {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }
    
    .fade-in {
        animation: fadeInUp 0.6s ease-out forwards;
    }
    
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .card.expanded {
        transform: scale(1.02);
        z-index: 10;
    }
    
    .recommendation-item {
        transition: all 0.3s ease-in-out;
    }
    
    .recommendation-item:hover {
        transform: translateY(-2px);
    }
`;

document.head.appendChild(style);

// Export functions for use in other scripts if needed
window.NutriStudent = {
    showToast,
    showLoadingOverlay,
    hideLoadingOverlay,
    formatDate,
    truncateText
};
