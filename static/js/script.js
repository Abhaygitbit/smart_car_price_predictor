/**
 * script.js  –  AutoValuator Car Price Predictor
 * ------------------------------------------------
 * Handles:
 *   - Multi-step form navigation
 *   - Client-side input validation
 *   - Range slider with live output
 *   - AJAX POST to /predict endpoint
 *   - Animated result display
 *   - Error toasts
 */

// ─────────────────────────────────────────────────────────────────
//  STEP NAVIGATION
// ─────────────────────────────────────────────────────────────────

/**
 * Move to a specific step. Validates the current panel before advancing.
 * @param {number} stepNum - target step number (1, 2, or 3)
 */
function goStep(stepNum) {
  const currentPanel = document.querySelector('.panel.active');
  const currentStep  = parseInt(currentPanel.id.replace('panel-', ''));

  // Validate before moving forward
  if (stepNum > currentStep) {
    if (!validatePanel(currentPanel)) return;
  }

  // Deactivate all panels & steps
  document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.step').forEach(s => {
    s.classList.remove('active', 'done');
  });

  // Mark completed steps
  for (let i = 1; i < stepNum; i++) {
    const stepEl = document.querySelector(`.step[data-step="${i}"]`);
    if (stepEl) stepEl.classList.add('done');
  }

  // Activate target
  document.getElementById(`panel-${stepNum}`).classList.add('active');
  const targetStep = document.querySelector(`.step[data-step="${stepNum}"]`);
  if (targetStep) targetStep.classList.add('active');

  // Scroll card into view smoothly
  document.querySelector('.card').scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// ─────────────────────────────────────────────────────────────────
//  VALIDATION
// ─────────────────────────────────────────────────────────────────

/**
 * Validate all inputs within a panel.
 * @param {HTMLElement} panel
 * @returns {boolean} true if valid
 */
function validatePanel(panel) {
  let valid = true;

  // ── Selects ──
  panel.querySelectorAll('select[required]').forEach(select => {
    const field = select.closest('.field');
    if (!select.value) {
      field.classList.add('invalid');
      valid = false;
    } else {
      field.classList.remove('invalid');
    }
  });

  // ── Radio groups (fuel, transmission) ──
  const radioGroups = {};
  panel.querySelectorAll('input[type="radio"][required]').forEach(radio => {
    radioGroups[radio.name] = radioGroups[radio.name] || [];
    radioGroups[radio.name].push(radio);
  });

  Object.entries(radioGroups).forEach(([name, radios]) => {
    const checked   = radios.some(r => r.checked);
    const errorEl   = document.getElementById(`${name === 'fuel' ? 'fuel' : 'trans'}-error`);
    const container = radios[0].closest('.field');

    if (!checked) {
      if (container) container.classList.add('invalid');
      if (errorEl)  errorEl.style.display = 'block';
      valid = false;
    } else {
      if (container) container.classList.remove('invalid');
      if (errorEl)  errorEl.style.display = 'none';
    }
  });

  return valid;
}

// ─────────────────────────────────────────────────────────────────
//  KM RANGE SLIDER
// ─────────────────────────────────────────────────────────────────

(function initSlider() {
  const slider    = document.getElementById('km_slider');
  const output    = document.getElementById('km_output');
  const hiddenKm  = document.getElementById('km_driven');

  if (!slider) return;

  function updateSlider() {
    const val = parseInt(slider.value);
    const min = parseInt(slider.min);
    const max = parseInt(slider.max);

    // Update hidden field
    hiddenKm.value = val;

    // Format number with commas
    output.textContent = val.toLocaleString('en-IN') + ' km';

    // Update CSS custom property for gradient fill
    const pct = ((val - min) / (max - min)) * 100;
    slider.style.setProperty('--pct', pct + '%');
  }

  slider.addEventListener('input', updateSlider);
  updateSlider(); // initial render
})();

// ─────────────────────────────────────────────────────────────────
//  FORM SUBMIT → AJAX PREDICT
// ─────────────────────────────────────────────────────────────────

document.getElementById('predictForm').addEventListener('submit', async function(e) {
  e.preventDefault();

  const form = e.target;
  const panel2 = document.getElementById('panel-2');

  // Validate panel 2 before submit
  if (!validatePanel(panel2)) return;

  const btn = document.getElementById('predictBtn');
  setLoading(btn, true);

  // Collect form data
  const data = {};
  new FormData(form).forEach((val, key) => { data[key] = val; });

  try {
    const res = await fetch('/predict', {
      method : 'POST',
      headers: { 'Content-Type': 'application/json' },
      body   : JSON.stringify(data),
    });

    const json = await res.json();

    if (!res.ok || !json.success) {
      showToast(json.error || 'Prediction failed. Please try again.');
      return;
    }

    // Show result
    displayResult(json);
    goStep(3);

  } catch (err) {
    showToast('Network error — is Flask running? (' + err.message + ')');
  } finally {
    setLoading(btn, false);
  }
});

// ─────────────────────────────────────────────────────────────────
//  DISPLAY RESULT
// ─────────────────────────────────────────────────────────────────

/**
 * Animate the result panel with predicted price.
 * @param {Object} json - response from /predict
 */
function displayResult(json) {
  const priceEl  = document.getElementById('resultPrice');
  const metaEl   = document.getElementById('resultMeta');
  const barEl    = document.getElementById('resultBar');

  // Animated price counter
  animateCounter(priceEl, json.price);

  // Meta line
  metaEl.innerHTML = `
    <strong>${json.brand} ${json.model}</strong> &nbsp;·&nbsp;
    ${json.year}
  `;

  // Progress bar (relative to max price 1.6M)
  const barPct = Math.min((json.price / 1_600_000) * 100, 100);
  requestAnimationFrame(() => {
    barEl.style.width = barPct + '%';
  });
}

/**
 * Animate a number counting up.
 * @param {HTMLElement} el
 * @param {number} target
 */
function animateCounter(el, target) {
  const duration = 900;   // ms
  const start    = Date.now();
  const startVal = 0;

  function tick() {
    const elapsed  = Date.now() - start;
    const progress = Math.min(elapsed / duration, 1);
    // Ease-out cubic
    const ease = 1 - Math.pow(1 - progress, 3);
    const current = Math.floor(startVal + (target - startVal) * ease);
    el.textContent = '₹' + current.toLocaleString('en-IN');
    if (progress < 1) requestAnimationFrame(tick);
  }

  requestAnimationFrame(tick);
}

// ─────────────────────────────────────────────────────────────────
//  RESET FORM
// ─────────────────────────────────────────────────────────────────

/**
 * Reset the form back to step 1.
 */
function resetForm() {
  document.getElementById('predictForm').reset();

  // Reset slider
  const slider = document.getElementById('km_slider');
  if (slider) {
    slider.value = 80000;
    slider.dispatchEvent(new Event('input'));
  }

  // Clear validity classes
  document.querySelectorAll('.field.invalid').forEach(f => f.classList.remove('invalid'));

  // Reset bar
  document.getElementById('resultBar').style.width = '0%';

  goStep(1);
}

// ─────────────────────────────────────────────────────────────────
//  UTILITIES
// ─────────────────────────────────────────────────────────────────

/**
 * Toggle loading state on predict button.
 */
function setLoading(btn, isLoading) {
  const textEl   = btn.querySelector('.btn__text');
  const loaderEl = btn.querySelector('.btn__loader');

  btn.disabled = isLoading;
  if (isLoading) {
    btn.classList.add('loading');
    if (loaderEl) loaderEl.hidden = false;
    btn.style.position = 'relative';
  } else {
    btn.classList.remove('loading');
    if (loaderEl) loaderEl.hidden = true;
  }
}

/**
 * Show a temporary error toast.
 * @param {string} message
 */
function showToast(message) {
  // Remove existing toast
  const old = document.querySelector('.toast');
  if (old) old.remove();

  const toast = document.createElement('div');
  toast.className = 'toast';
  toast.textContent = message;
  document.body.appendChild(toast);

  // Animate in
  requestAnimationFrame(() => {
    requestAnimationFrame(() => toast.classList.add('show'));
  });

  // Auto-dismiss after 4s
  setTimeout(() => {
    toast.classList.remove('show');
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}

/**
 * Clear field error on change.
 */
document.querySelectorAll('select, input').forEach(el => {
  el.addEventListener('change', () => {
    const field = el.closest('.field');
    if (field) field.classList.remove('invalid');
  });
});
