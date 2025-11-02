// Dashboard JavaScript for HealthCare AI Application

let currentUserId = null;
let symptomHistory = [];

document.addEventListener('DOMContentLoaded', function() {
    // If we have a stored user id from prediction flow, prefill and auto-load
    try {
        const stored = localStorage.getItem('hc_user_id');
        if (stored) {
            const input = document.getElementById('setupUserId');
            if (input) input.value = stored;
        }
    } catch (e) {}
    initializeDashboard();
});

function initializeDashboard() {
    setupEventListeners();
    initializeSeveritySlider();
    loadSymptomOptionsDashboard();
}

async function loadLatestPrediction() {
    if (!currentUserId) return;
    try {
        const res = await fetch(`/api/predictions/latest/${currentUserId}`);
        if (!res.ok) return;
        const data = await res.json();
        const latest = data.latest;
        const block = document.getElementById('latestPredictionBlock');
        const dateEl = document.getElementById('latestPredDate');
        if (!block) return;
        if (!latest) {
            block.innerHTML = '<div class="text-muted">No recent analysis found. Run a prediction to see it here.</div>';
            if (dateEl) dateEl.textContent = '';
            return;
        }
        const pct = Math.round((latest.confidence || 0) * 100);
        const sev = latest.severity || 0;
        const sevClass = sev >= 8 ? 'danger' : (sev >= 5 ? 'warning' : 'success');
        const symptoms = (latest.symptoms || []).join(', ');
        block.innerHTML = `
            <div class="row g-3 align-items-center">
                <div class="col-md-8">
                    <h5 class="mb-1">${latest.disease}</h5>
                    <p class="mb-2 small text-muted">${latest.description || ''}</p>
                    <div class="d-flex align-items-center gap-2 mb-2">
                        <small class="text-muted">Confidence</small>
                        <div class="progress flex-grow-1" style="height:8px;">
                            <div class="progress-bar bg-${sevClass}" style="width:${pct}%"></div>
                        </div>
                        <small class="text-muted">${pct}%</small>
                    </div>
                    <div class="small"><strong>Symptoms:</strong> ${symptoms}</div>
                </div>
                <div class="col-md-4 text-md-end">
                    <div class="severity-badge severity-${sevClass}">${sev}/10</div>
                </div>
            </div>`;
        if (dateEl && latest.date) {
            dateEl.textContent = new Date(latest.date).toLocaleString();
        }
    } catch (e) {
        // ignore on UI
    }
}

function setupEventListeners() {
    // User setup form
    const userSetupForm = document.getElementById('userSetupForm');
    if (userSetupForm) {
        userSetupForm.addEventListener('submit', handleUserSetup);
    }
    
    // Log severity slider
    const logSeveritySlider = document.getElementById('logSeverity');
    if (logSeveritySlider) {
        logSeveritySlider.addEventListener('input', updateLogSeverityDisplay);
    }

    const logSymptomInput = document.getElementById('logSymptomInput');
    if (logSymptomInput) {
        logSymptomInput.addEventListener('keydown', handleLogSymptomKeydown);
        logSymptomInput.addEventListener('change', handleLogSymptomChange);
    }
}

function initializeSeveritySlider() {
    updateLogSeverityDisplay();
}

function updateLogSeverityDisplay() {
    const severitySlider = document.getElementById('logSeverity');
    const severityValue = document.getElementById('logSeverityValue');
    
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

async function handleUserSetup(event) {
    event.preventDefault();
    
    const userId = document.getElementById('setupUserId').value.trim();
    
    if (!userId) {
        showAlert('Please enter a user ID.', 'warning');
        return;
    }
    
    currentUserId = userId;
    
    // Hide setup form and show dashboard
    document.getElementById('user-setup').style.display = 'none';
    document.getElementById('dashboard-content').style.display = 'block';
    
    // Load user data
    await loadUserData();
    await loadLatestPrediction();
}

async function loadUserData() {
    try {
        const response = await fetch(`/api/symptoms/${currentUserId}`);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        symptomHistory = data.history || [];
        
        // Update dashboard
        updateDashboardStats();
        updateCharts();
        updateRecentLogs();
        
    } catch (error) {
        console.error('Error loading user data:', error);
        showAlert('Error loading your health data. Please try again.', 'danger');
    }
}

function updateDashboardStats() {
    const totalLogs = symptomHistory.length;
    const avgSeverity = totalLogs > 0 ? 
        (symptomHistory.reduce((sum, log) => sum + log.severity, 0) / totalLogs).toFixed(1) : 0;
    const highSeverityDays = symptomHistory.filter(log => log.severity >= 7).length;
    const daysTracked = new Set(symptomHistory.map(log => log.date)).size;
    
    document.getElementById('totalLogs').textContent = totalLogs;
    document.getElementById('avgSeverity').textContent = avgSeverity;
    document.getElementById('highSeverityDays').textContent = highSeverityDays;
    document.getElementById('daysTracked').textContent = daysTracked;
}

function updateCharts() {
    updateSeverityChart();
    updateSymptomChart();
}

function updateSeverityChart() {
    if (symptomHistory.length === 0) {
        document.getElementById('severityChart').innerHTML = 
            '<div class="text-center py-4"><p class="text-muted">No data available for chart</p></div>';
        return;
    }
    
    // Sort by date
    const sortedHistory = [...symptomHistory].sort((a, b) => new Date(a.date) - new Date(b.date));
    
    const dates = sortedHistory.map(log => new Date(log.date).toLocaleDateString());
    const severities = sortedHistory.map(log => log.severity);
    
    const trace = {
        x: dates,
        y: severities,
        type: 'scatter',
        mode: 'lines+markers',
        name: 'Severity Level',
        line: {
            color: '#0d6efd',
            width: 3
        },
        marker: {
            color: '#0d6efd',
            size: 8
        }
    };
    
    const layout = {
        title: {
            text: 'Symptom Severity Over Time',
            font: { size: 16 }
        },
        xaxis: {
            title: 'Date',
            tickangle: -45
        },
        yaxis: {
            title: 'Severity Level (0-10)',
            range: [0, 10]
        },
        margin: { t: 50, r: 50, b: 50, l: 50 },
        showlegend: false
    };
    
    const config = {
        responsive: true,
        displayModeBar: false
    };
    
    Plotly.newPlot('severityChart', [trace], layout, config);
}

function updateSymptomChart() {
    if (symptomHistory.length === 0) {
        document.getElementById('symptomChart').innerHTML = 
            '<div class="text-center py-4"><p class="text-muted">No data available for chart</p></div>';
        return;
    }
    
    // Count symptom frequencies
    const symptomCounts = {};
    symptomHistory.forEach(log => {
        log.symptoms.forEach(symptom => {
            symptomCounts[symptom] = (symptomCounts[symptom] || 0) + 1;
        });
    });
    
    // Get top 10 symptoms
    const sortedSymptoms = Object.entries(symptomCounts)
        .sort(([,a], [,b]) => b - a)
        .slice(0, 10);
    
    if (sortedSymptoms.length === 0) {
        document.getElementById('symptomChart').innerHTML = 
            '<div class="text-center py-4"><p class="text-muted">No symptoms logged</p></div>';
        return;
    }
    
    const labels = sortedSymptoms.map(([symptom]) => symptom);
    const values = sortedSymptoms.map(([, count]) => count);
    
    const trace = {
        labels: labels,
        values: values,
        type: 'pie',
        textinfo: 'label+percent',
        textposition: 'outside',
        marker: {
            colors: [
                '#0d6efd', '#198754', '#ffc107', '#dc3545', '#6f42c1',
                '#fd7e14', '#20c997', '#e83e8c', '#6c757d', '#17a2b8'
            ]
        }
    };
    
    const layout = {
        title: {
            text: 'Most Common Symptoms',
            font: { size: 16 }
        },
        margin: { t: 50, r: 50, b: 50, l: 50 },
        showlegend: false
    };
    
    const config = {
        responsive: true,
        displayModeBar: false
    };
    
    Plotly.newPlot('symptomChart', [trace], layout, config);
}

function updateRecentLogs() {
    const container = document.getElementById('recentLogs');
    
    if (symptomHistory.length === 0) {
        container.innerHTML = `
            <div class="text-center py-4">
                <i class="fas fa-clipboard-list fa-3x text-muted mb-3"></i>
                <p class="text-muted">No symptom logs found. Start tracking your health today!</p>
            </div>
        `;
        return;
    }
    
    // Sort by date (most recent first)
    const sortedHistory = [...symptomHistory].sort((a, b) => new Date(b.date) - new Date(a.date));
    
    let html = '';
    sortedHistory.slice(0, 10).forEach(log => {
        const severityClass = log.severity >= 7 ? 'high-severity' : 
                             log.severity >= 4 ? 'medium-severity' : 'low-severity';
        
        const severityBadgeClass = log.severity >= 7 ? 'severity-high' : 
                                  log.severity >= 4 ? 'severity-medium' : 'severity-low';
        
        html += `
            <div class="log-entry ${severityClass}">
                <div class="row align-items-center">
                    <div class="col-md-3">
                        <strong>${formatDate(log.date)}</strong>
                    </div>
                    <div class="col-md-4">
                        <span class="severity-badge ${severityBadgeClass}">
                            Severity: ${log.severity}/10
                        </span>
                    </div>
                    <div class="col-md-5">
                        <small class="text-muted">
                            ${log.symptoms.join(', ')}
                        </small>
                    </div>
                </div>
                ${log.notes ? `<div class="mt-2"><small><em>${log.notes}</em></small></div>` : ''}
            </div>
        `;
    });
    
    container.innerHTML = html;
}

async function submitSymptomLog() {
    const symptoms = collectSelectedLogSymptomsText();
    const severity = parseInt(document.getElementById('logSeverity').value);
    const notes = document.getElementById('logNotes').value.trim();
    
    if (!symptoms) {
        showAlert('Please enter your symptoms.', 'warning');
        return;
    }
    
    if (!currentUserId) {
        showAlert('Please set up your user profile first.', 'warning');
        return;
    }
    
    try {
        const symptomsArray = symptoms.split(',').map(s => s.trim()).filter(Boolean);
        
        const response = await fetch('/api/symptoms', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                user_id: currentUserId,
                symptoms: symptomsArray,
                severity: severity,
                notes: notes
            })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        // Close modal
        const modal = bootstrap.Modal.getInstance(document.getElementById('logSymptomModal'));
        modal.hide();
        
        // Clear form
        document.getElementById('logSymptomForm').reset();
        updateLogSeverityDisplay();
        
        // Reload data
        await loadUserData();
        
        showAlert('Symptom log saved successfully!', 'success');
        
    } catch (error) {
        console.error('Error saving symptom log:', error);
        showAlert('Error saving your symptom log. Please try again.', 'danger');
    }
}

// --- Dropdown helpers ---
async function loadSymptomOptionsDashboard() {
    try {
        const res = await fetch('/api/symptom-options');
        if (!res.ok) return;
        const data = await res.json();
        populateDatalistDashboard('symptomOptionsDashboard', data.symptoms || []);
    } catch (e) {
        // ignore
    }
}

function populateDatalistDashboard(datalistId, options) {
    const dl = document.getElementById(datalistId);
    if (!dl) return;
    dl.innerHTML = options.map(o => `<option value="${o}"></option>`).join('');
}

function handleLogSymptomKeydown(e) {
    if (e.key === 'Enter' || e.key === ',') {
        e.preventDefault();
        const value = e.target.value.trim();
        if (value) addLogSymptomChip(value);
        e.target.value = '';
    }
}

function handleLogSymptomChange(e) {
    const value = e.target.value.trim();
    if (value) {
        addLogSymptomChip(value);
        e.target.value = '';
    }
}

function addLogSymptomChip(label) {
    const container = document.getElementById('selectedLogSymptoms');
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
    syncLogSymptomsTextarea();
}

function collectSelectedLogSymptomsText() {
    const container = document.getElementById('selectedLogSymptoms');
    const manual = document.getElementById('logSymptoms').value.trim();
    const chips = container ? Array.from(container.querySelectorAll('[data-label]')).map(x => x.getAttribute('data-label')) : [];
    const parts = [
        ...chips,
        ...manual.split(',').map(s => s.trim()).filter(Boolean)
    ];
    const seen = new Set();
    const unique = parts.filter(p => (p = p.trim()) && !seen.has(p.toLowerCase()) && seen.add(p.toLowerCase()));
    return unique.join(', ');
}

function syncLogSymptomsTextarea() {
    const textarea = document.getElementById('logSymptoms');
    if (!textarea) return;
    textarea.value = collectSelectedLogSymptomsText();
}

async function exportData() {
    if (!currentUserId) {
        showAlert('Please set up your user profile first.', 'warning');
        return;
    }
    
    try {
        const response = await fetch(`/api/symptoms/export/${currentUserId}`);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Create and download CSV file
        const blob = new Blob([data.csv_data], { type: 'text/csv' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `health-data-${currentUserId}-${new Date().toISOString().split('T')[0]}.csv`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(url);
        
        showAlert('Data exported successfully!', 'success');
        
    } catch (error) {
        console.error('Error exporting data:', error);
        showAlert('Error exporting your data. Please try again.', 'danger');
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

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
}

// Make functions globally available
window.submitSymptomLog = submitSymptomLog;
window.exportData = exportData;
