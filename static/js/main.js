/**
 * LeafTrack-SG – Main JavaScript
 * Shared utilities, navbar behavior, and global helpers.
 */

// ── Navbar scroll effect ────────────────────────────────────────
const navbar = document.getElementById('navbar');
if (navbar) {
  window.addEventListener('scroll', () => {
    navbar.classList.toggle('scrolled', window.scrollY > 20);
  });
}

// ── Mobile nav toggle ────────────────────────────────────────────
const navToggle = document.getElementById('navToggle');
const navLinks  = document.getElementById('navLinks');
if (navToggle && navLinks) {
  navToggle.addEventListener('click', () => {
    navLinks.classList.toggle('open');
  });
  document.addEventListener('click', (e) => {
    if (!navToggle.contains(e.target) && !navLinks.contains(e.target)) {
      navLinks.classList.remove('open');
    }
  });
}

// ── Smooth scroll for anchor links ───────────────────────────────
document.querySelectorAll('a[href^="#"]').forEach(a => {
  a.addEventListener('click', e => {
    const target = document.querySelector(a.getAttribute('href'));
    if (target) {
      e.preventDefault();
      target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  });
});

// ── Fade-in on scroll (Intersection Observer) ────────────────────
const fadeEls = document.querySelectorAll(
  '.step-card, .feature-card, .crop-tag, .stat-card, .chart-card, .disease-card'
);
if (fadeEls.length && 'IntersectionObserver' in window) {
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.style.opacity = '1';
        entry.target.style.transform = 'translateY(0)';
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.08 });

  fadeEls.forEach(el => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(16px)';
    el.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
    observer.observe(el);
  });
}

// ── Global toast notification ─────────────────────────────────────
function showToast(message, type = 'info') {
  let container = document.getElementById('toastContainer');
  if (!container) {
    container = document.createElement('div');
    container.id = 'toastContainer';
    container.style.cssText = `
      position: fixed; bottom: 24px; right: 24px; z-index: 9999;
      display: flex; flex-direction: column; gap: 8px;
    `;
    document.body.appendChild(container);
  }

  const colors = {
    success: '#2E7D32',
    error:   '#C62828',
    warning: '#E65100',
    info:    '#153D2B',
  };
  const icons = {
    success: 'fa-circle-check',
    error:   'fa-circle-xmark',
    warning: 'fa-triangle-exclamation',
    info:    'fa-circle-info',
  };

  const toast = document.createElement('div');
  toast.style.cssText = `
    display: flex; align-items: center; gap: 10px;
    background: ${colors[type] || colors.info};
    color: white; padding: 12px 18px;
    border-radius: 10px;
    font-size: 0.88rem; font-family: var(--font-sans);
    box-shadow: 0 4px 16px rgba(0,0,0,.18);
    max-width: 340px;
    animation: slideInToast 0.3s ease;
    opacity: 1; transition: opacity 0.3s ease;
  `;
  toast.innerHTML = `<i class="fa-solid ${icons[type] || icons.info}"></i><span>${message}</span>`;
  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = '0';
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}

// ── Format numbers ───────────────────────────────────────────────
function formatPct(val) {
  return parseFloat(val).toFixed(1) + '%';
}

// ── Severity color helper ─────────────────────────────────────────
function severityColor(level) {
  const map = { 'Low': '#2E7D32', 'Moderate': '#F57F17', 'High': '#B71C1C', 'None': '#2E7D32' };
  return map[level] || '#9E9E9E';
}

// ── Export globals ────────────────────────────────────────────────
window.showToast = showToast;
window.formatPct = formatPct;
window.severityColor = severityColor;

// ── Back-button prevention after logout ──────────────────────────
// Push a state so hitting Back returns here instead of the protected page
if (window.history && window.history.pushState) {
  window.history.pushState({ noBack: true }, '');
  window.addEventListener('popstate', () => {
    // Check if still logged in; if not, redirect to login
    fetch('/api/auth/me')
      .then(r => r.json())
      .then(data => {
        if (!data.logged_in) {
          window.location.replace('/login');
        }
      })
      .catch(() => window.location.replace('/login'));
  });
}

// ── Global 401 interceptor ─────────────────────────────────────────
// If any API call returns 401 (session expired / not logged in),
// redirect to login instead of showing a confusing error.
const _origFetch = window.fetch;
window.fetch = function(...args) {
  return _origFetch(...args).then(resp => {
    if (resp.status === 401) {
      resp.clone().json().then(data => {
        if (data && data.login_required) {
          window.location.href = '/login?next=' + encodeURIComponent(window.location.pathname);
        }
      }).catch(() => {});
    }
    return resp;
  });
};
(function injectAuthNav() {
  fetch('/api/auth/me')
    .then(r => r.json())
    .then(data => {
      const navContainer = document.querySelector('.nav-container');
      if (!navContainer) return;

      // Remove any old auth nav element
      navContainer.querySelectorAll('.nav-auth-block').forEach(el => el.remove());

      const block = document.createElement('div');
      block.className = 'nav-auth-block';

      if (data.logged_in) {
        // Show user name + logout
        block.innerHTML = `
          <div class="nav-user">
            <div class="nav-user-avatar">
              ${data.user.name.charAt(0).toUpperCase()}
            </div>
            <span class="nav-user-name">${data.user.name}</span>
          </div>
          <a href="/logout" class="btn btn-ghost btn-sm nav-logout-btn"
             title="Sign out of LeafTrack-SG">
            <i class="fa-solid fa-right-from-bracket"></i> Sign Out
          </a>`;
      } else {
        // Show Sign In link
        block.innerHTML = `
          <a href="/login" class="btn btn-primary btn-sm">
            <i class="fa-solid fa-right-to-bracket"></i> Sign In
          </a>`;
      }

      // Insert before the mobile nav-toggle button
      const toggle = navContainer.querySelector('.nav-toggle');
      if (toggle) {
        navContainer.insertBefore(block, toggle);
      } else {
        navContainer.appendChild(block);
      }
    })
    .catch(() => {}); // Silently ignore if API not reachable
})();
