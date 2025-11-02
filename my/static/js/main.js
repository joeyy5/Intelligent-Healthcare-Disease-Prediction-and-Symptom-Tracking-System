// Main JavaScript for HealthCare AI Application

document.addEventListener('DOMContentLoaded', function() {
    // Initialize the application
    initializeApp();
});

function initializeApp() {
    // Set up event listeners
    setupEventListeners();
    
    // Initialize severity slider
    initializeSeveritySlider();
    
    // Add smooth scrolling for anchor links
    setupSmoothScrolling();

    // Load symptom options for autocomplete
    loadSymptomOptions();
}

function setupEventListeners() {
    // Symptom form submission
    const symptomForm = document.getElementById('symptomForm');
    if (symptomForm) {
        symptomForm.addEventListener('submit', handleSymptomSubmission);
    }
    
    // Severity slider updates
    const severitySlider = document.getElementById('severity');
    if (severitySlider) {
        severitySlider.addEventListener('input', updateSeverityDisplay);
    }

    // Symptom chip input
    const symptomInput = document.getElementById('symptomInput');
    if (symptomInput) {
        symptomInput.addEventListener('keydown', handleSymptomInputKeydown);
        symptomInput.addEventListener('change', handleSymptomInputChange);
    }
}

function initializeSeveritySlider() {
    const severitySlider = document.getElementById('severity');
    const severityValue = document.getElementById('severityValue');
    
    if (severitySlider && severityValue) {
        updateSeverityDisplay();
    }
}

function updateSeverityDisplay() {
    const severitySlider = document.getElementById('severity');
    const severityValue = document.getElementById('severityValue');
    
    if (severitySlider && severityValue) {
        const value = severitySlider.value;
        severityValue.textContent = value;
        
        // Update badge color based on severity
        severityValue.className = 'badge';
        if (value >= 8) {
            severityValue.classList.add('bg-danger');
        } else if (value >= 5) {
            severityValue.classList.add('bg-warning');
        } else {
            severityValue.classList.add('bg-success');
        }
    }
}

function setupSmoothScrolling() {
    // Smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

async function handleSymptomSubmission(event) {
    event.preventDefault();
    
    // Get form data
    const formData = {
        symptoms: collectSelectedSymptomsText(),
        severity: parseInt(document.getElementById('severity').value),
        userName: document.getElementById('userName').value.trim(),
        userLocation: document.getElementById('userLocation').value.trim()
    };
    
    // Validate input
    if (!formData.symptoms) {
        showAlert('Please enter your symptoms.', 'warning');
        return;
    }
    
    // Show loading spinner
    showLoading(true);
    
    try {
        // Process symptoms
        const symptomsArray = formData.symptoms
            .split(',')
            .map(s => s.trim())
            .filter(Boolean)
            .map(s => s.toLowerCase());
        
        // Prepare request data
        const requestData = {
            symptoms: symptomsArray,
            severity: formData.severity,
            user_id: formData.userName || 'anonymous',
            location: formData.userLocation || 'New York, NY'
        };
        
        // Make API call
        const response = await fetch('/api/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(requestData)
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const result = await response.json();

        // Persist userId for dashboard auto-load
        if (formData.userName) {
            try { localStorage.setItem('hc_user_id', formData.userName); } catch (e) {}
        }

        // Display results
        displayResults(result);
        
        // Hide loading spinner
        showLoading(false);
        
        // Scroll to results
        document.getElementById('results-section').scrollIntoView({ behavior: 'smooth' });

        // Optional: auto-redirect to dashboard after short delay so charts update
        setTimeout(() => {
            try { window.location.href = '/dashboard'; } catch (e) {}
        }, 1200);
        
    } catch (error) {
        console.error('Error:', error);
        showAlert('An error occurred while analyzing your symptoms. Please try again.', 'danger');
        showLoading(false);
    }
}

// --- Symptom dropdown helpers ---
let symptomOptionsCache = [];

async function loadSymptomOptions() {
    try {
        const res = await fetch('/api/symptom-options');
        if (!res.ok) return;
        const data = await res.json();
        symptomOptionsCache = data.symptoms || [];
        populateDatalist('symptomOptions', symptomOptionsCache);
    } catch (e) {
        // ignore
    }
}

function populateDatalist(datalistId, options) {
    const dl = document.getElementById(datalistId);
    if (!dl) return;
    dl.innerHTML = options.map(o => `<option value="${o}"></option>`).join('');
}

function handleSymptomInputKeydown(e) {
    if (e.key === 'Enter' || e.key === ',') {
        e.preventDefault();
        const value = e.target.value.trim();
        if (value) addSymptomChip(value);
        e.target.value = '';
    }
}

function handleSymptomInputChange(e) {
    const value = e.target.value.trim();
    if (value) {
        addSymptomChip(value);
        e.target.value = '';
    }
}

function addSymptomChip(label) {
    const container = document.getElementById('selectedSymptoms');
    if (!container) return;
    const existing = Array.from(container.querySelectorAll('[data-label]')).map(x => x.getAttribute('data-label').toLowerCase());
    if (existing.includes(label.toLowerCase())) return;
    const chip = document.createElement('span');
    chip.className = 'chip shadow-soft';
    chip.style.cursor = 'pointer';
    chip.style.userSelect = 'none';
    chip.setAttribute('data-label', label);
    chip.innerHTML = `${label} <span class="chip-remove"><i class="ms-1 fas fa-times"></i></span>`;
    chip.addEventListener('click', () => chip.remove());
    container.appendChild(chip);
    syncSymptomsTextarea();
}

function collectSelectedSymptomsText() {
    const container = document.getElementById('selectedSymptoms');
    const manual = document.getElementById('symptoms').value.trim();
    const chips = container ? Array.from(container.querySelectorAll('[data-label]')).map(x => x.getAttribute('data-label')) : [];
    const parts = [
        ...chips,
        ...manual.split(',').map(s => s.trim()).filter(Boolean)
    ];
    // de-duplicate preserve order
    const seen = new Set();
    const unique = parts.filter(p => (p = p.trim()) && !seen.has(p.toLowerCase()) && seen.add(p.toLowerCase()));
    return unique.join(', ');
}

function syncSymptomsTextarea() {
    const textarea = document.getElementById('symptoms');
    if (!textarea) return;
    textarea.value = collectSelectedSymptomsText();
}

function displayResults(result) {
    const resultsSection = document.getElementById('results-section');
    const predictionResults = document.getElementById('prediction-results');
    const recommendations = document.getElementById('recommendations');
    const hospitalInfo = document.getElementById('hospital-info');
    
    // Show results section
    resultsSection.style.display = 'block';
    resultsSection.classList.add('fade-in');
    
    // Display prediction results
    displayPredictionResults(result.prediction, predictionResults);
    
    // Display recommendations
    displayRecommendations(result.recommendations, recommendations);
    
    // Display hospital information if available
    if (result.hospital_info && result.hospital_info.length > 0) {
        displayHospitalInfo(result.hospital_info, hospitalInfo);
    } else {
        hospitalInfo.innerHTML = '';
    }

    // Show dashboard preview card
    try {
        const previewCard = document.getElementById('dashboard-preview-card');
        if (previewCard) {
            previewCard.style.display = 'block';
            renderDashboardPreview(result.prediction);
            renderSeverityChartInline(result.prediction);
        }
    } catch (e) {}
}

function displayPredictionResults(prediction, container) {
    const confidencePercentage = Math.round(prediction.confidence * 100);
    const severityClass = prediction.severity >= 8 ? 'danger' : 
                         prediction.severity >= 5 ? 'warning' : 'success';
    
    const top = (prediction.top_predictions || []).slice(0, 3);
    const topList = top.map((t, i) => {
        const pct = Math.round((t.confidence || 0) * 100);
        const desc = t.description || '';
        return `
            <div class="mb-3 p-2 border rounded">
                <div class="d-flex align-items-center mb-1">
                    <div class="me-3" style="width:28px;height:28px;border-radius:50%;background:#eef2f7;display:flex;align-items:center;justify-content:center;font-weight:700;">${i+1}</div>
                    <div class="flex-grow-1">
                        <div class="d-flex justify-content-between">
                            <strong>${t.disease}</strong>
                            <small class="text-muted">${pct}%</small>
                        </div>
                        <div class="progress" style="height: 8px;">
                            <div class="progress-bar bg-${severityClass}" style="width: ${pct}%"></div>
                        </div>
                    </div>
                </div>
                <div class="small text-muted">${desc}</div>
            </div>`;
    }).join('');

    container.innerHTML = `
        <div class="prediction-result">
            <div class="row g-4">
                <div class="col-md-7">
                    <h4 class="mb-3">
                        <i class="fas fa-diagnoses me-2"></i>
                        Most Likely: ${prediction.disease}
                    </h4>
                    <p class="mb-2"><strong>What is it?</strong> ${prediction.description}</p>
                    <div class="mt-3">
                        <h6 class="mb-2">Top matches</h6>
                        ${topList}
                    </div>
                </div>
                <div class="col-md-5">
                    <div class="severity-indicator text-center">
                        <h6>Severity Level</h6>
                        <div class="severity-badge severity-${severityClass} fs-4">
                            ${prediction.severity}/10
                        </div>
                    </div>
                </div>
            </div>
        </div>`;
}

// Dashboard preview under results
async function renderDashboardPreview(prediction) {
    const container = document.getElementById('dashboard-preview');
    if (!container) return;
    const userId = (document.getElementById('userName')?.value || 'anonymous').trim();
    try { localStorage.setItem('hc_user_id', userId); } catch (e) {}
    // Small cards showing quick stats
    const cards = [
        {
            title: 'Predicted Condition',
            value: prediction.disease,
            icon: 'fas fa-diagnoses',
        },
        {
            title: 'Confidence',
            value: `${Math.round((prediction.confidence||0)*100)}%`,
            icon: 'fas fa-percentage',
        },
        {
            title: 'Severity',
            value: `${prediction.severity}/10`,
            icon: 'fas fa-thermometer-half',
        },
    ];
    container.innerHTML = cards.map(c => `
        <div class="col-md-4">
            <div class="card shadow-soft">
                <div class="card-body">
                    <div class="d-flex align-items-center gap-3">
                        <i class="${c.icon} text-primary"></i>
                        <div>
                            <div class="small text-muted">${c.title}</div>
                            <div class="fw-bold">${c.value}</div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    `).join('');
}

// Inline severity visualization (mini bar chart)
function renderSeverityChartInline(prediction) {
    const parent = document.getElementById('dashboard-preview');
    if (!parent) return;
    const sev = prediction.severity || 0;
    const sevClass = sev >= 8 ? 'bg-danger' : (sev >= 5 ? 'bg-warning' : 'bg-success');
    const chart = document.createElement('div');
    chart.className = 'col-12';
    chart.innerHTML = `
        <div class="card shadow-soft">
            <div class="card-body">
                <div class="d-flex justify-content-between align-items-center mb-2">
                    <div class="small text-muted">Severity trend (today)</div>
                    <div class="small">${sev}/10</div>
                </div>
                <div class="progress" style="height:10px;">
                    <div class="progress-bar ${sevClass}" style="width:${(sev/10)*100}%"></div>
                </div>
            </div>
        </div>`;
    parent.appendChild(chart);
}

function displayRecommendations(recommendations, container) {
    let html = '<h5 class="mb-3"><i class="fas fa-lightbulb me-2"></i>Personalized Recommendations</h5>';
    
    // Diet recommendations
    if (recommendations.diet && recommendations.diet.length > 0) {
        html += `
            <div class="recommendation-section">
                <h6><i class="fas fa-utensils me-2"></i>Diet & Nutrition</h6>
                <ul class="recommendation-list">
                    ${recommendations.diet.map(rec => `<li>${rec}</li>`).join('')}
                </ul>
            </div>
        `;
    }
    
    // Exercise recommendations
    if (recommendations.exercise && recommendations.exercise.length > 0) {
        html += `
            <div class="recommendation-section">
                <h6><i class="fas fa-dumbbell me-2"></i>Exercise & Physical Activity</h6>
                <ul class="recommendation-list">
                    ${recommendations.exercise.map(rec => `<li>${rec}</li>`).join('')}
                </ul>
            </div>
        `;
    }
    
    // Meditation recommendations
    if (recommendations.meditation && recommendations.meditation.length > 0) {
        html += `
            <div class="recommendation-section">
                <h6><i class="fas fa-om me-2"></i>Meditation & Mental Health</h6>
                <ul class="recommendation-list">
                    ${recommendations.meditation.map(rec => `<li>${rec}</li>`).join('')}
                </ul>
            </div>
        `;
    }
    
    // Lifestyle recommendations
    if (recommendations.lifestyle && recommendations.lifestyle.length > 0) {
        html += `
            <div class="recommendation-section">
                <h6><i class="fas fa-heart me-2"></i>Lifestyle & General Health</h6>
                <ul class="recommendation-list">
                    ${recommendations.lifestyle.map(rec => `<li>${rec}</li>`).join('')}
                </ul>
            </div>
        `;
    }
    
    // Emergency recommendations
    if (recommendations.emergency && recommendations.emergency.length > 0) {
        html += `
            <div class="recommendation-section" style="background: #fff5f5; border-left: 4px solid #dc3545;">
                <h6 style="color: #dc3545;"><i class="fas fa-exclamation-triangle me-2"></i>Emergency Actions</h6>
                <ul class="recommendation-list">
                    ${recommendations.emergency.map(rec => `<li style="color: #dc3545;">${rec}</li>`).join('')}
                </ul>
            </div>
        `;
    }
    
    // Urgent recommendations
    if (recommendations.urgent && recommendations.urgent.length > 0) {
        html += `
            <div class="recommendation-section" style="background: #fffbf0; border-left: 4px solid #ffc107;">
                <h6 style="color: #ffc107;"><i class="fas fa-clock me-2"></i>Urgent Actions</h6>
                <ul class="recommendation-list">
                    ${recommendations.urgent.map(rec => `<li style="color: #856404;">${rec}</li>`).join('')}
                </ul>
            </div>
        `;
    }
    
    container.innerHTML = html;
}

function displayHospitalInfo(hospitals, container) {
    let html = `
        <div class="mt-4">
            <h5 class="mb-3">
                <i class="fas fa-hospital me-2"></i>Nearest Emergency Services
            </h5>
            <div class="alert alert-warning">
                <i class="fas fa-exclamation-triangle me-2"></i>
                <strong>High severity detected!</strong> Consider seeking immediate medical attention.
            </div>
    `;
    
    hospitals.forEach((hospital, index) => {
        html += `
            <div class="hospital-card">
                <div class="row align-items-center">
                    <div class="col-md-8">
                        <h6><i class="fas fa-hospital me-2"></i>${hospital.name}</h6>
                        <p class="mb-1"><i class="fas fa-map-marker-alt me-2"></i>${hospital.address}</p>
                        <p class="mb-1"><i class="fas fa-phone me-2"></i>${hospital.phone}</p>
                        <p class="mb-0"><i class="fas fa-star me-2"></i>Rating: ${hospital.rating}/5</p>
                    </div>
                    <div class="col-md-4 text-md-end">
                        <a href="https://maps.google.com/?q=${encodeURIComponent(hospital.address)}" 
                           target="_blank" class="btn btn-light">
                            <i class="fas fa-directions me-2"></i>Get Directions
                        </a>
                    </div>
                </div>
            </div>
        `;
    });
    
    html += '</div>';
    container.innerHTML = html;
}

function showLoading(show) {
    const loading = document.getElementById('loading');
    const resultsSection = document.getElementById('results-section');
    
    if (show) {
        loading.style.display = 'block';
        resultsSection.style.display = 'none';
    } else {
        loading.style.display = 'none';
    }
}

function showAlert(message, type = 'info') {
    // Create alert element
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // Insert at the top of the main container
    const container = document.querySelector('.container');
    if (container) {
        container.insertBefore(alertDiv, container.firstChild);
        
        // Auto-dismiss after 5 seconds
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, 5000);
    }
}

// Utility functions
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
}

function formatTime(dateString) {
    const date = new Date(dateString);
    return date.toLocaleTimeString('en-US', {
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Export functions for global access
window.HealthCareAI = {
    showAlert,
    formatDate,
    formatTime
};
