/* Simplex Mixture Design - Interactive JavaScript */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all interactive elements
    initializeCompositionInputs();
    initializeLiveValidation();
});

/**
 * Initialize composition input fields with auto-validation
 */
function initializeCompositionInputs() {
    const inputs = document.querySelectorAll('.experiment-input');
    
    inputs.forEach(input => {
        input.addEventListener('blur', function() {
            validateCompositionRow(this.closest('tr'));
        });
        
        input.addEventListener('input', function() {
            // Real-time sum calculation on input
            const row = this.closest('tr');
            if (row) {
                updateRowValidation(row);
            }
        });
    });
}

/**
 * Validate a single composition row
 */
function validateCompositionRow(row) {
    if (!row) return;
    
    const comp1Input = row.querySelector('input[name*="comp1"]');
    const comp2Input = row.querySelector('input[name*="comp2"]');
    const comp3Input = row.querySelector('input[name*="comp3"]');
    
    if (!comp1Input || !comp2Input || !comp3Input) return;
    
    const comp1 = parseFloat(comp1Input.value) || 0;
    const comp2 = parseFloat(comp2Input.value) || 0;
    const comp3 = parseFloat(comp3Input.value) || 0;
    const sum = comp1 + comp2 + comp3;
    
    // Only validate if there are actual values
    if (comp1 > 0 || comp2 > 0 || comp3 > 0) {
        if (Math.abs(sum - 100) < 0.1) {
            row.classList.remove('table-danger');
            row.classList.add('table-success');
            showRowMessage(row, `✓ Sum: ${sum.toFixed(2)}%`, 'success');
        } else {
            row.classList.remove('table-success');
            row.classList.add('table-danger');
            showRowMessage(row, `✗ Sum: ${sum.toFixed(2)}% (must be 100%)`, 'danger');
        }
    }
}

/**
 * Update row validation in real-time
 */
function updateRowValidation(row) {
    if (!row) return;
    
    const comp1Input = row.querySelector('input[name*="comp1"]');
    const comp2Input = row.querySelector('input[name*="comp2"]');
    const comp3Input = row.querySelector('input[name*="comp3"]');
    
    const comp1 = parseFloat(comp1Input.value) || 0;
    const comp2 = parseFloat(comp2Input.value) || 0;
    const comp3 = parseFloat(comp3Input.value) || 0;
    const sum = comp1 + comp2 + comp3;
    
    // Visual feedback
    if (comp1 > 0 || comp2 > 0 || comp3 > 0) {
        if (Math.abs(sum - 100) < 1) {
            row.style.backgroundColor = '#d4edda';
        } else if (Math.abs(sum - 100) < 5) {
            row.style.backgroundColor = '#fff3cd';
        } else {
            row.style.backgroundColor = '#f8d7da';
        }
    }
}

/**
 * Show validation message for a row
 */
function showRowMessage(row, message, type) {
    let msgSpan = row.querySelector('.row-message');
    if (!msgSpan) {
        msgSpan = document.createElement('small');
        msgSpan.className = 'row-message d-block';
        row.appendChild(msgSpan);
    }
    
    msgSpan.textContent = message;
    msgSpan.className = `row-message d-block text-${type}`;
}

/**
 * Initialize live validation
 */
function initializeLiveValidation() {
    const form = document.getElementById('results-form');
    if (!form) return;
    
    form.addEventListener('submit', function(e) {
        const inputs = form.querySelectorAll('.experiment-input');
        let isValid = true;
        
        inputs.forEach(input => {
            const row = input.closest('tr');
            if (row) {
                validateCompositionRow(row);
                if (row.classList.contains('table-danger')) {
                    isValid = false;
                }
            }
        });
        
        if (!isValid) {
            e.preventDefault();
            alert('Please fix composition errors before saving.');
        }
    });
}

/**
 * Format number with 2 decimal places
 */
function formatNumber(num) {
    return parseFloat(num).toFixed(2);
}

/**
 * Generate Plotly ternary plot update on data change
 */
function updatePlot() {
    // This would be called when data changes to regenerate the plot
    // For now, page reload is sufficient
}

/* Export functions for inline event handlers */
window.validateCompositionRow = validateCompositionRow;
window.updatePlot = updatePlot;
