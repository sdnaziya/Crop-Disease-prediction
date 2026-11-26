/**
 * LeafTrack-SG – Auth Page JavaScript
 * Handles login, signup, password strength, and session redirect.
 */

document.addEventListener('DOMContentLoaded', () => {
  initPasswordToggles();
  initPasswordStrength();
  initLogin();
  initSignup();
  checkAlreadyLoggedIn();
});

/* ── Already logged in? ──────────────────────────────────────── */
function checkAlreadyLoggedIn() {
  fetch('/api/auth/me')
    .then(r => r.json())
    .then(data => {
      if (data.logged_in) {
        // Already logged in — go straight to dashboard
        window.location.replace('/dashboard');
      }
    })
    .catch(() => {});
}

/* ── Password toggles (eye icon) ────────────────────────────── */
function initPasswordToggles() {
  document.querySelectorAll('.toggle-password').forEach(btn => {
    btn.addEventListener('click', () => {
      const target = document.getElementById(btn.dataset.target);
      if (!target) return;
      const isPassword = target.type === 'password';
      target.type = isPassword ? 'text' : 'password';
      btn.querySelector('i').className = isPassword
        ? 'fa-solid fa-eye-slash'
        : 'fa-solid fa-eye';
    });
  });
}

/* ── Password strength indicator ────────────────────────────── */
function initPasswordStrength() {
  const pwd     = document.getElementById('signupPassword');
  const wrap    = document.getElementById('strengthWrap');
  const fill    = document.getElementById('strengthFill');
  const label   = document.getElementById('strengthLabel');
  if (!pwd) return;

  pwd.addEventListener('input', () => {
    const val = pwd.value;
    if (!val) { wrap.style.display = 'none'; return; }
    wrap.style.display = 'flex';

    const score = getStrengthScore(val);
    const cfg   = [
      { w: '25%', bg: '#C62828', text: 'Too weak',  color: '#C62828' },
      { w: '50%', bg: '#E65100', text: 'Weak',       color: '#E65100' },
      { w: '75%', bg: '#F9A825', text: 'Good',       color: '#F9A825' },
      { w: '100%',bg: '#2E7D32', text: 'Strong',     color: '#2E7D32' },
    ][score];

    fill.style.width      = cfg.w;
    fill.style.background = cfg.bg;
    label.textContent     = cfg.text;
    label.style.color     = cfg.color;
  });
}

function getStrengthScore(pwd) {
  let s = 0;
  if (pwd.length >= 6)  s++;
  if (pwd.length >= 10) s++;
  if (/[A-Z]/.test(pwd) && /[0-9]/.test(pwd)) s++;
  if (/[^A-Za-z0-9]/.test(pwd)) s++;
  return Math.min(s, 3);
}

/* ── LOGIN ───────────────────────────────────────────────────── */
function initLogin() {
  const btn = document.getElementById('loginBtn');
  if (!btn) return;

  btn.addEventListener('click', async () => {
    const email    = document.getElementById('loginEmail').value.trim();
    const password = document.getElementById('loginPassword').value;

    clearError('loginError');
    if (!email || !password) {
      showError('loginError', 'Please enter your email and password.');
      return;
    }

    setLoading(btn, true, 'Signing in…');
    try {
      const resp = await fetch('/api/auth/login', {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({ email, password }),
      });
      const data = await resp.json();

      if (!data.success) {
        showError('loginError', data.error || 'Login failed.');
        return;
      }

      showSuccess(data.message, data.user, '/dashboard');
    } catch (e) {
      showError('loginError', 'Network error. Please try again.');
    } finally {
      setLoading(btn, false, '<i class="fa-solid fa-right-to-bracket"></i> Sign In');
    }
  });

  // Allow Enter key to submit
  ['loginEmail', 'loginPassword'].forEach(id => {
    document.getElementById(id)?.addEventListener('keydown', e => {
      if (e.key === 'Enter') btn.click();
    });
  });
}

/* ── SIGNUP ──────────────────────────────────────────────────── */
function initSignup() {
  const btn = document.getElementById('signupBtn');
  if (!btn) return;

  btn.addEventListener('click', async () => {
    const name     = document.getElementById('signupName').value.trim();
    const email    = document.getElementById('signupEmail').value.trim();
    const password = document.getElementById('signupPassword').value;
    const confirm  = document.getElementById('signupConfirm').value;

    clearError('signupError');

    if (!name) {
      showError('signupError', 'Please enter your name.'); return;
    }
    if (!email || !email.includes('@')) {
      showError('signupError', 'Please enter a valid email address.'); return;
    }
    if (password.length < 6) {
      showError('signupError', 'Password must be at least 6 characters.'); return;
    }
    if (password !== confirm) {
      showError('signupError', 'Passwords do not match.'); return;
    }

    setLoading(btn, true, 'Creating account…');
    try {
      const resp = await fetch('/api/auth/signup', {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({ name, email, password }),
      });
      const data = await resp.json();

      if (!data.success) {
        showError('signupError', data.error || 'Sign up failed.');
        return;
      }

      showSuccess(data.message, data.user, '/dashboard');
    } catch (e) {
      showError('signupError', 'Network error. Please try again.');
    } finally {
      setLoading(btn, false, '<i class="fa-solid fa-user-plus"></i> Create Account');
    }
  });

  // Allow Enter to submit
  ['signupName', 'signupEmail', 'signupPassword', 'signupConfirm'].forEach(id => {
    document.getElementById(id)?.addEventListener('keydown', e => {
      if (e.key === 'Enter') btn.click();
    });
  });
}

/* ── Helpers ─────────────────────────────────────────────────── */

function showError(id, msg) {
  const el = document.getElementById(id);
  if (!el) return;
  el.textContent = msg;
  el.style.display = 'flex';
}
function clearError(id) {
  const el = document.getElementById(id);
  if (el) { el.textContent = ''; el.style.display = 'none'; }
}

function setLoading(btn, loading, label) {
  btn.disabled = loading;
  if (loading) {
    btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> ' + label;
  } else {
    btn.innerHTML = label;
  }
}

function showSuccess(message, user, redirectTo) {
  // Always redirect to dashboard after login — no guest fallback
  const target = '/dashboard';

  ['loginForm', 'signupForm'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.style.display = 'none';
  });

  const success = document.getElementById('authSuccess');
  if (success) success.style.display = 'block';

  document.getElementById('successTitle').textContent = `Welcome, ${user.name}!`;
  document.getElementById('successMsg').textContent   = message;

  let count = 2;
  const countEl = document.getElementById('redirectCount');
  const timer = setInterval(() => {
    count--;
    if (countEl) countEl.textContent = count;
    if (count <= 0) {
      clearInterval(timer);
      window.location.href = target;
    }
  }, 1000);
}

function updateNav(user) {
  // If the main nav has a "Sign In" link, replace it with the user name + logout
  const navLinks = document.querySelector('.nav-links');
  if (!navLinks) return;
  const existing = navLinks.querySelector('.auth-nav-item');
  if (!existing) {
    const li = document.createElement('li');
    li.className = 'auth-nav-item';
    li.innerHTML = `
      <span style="font-size:0.85rem;color:var(--forest);font-weight:500">
        <i class="fa-solid fa-user-circle"></i> ${user.name}
      </span>`;
    navLinks.appendChild(li);
  }
}
