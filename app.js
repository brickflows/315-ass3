// ===== Main Application Logic =====

// Global variables
let calculator = null;
let pvDiagram = null;
let tsDiagram = null;
let currentProcessType = '';
let currentFluidType = '';

// Process parameter configurations
const processConfigs = {
    'constant-volume': {
        name: 'Constant Volume (Isochoric)',
        description: 'Volume remains constant. No boundary work. W = 0, Q = ΔU. Mass is calculated from V, P₁, and T₁.',
        parameters: [
            { id: 'P1', label: 'Initial Pressure P₁ (MPa)', type: 'number', required: true },
            { id: 'T1', label: 'Initial Temperature T₁ (°C)', type: 'number', required: true },
            { id: 'P2', label: 'Final Pressure P₂ (MPa)', type: 'number', required: true },
            { id: 'V', label: 'Volume V (m³)', type: 'number', required: true }
        ]
    },
    'constant-pressure': {
        name: 'Constant Pressure (Isobaric)',
        description: 'Pressure remains constant. W = PΔV = mR(T₂-T₁), Q = ΔH',
        parameters: [
            { id: 'P', label: 'Pressure P (MPa)', type: 'number', required: true },
            { id: 'T1', label: 'Initial Temperature T₁ (°C)', type: 'number', required: true },
            { id: 'm', label: 'Mass m (kg)', type: 'number', required: true },
            { id: 'volumeRatio', label: 'Volume Ratio (V₂/V₁)', type: 'number', required: true },
            { id: 'x1', label: 'Initial Quality x₁ (for steam, 0-1)', type: 'number', required: false }
        ]
    },
    'polytropic': {
        name: 'Polytropic Process',
        description: 'PVⁿ = constant. General process with index n. W = mR(T₂-T₁)/(1-n)',
        parameters: [
            { id: 'P1', label: 'Initial Pressure P₁ (MPa)', type: 'number', required: true },
            { id: 'T1', label: 'Initial Temperature T₁ (°C)', type: 'number', required: true },
            { id: 'P2', label: 'Final Pressure P₂ (MPa)', type: 'number', required: true },
            { id: 'n', label: 'Polytropic Index n', type: 'number', required: true },
            { id: 'm', label: 'Mass m (kg)', type: 'number', required: true },
            { id: 'x1', label: 'Initial Quality x₁ (for steam, 0-1)', type: 'number', required: false }
        ]
    },
    'adiabatic': {
        name: 'Adiabatic/Isentropic',
        description: 'No heat transfer. Q = 0, s₂ = s₁. For ideal gas: PVᵞ = constant',
        parameters: [
            { id: 'P1', label: 'Initial Pressure P₁ (MPa)', type: 'number', required: true },
            { id: 'T1', label: 'Initial Temperature T₁ (°C)', type: 'number', required: true },
            { id: 'P2', label: 'Final Pressure P₂ (MPa)', type: 'number', required: true },
            { id: 'm', label: 'Mass m (kg)', type: 'number', required: true },
            { id: 'x1', label: 'Initial Quality x₁ (for steam, 0-1)', type: 'number', required: false }
        ]
    },
    'isothermal': {
        name: 'Isothermal Process',
        description: 'Temperature remains constant. ΔU = 0 for ideal gas, Q = W',
        parameters: [
            { id: 'T', label: 'Temperature T (°C)', type: 'number', required: true },
            { id: 'P1', label: 'Initial Pressure P₁ (MPa)', type: 'number', required: true },
            { id: 'v2', label: 'Final Specific Volume v₂ (m³/kg)', type: 'number', required: true },
            { id: 'm', label: 'Mass m (kg)', type: 'number', required: true }
        ]
    }
};

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    // Initialize diagram renderers
    pvDiagram = new PVDiagram('pv-diagram');
    tsDiagram = new TSDiagram('ts-diagram');

    // Event listeners
    document.getElementById('process-type').addEventListener('change', handleProcessChange);
    document.getElementById('fluid-type').addEventListener('change', handleFluidChange);
    document.getElementById('calculate-btn').addEventListener('click', handleCalculate);
    document.getElementById('reset-btn').addEventListener('click', handleReset);
});

/**
 * Handle process type change
 */
function handleProcessChange(e) {
    currentProcessType = e.target.value;

    if (!currentProcessType) {
        document.getElementById('parameters-container').innerHTML = '<p class="placeholder-text">Select a process type to begin</p>';
        document.getElementById('process-description').classList.remove('active');
        updateCalculateButton();
        return;
    }

    const config = processConfigs[currentProcessType];

    // Show process description
    const descElement = document.getElementById('process-description');
    descElement.innerHTML = `<strong>${config.name}:</strong> ${config.description}`;
    descElement.classList.add('active');

    // Generate parameter inputs
    generateParameterInputs(config.parameters);

    updateCalculateButton();
}

/**
 * Handle fluid type change
 */
function handleFluidChange(e) {
    currentFluidType = e.target.value;
    updateCalculateButton();
}

/**
 * Generate dynamic parameter inputs
 */
function generateParameterInputs(parameters) {
    const container = document.getElementById('parameters-container');
    container.innerHTML = '';

    const grid = document.createElement('div');
    grid.className = 'parameters-grid';

    parameters.forEach(param => {
        const inputGroup = document.createElement('div');
        inputGroup.className = 'input-group';

        const label = document.createElement('label');
        label.htmlFor = param.id;
        label.textContent = param.label + (param.required ? ' *' : '');

        const input = document.createElement('input');
        input.type = param.type;
        input.id = param.id;
        input.className = 'text-input';
        input.placeholder = param.required ? 'Required' : 'Optional';
        input.step = 'any';

        input.addEventListener('input', () => {
            updateCalculateButton();
            checkMissingParameters();
        });

        inputGroup.appendChild(label);
        inputGroup.appendChild(input);
        grid.appendChild(inputGroup);
    });

    container.appendChild(grid);
}

/**
 * Update calculate button state
 */
function updateCalculateButton() {
    const btn = document.getElementById('calculate-btn');
    const hasProcess = currentProcessType !== '';
    const hasFluid = currentFluidType !== '';

    btn.disabled = !(hasProcess && hasFluid);
}

/**
 * Check for missing parameters and show hints
 */
function checkMissingParameters() {
    if (!currentProcessType) return;

    const config = processConfigs[currentProcessType];
    const requiredParams = config.parameters.filter(p => p.required);
    const missing = [];

    requiredParams.forEach(param => {
        const input = document.getElementById(param.id);
        if (!input || !input.value || input.value.trim() === '') {
            missing.push(param.label);
        }
    });

    const alert = document.getElementById('missing-params-alert');
    const text = document.getElementById('missing-params-text');

    if (missing.length > 0) {
        text.textContent = `Please provide: ${missing.join(', ')}`;
        alert.style.display = 'flex';
    } else {
        alert.style.display = 'none';
    }
}

/**
 * Handle calculation
 */
function handleCalculate() {
    if (!currentProcessType || !currentFluidType) return;

    // Collect parameters
    const config = processConfigs[currentProcessType];
    const params = {};
    let hasAllRequired = true;

    config.parameters.forEach(param => {
        const input = document.getElementById(param.id);
        if (input && input.value && input.value.trim() !== '') {
            params[param.id] = parseFloat(input.value);
        } else if (param.required) {
            hasAllRequired = false;
        }
    });

    if (!hasAllRequired) {
        alert('Please fill in all required parameters');
        return;
    }

    // Create calculator instance
    calculator = new ThermodynamicsCalculator(currentFluidType);

    // Perform calculation
    let result;
    try {
        switch (currentProcessType) {
            case 'constant-volume':
                result = calculator.calculateConstantVolume(params);
                break;
            case 'constant-pressure':
                result = calculator.calculateConstantPressure(params);
                break;
            case 'polytropic':
                result = calculator.calculatePolytropic(params);
                break;
            case 'adiabatic':
                result = calculator.calculateAdiabatic(params);
                break;
            case 'isothermal':
                result = calculator.calculateIsothermal(params);
                break;
            default:
                throw new Error('Unknown process type');
        }

        // Display results
        displayResults(result.state1, result.state2, result.results);

        // Draw diagrams
        const fluidName = currentFluidType.charAt(0).toUpperCase() + currentFluidType.slice(1);
        pvDiagram.plot(result.state1, result.state2, currentProcessType, fluidName);
        tsDiagram.plot(result.state1, result.state2, currentProcessType, fluidName);

    } catch (error) {
        console.error('Calculation error:', error);
        alert('Calculation error: ' + error.message);
    }
}

/**
 * Display calculation results
 */
function displayResults(state1, state2, results) {
    // Show results section
    const resultsSection = document.getElementById('results-section');
    resultsSection.style.display = 'block';
    resultsSection.scrollIntoView({ behavior: 'smooth' });

    // State 1
    const state1Html = `
        <div class="result-row">
            <span class="result-label">Temperature</span>
            <span class="result-value">${state1.T_C.toFixed(2)} °C</span>
        </div>
        <div class="result-row">
            <span class="result-label">Pressure</span>
            <span class="result-value">${state1.P.toFixed(4)} MPa</span>
        </div>
        <div class="result-row">
            <span class="result-label">Specific Volume</span>
            <span class="result-value">${state1.v.toFixed(6)} m³/kg</span>
        </div>
        <div class="result-row">
            <span class="result-label">Specific Enthalpy</span>
            <span class="result-value">${state1.h ? state1.h.toFixed(2) : 'N/A'} kJ/kg</span>
        </div>
        <div class="result-row">
            <span class="result-label">Specific Entropy</span>
            <span class="result-value">${state1.s.toFixed(4)} kJ/(kg·K)</span>
        </div>
    `;
    document.getElementById('state1-results').innerHTML = state1Html;

    // State 2
    const state2Html = `
        <div class="result-row">
            <span class="result-label">Temperature</span>
            <span class="result-value">${state2.T_C.toFixed(2)} °C</span>
        </div>
        <div class="result-row">
            <span class="result-label">Pressure</span>
            <span class="result-value">${state2.P.toFixed(4)} MPa</span>
        </div>
        <div class="result-row">
            <span class="result-label">Specific Volume</span>
            <span class="result-value">${state2.v.toFixed(6)} m³/kg</span>
        </div>
        <div class="result-row">
            <span class="result-label">Specific Enthalpy</span>
            <span class="result-value">${state2.h ? state2.h.toFixed(2) : 'N/A'} kJ/kg</span>
        </div>
        <div class="result-row">
            <span class="result-label">Specific Entropy</span>
            <span class="result-value">${state2.s.toFixed(4)} kJ/(kg·K)</span>
        </div>
    `;
    document.getElementById('state2-results').innerHTML = state2Html;

    // Process results
    const processHtml = `
        ${results.m ? `
        <div class="result-row">
            <span class="result-label">Calculated Mass m</span>
            <span class="result-value">${results.m.toFixed(4)} kg</span>
        </div>` : ''}
        ${results.T2 ? `
        <div class="result-row">
            <span class="result-label">Final Temperature T₂</span>
            <span class="result-value">${results.T2_C.toFixed(2)} °C</span>
        </div>` : ''}
        ${results.P2 ? `
        <div class="result-row">
            <span class="result-label">Final Pressure P₂</span>
            <span class="result-value">${results.P2.toFixed(4)} MPa</span>
        </div>` : ''}
        <div class="result-row">
            <span class="result-label">Work Done W</span>
            <span class="result-value">${results.W.toFixed(2)} kJ</span>
        </div>
        <div class="result-row">
            <span class="result-label">Heat Transfer Q</span>
            <span class="result-value">${results.Q.toFixed(2)} kJ</span>
        </div>
        <div class="result-row">
            <span class="result-label">Entropy Change ΔS</span>
            <span class="result-value">${results.Delta_S.toFixed(4)} kJ/K</span>
        </div>
    `;
    document.getElementById('process-results').innerHTML = processHtml;
}

/**
 * Reset form
 */
function handleReset() {
    // Reset selects
    document.getElementById('process-type').value = '';
    document.getElementById('fluid-type').value = '';

    // Reset variables
    currentProcessType = '';
    currentFluidType = '';

    // Clear containers
    document.getElementById('parameters-container').innerHTML = '<p class="placeholder-text">Select a process type to begin</p>';
    document.getElementById('process-description').classList.remove('active');
    document.getElementById('missing-params-alert').style.display = 'none';
    document.getElementById('results-section').style.display = 'none';

    // Clear diagrams
    if (pvDiagram) pvDiagram.clear();
    if (tsDiagram) tsDiagram.clear();

    // Update button
    updateCalculateButton();
}
