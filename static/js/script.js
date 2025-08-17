// JavaScript for Phishing URL Detector

document.addEventListener('DOMContentLoaded', function() {
    // Initialize components
    initializeExampleUrls();
    initializeFormValidation();
    initializeLoadingStates();
    initializeAnimations();
    
    console.log('Phishing URL Detector initialized');
});

// Handle example URL buttons
function initializeExampleUrls() {
    const exampleButtons = document.querySelectorAll('.example-url');
    const urlInput = document.getElementById('url');
    
    exampleButtons.forEach(button => {
        button.addEventListener('click', function() {
            const exampleUrl = this.getAttribute('data-url');
            if (urlInput) {
                urlInput.value = exampleUrl;
                urlInput.focus();
                
                // Add visual feedback
                this.classList.add('btn-primary');
                this.classList.remove('btn-outline-secondary');
                
                // Reset other buttons
                exampleButtons.forEach(btn => {
                    if (btn !== this) {
                        btn.classList.remove('btn-primary');
                        btn.classList.add('btn-outline-secondary');
                    }
                });
                
                // Reset after 2 seconds
                setTimeout(() => {
                    this.classList.remove('btn-primary');
                    this.classList.add('btn-outline-secondary');
                }, 2000);
            }
        });
    });
}

// Form validation and enhancement
function initializeFormValidation() {
    const urlForm = document.getElementById('urlForm');
    const urlInput = document.getElementById('url');
    
    if (urlForm && urlInput) {
        // Real-time validation
        urlInput.addEventListener('input', function() {
            const url = this.value.trim();
            validateUrl(url, this);
        });
        
        // Form submission handling
        urlForm.addEventListener('submit', function(e) {
            const url = urlInput.value.trim();
            
            if (!url) {
                e.preventDefault();
                showError(urlInput, 'Please enter a URL');
                return false;
            }
            
            if (!isValidUrl(url)) {
                e.preventDefault();
                showError(urlInput, 'Please enter a valid URL');
                return false;
            }
            
            // Show loading state
            showLoadingState();
        });
    }
}

// URL validation function
function validateUrl(url, input) {
    const feedback = input.parentNode.parentNode.querySelector('.invalid-feedback') || 
                    createFeedbackElement(input.parentNode.parentNode);
    
    if (!url) {
        input.classList.remove('is-valid', 'is-invalid');
        feedback.style.display = 'none';
        return;
    }
    
    if (isValidUrl(url)) {
        input.classList.remove('is-invalid');
        input.classList.add('is-valid');
        feedback.style.display = 'none';
    } else {
        input.classList.remove('is-valid');
        input.classList.add('is-invalid');
        feedback.textContent = 'Please enter a valid URL';
        feedback.style.display = 'block';
    }
}

// Check if URL is valid
function isValidUrl(string) {
    try {
        // Add protocol if missing
        if (!string.startsWith('http://') && !string.startsWith('https://')) {
            string = 'http://' + string;
        }
        
        const url = new URL(string);
        return url.protocol === 'http:' || url.protocol === 'https:';
    } catch (_) {
        return false;
    }
}

// Create feedback element for validation
function createFeedbackElement(parent) {
    const feedback = document.createElement('div');
    feedback.className = 'invalid-feedback';
    feedback.style.display = 'none';
    parent.appendChild(feedback);
    return feedback;
}

// Show error message
function showError(input, message) {
    input.classList.add('is-invalid');
    const feedback = input.parentNode.parentNode.querySelector('.invalid-feedback') || 
                    createFeedbackElement(input.parentNode.parentNode);
    feedback.textContent = message;
    feedback.style.display = 'block';
    
    // Focus on the input
    input.focus();
}

// Loading states
function initializeLoadingStates() {
    const forms = document.querySelectorAll('form');
    
    forms.forEach(form => {
        form.addEventListener('submit', function() {
            const submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn) {
                const originalText = submitBtn.innerHTML;
                submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Analyzing...';
                submitBtn.disabled = true;
                
                // Re-enable after timeout (fallback)
                setTimeout(() => {
                    submitBtn.innerHTML = originalText;
                    submitBtn.disabled = false;
                }, 10000);
            }
        });
    });
}

// Show loading state
function showLoadingState() {
    const analyzeBtn = document.getElementById('analyzeBtn');
    const urlForm = document.getElementById('urlForm');
    
    if (analyzeBtn) {
        analyzeBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Analyzing URL...';
        analyzeBtn.disabled = true;
    }
    
    if (urlForm) {
        urlForm.classList.add('loading');
    }
}

// Initialize animations
function initializeAnimations() {
    // Intersection Observer for animations
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in-up');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);
    
    // Observe elements for animation
    const animateElements = document.querySelectorAll('.stat-card, .card, .alert');
    animateElements.forEach(el => {
        observer.observe(el);
    });
}

console.log('Phishing URL Detector JavaScript loaded successfully');
