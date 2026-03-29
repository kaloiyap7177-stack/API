/* ============================================================
   auth.js — Authentication utilities for TaskFlow Frontend
   
   Covers:
   - API base URL configuration
   - Token storage / retrieval helpers
   - Login page initialisation
   - Register page initialisation
   - Token refresh logic
   - Logout
   ============================================================ */

'use strict';

// ── Configuration ────────────────────────────────────────────────
const API_BASE = 'http://127.0.0.1:8000/api/v1';

const API = {
  register:     `${API_BASE}/auth/register/`,
  login:        `${API_BASE}/auth/login/`,
  logout:       `${API_BASE}/auth/logout/`,
  tokenRefresh: `${API_BASE}/auth/token/refresh/`,
  me:           `${API_BASE}/auth/me/`,
};

// ── Token helpers ────────────────────────────────────────────────
const TokenStore = {
  get access()  { return localStorage.getItem('access_token'); },
  get refresh() { return localStorage.getItem('refresh_token'); },
  get user()    {
    try { return JSON.parse(localStorage.getItem('user_data')); }
    catch { return null; }
  },

  set(access, refresh, user) {
    localStorage.setItem('access_token', access);
    localStorage.setItem('refresh_token', refresh);
    if (user) localStorage.setItem('user_data', JSON.stringify(user));
  },

  clear() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('user_data');
  },
};

// ── HTTP helpers ─────────────────────────────────────────────────

/**
 * Generic fetch wrapper.
 * Automatically attaches Authorization header if `auth` is true.
 * Throws an object with { message, errors, status } on non-2xx.
 */
async function apiFetch(url, options = {}, auth = false) {
  const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) };
  if (auth && TokenStore.access) {
    headers['Authorization'] = `Bearer ${TokenStore.access}`;
  }

  let response;
  try {
    response = await fetch(url, { ...options, headers });
  } catch (err) {
    // This catches network errors, CORS blocks, and server crashes
    console.error('Fetch error:', err);
    throw {
      status: 0,
      message: `Network error (Failed to fetch). Make sure the backend server is running at ${API_BASE} and check the browser console (F12) for CORS errors.`,
      errors: {},
    };
  }

  let data;
  try { data = await response.json(); }
  catch { data = {}; }

  if (!response.ok) {
    throw {
      status: response.status,
      message: data.message || 'An error occurred.',
      errors: data.errors || {},
    };
  }
  return data;
}

/**
 * Attempt to refresh the access token using the stored refresh token.
 * Returns true on success, false if refresh fails (user must re-login).
 */
async function refreshAccessToken() {
  const refresh = TokenStore.refresh;
  if (!refresh) return false;

  try {
    const data = await apiFetch(API.tokenRefresh, {
      method: 'POST',
      body: JSON.stringify({ refresh }),
    });
    localStorage.setItem('access_token', data.access);
    if (data.refresh) localStorage.setItem('refresh_token', data.refresh);
    return true;
  } catch {
    TokenStore.clear();
    return false;
  }
}

/**
 * Authenticated fetch — auto-refreshes token on 401.
 */
async function authFetch(url, options = {}) {
  try {
    return await apiFetch(url, options, true);
  } catch (err) {
    if (err.status === 401) {
      const refreshed = await refreshAccessToken();
      if (refreshed) {
        return await apiFetch(url, options, true);
      } else {
        window.location.href = 'index.html';
        throw err;
      }
    }
    throw err;
  }
}

// ── UI helpers ──────────────────────────────────────────────────

function showAlert(containerId, message, type = 'error') {
  const el = document.getElementById(containerId);
  if (!el) return;
  el.className = `alert alert-${type}`;
  el.textContent = message;
  el.classList.remove('hidden');
  el.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function hideAlert(containerId) {
  const el = document.getElementById(containerId);
  if (el) el.classList.add('hidden');
}

function setFieldError(fieldId, message) {
  const el = document.getElementById(fieldId);
  if (!el) return;
  el.textContent = message || '';
  const input = document.getElementById(fieldId.replace('-error', ''));
  if (input) input.classList.toggle('is-invalid', !!message);
}

function clearFieldErrors(...errorIds) {
  errorIds.forEach(id => setFieldError(id, ''));
}

function setButtonLoading(btnId, loading) {
  const btn  = document.getElementById(btnId);
  if (!btn) return;
  const text    = btn.querySelector('.btn-text');
  const spinner = btn.querySelector('.btn-spinner');
  btn.disabled  = loading;
  if (text)    text.classList.toggle('hidden', loading);
  if (spinner) spinner.classList.toggle('hidden', !loading);
}

function togglePassword(inputId, btnId) {
  const input = document.getElementById(inputId);
  const btn   = document.getElementById(btnId);
  if (!input || !btn) return;
  btn.addEventListener('click', () => {
    const isPass = input.type === 'password';
    input.type   = isPass ? 'text' : 'password';
    btn.textContent = isPass ? '🙈' : '👁';
    btn.setAttribute('aria-label', isPass ? 'Hide password' : 'Show password');
  });
}

// ── Logout ──────────────────────────────────────────────────────

async function logout() {
  const refresh = TokenStore.refresh;
  if (refresh) {
    try {
      await authFetch(API.logout, {
        method: 'POST',
        body: JSON.stringify({ refresh }),
      });
    } catch {
      // Proceed even if blacklist fails (e.g. already expired)
    }
  }
  TokenStore.clear();
  window.location.href = 'index.html';
}

// ── Login page ──────────────────────────────────────────────────

function initLoginPage() {
  togglePassword('login-password', 'login-toggle-password');

  const form = document.getElementById('login-form');
  if (!form) return;

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    clearFieldErrors('login-username-error', 'login-password-error');
    hideAlert('login-alert');

    const username = document.getElementById('login-username').value.trim();
    const password = document.getElementById('login-password').value;

    // Basic client-side validation
    let hasError = false;
    if (!username) { setFieldError('login-username-error', 'Username is required.'); hasError = true; }
    if (!password) { setFieldError('login-password-error', 'Password is required.'); hasError = true; }
    if (hasError) return;

    setButtonLoading('login-submit-btn', true);

    try {
      const data = await apiFetch(API.login, {
        method: 'POST',
        body: JSON.stringify({ username, password }),
      });

      // Store tokens and user info
      TokenStore.set(data.data.access, data.data.refresh, data.data.user);
      showAlert('login-alert', '✓ Login successful! Redirecting…', 'success');

      setTimeout(() => { window.location.href = 'dashboard.html'; }, 700);
    } catch (err) {
      showAlert('login-alert', err.message || 'Invalid username or password.', 'error');
      if (err.errors) {
        Object.entries(err.errors).forEach(([field, msgs]) => {
          setFieldError(`login-${field}-error`, Array.isArray(msgs) ? msgs[0] : msgs);
        });
      }
    } finally {
      setButtonLoading('login-submit-btn', false);
    }
  });
}

// ── Register page ────────────────────────────────────────────────

function initRegisterPage() {
  togglePassword('reg-password', 'reg-toggle-password');

  // Password strength meter
  const passwordInput = document.getElementById('reg-password');
  const strengthFill  = document.getElementById('strength-fill');
  if (passwordInput && strengthFill) {
    passwordInput.addEventListener('input', () => {
      const val = passwordInput.value;
      let strength = 0;
      if (val.length >= 8)         strength++;
      if (/[A-Z]/.test(val))       strength++;
      if (/[0-9]/.test(val))       strength++;
      if (/[^A-Za-z0-9]/.test(val))strength++;

      const widthMap   = ['0%', '25%', '50%', '75%', '100%'];
      const colorMap   = ['transparent', '#ef4444', '#f59e0b', '#3b82f6', '#22c55e'];
      strengthFill.style.width      = widthMap[strength];
      strengthFill.style.background = colorMap[strength];
    });
  }

  const form = document.getElementById('register-form');
  if (!form) return;

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    clearFieldErrors(
      'reg-username-error', 'reg-email-error',
      'reg-password-error', 'reg-password2-error'
    );
    hideAlert('register-alert');

    const username  = document.getElementById('reg-username').value.trim();
    const email     = document.getElementById('reg-email').value.trim();
    const password  = document.getElementById('reg-password').value;
    const password2 = document.getElementById('reg-password2').value;
    const firstName = document.getElementById('reg-first-name').value.trim();
    const lastName  = document.getElementById('reg-last-name').value.trim();

    // Client-side validation
    let hasError = false;
    if (!username) { setFieldError('reg-username-error', 'Username is required.'); hasError = true; }
    if (!email)    { setFieldError('reg-email-error', 'Email is required.'); hasError = true; }
    if (!password) { setFieldError('reg-password-error', 'Password is required.'); hasError = true; }
    if (password !== password2) {
      setFieldError('reg-password2-error', 'Passwords do not match.');
      hasError = true;
    }
    if (password.length < 8) {
      setFieldError('reg-password-error', 'Password must be at least 8 characters.');
      hasError = true;
    }
    if (hasError) return;

    setButtonLoading('register-submit-btn', true);

    try {
      await apiFetch(API.register, {
        method: 'POST',
        body: JSON.stringify({ username, email, password, password2, first_name: firstName, last_name: lastName }),
      });

      showAlert('register-alert', '✓ Account created! Redirecting to login…', 'success');
      setTimeout(() => { window.location.href = 'index.html'; }, 1200);
    } catch (err) {
      showAlert('register-alert', err.message || 'Registration failed.', 'error');
      if (err.errors) {
        Object.entries(err.errors).forEach(([field, msgs]) => {
          const errId = `reg-${field.replace('_', '-')}-error`;
          setFieldError(errId, Array.isArray(msgs) ? msgs[0] : msgs);
        });
      }
    } finally {
      setButtonLoading('register-submit-btn', false);
    }
  });
}

// Export for use in other scripts
window.TaskFlowAuth = {
  API,
  TokenStore,
  authFetch,
  apiFetch,
  logout,
  showAlert,
  hideAlert,
  setFieldError,
  clearFieldErrors,
  setButtonLoading,
};
