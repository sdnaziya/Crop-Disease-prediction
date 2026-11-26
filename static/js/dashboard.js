/**
 * LeafTrack-SG – Analytics Dashboard JavaScript
 * Loads statistics and renders Chart.js charts.
 */

const FOREST = '#153D2B';
const SAGE   = '#A8BFA3';
const OLIVE  = '#78865C';
const RED    = '#C62828';
const ORANGE = '#E65100';
const GREEN  = '#2E7D32';

document.addEventListener('DOMContentLoaded', () => {
  loadStats();
  loadHistory();
  loadMonitoringSessions();
});

function loadStats() {
  fetch('/api/stats')
    .then(r => r.json())
    .then(data => {
      if (!data.success) throw new Error('Stats unavailable');

      document.getElementById('totalPreds').textContent   = data.total   || 0;
      document.getElementById('healthyCount').textContent  = data.healthy  || 0;
      document.getElementById('diseasedCount').textContent = data.diseased || 0;

      const rate = data.total > 0
        ? ((data.diseased / data.total) * 100).toFixed(1) + '%'
        : '0%';
      document.getElementById('diseaseRate').textContent = rate;

      if (data.total === 0) {
        document.getElementById('emptyDashboard').style.display = 'block';
      }

      renderHealthChart(data.healthy, data.diseased);
      renderDiseaseChart(data.disease_distribution || []);
      renderSeverityChart(data.severity_distribution || []);
    })
    .catch(() => {
      ['totalPreds','healthyCount','diseasedCount','diseaseRate'].forEach(id => {
        const el = document.getElementById(id);
        if (el) el.textContent = '—';
      });
    });
}

function loadHistory() {
  fetch('/api/history?limit=20')
    .then(r => r.json())
    .then(data => {
      if (!data.success) throw new Error('History unavailable');
      renderHistoryTable(data.history || []);
    })
    .catch(() => {
      const tbody = document.getElementById('historyTableBody');
      if (tbody) tbody.innerHTML = `<tr><td colspan="8" class="table-loading">Could not load history.</td></tr>`;
    });
}

function renderHistoryTable(rows) {
  const tbody = document.getElementById('historyTableBody');
  if (!tbody) return;

  if (rows.length === 0) {
    tbody.innerHTML = `<tr><td colspan="8" class="table-loading">No predictions yet. <a href="/diagnosis" style="color:var(--forest)">Start now</a>.</td></tr>`;
    return;
  }

  tbody.innerHTML = rows.map(r => {
    const isHealthy  = r.is_healthy === 1;
    const statusHtml = isHealthy
      ? '<span class="status-pill healthy">Healthy</span>'
      : '<span class="status-pill diseased">Diseased</span>';

    const sevColor = severityColorMap(r.severity);
    const conf = r.confidence ? (r.confidence * 100).toFixed(1) + '%' : '—';
    const infPct = r.infection_pct != null ? r.infection_pct.toFixed(1) + '%' : '—';
    const date = r.created_at ? new Date(r.created_at).toLocaleDateString() : '—';

    return `
      <tr>
        <td>${r.id}</td>
        <td>${r.crop_name || '—'}</td>
        <td>${r.disease_name || '—'}</td>
        <td>${conf}</td>
        <td style="color:${sevColor}; font-weight:600">${r.severity || '—'}</td>
        <td>${infPct}</td>
        <td>${date}</td>
        <td>${statusHtml}</td>
      </tr>
    `;
  }).join('');
}

function severityColorMap(level) {
  const m = { 'Low': '#2E7D32', 'Moderate': '#F57F17', 'High': '#B71C1C' };
  return m[level] || '#9E9E9E';
}

// ── Charts ─────────────────────────────────────────────────────────
function renderHealthChart(healthy, diseased) {
  const ctx = document.getElementById('healthChart');
  if (!ctx) return;
  new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: ['Healthy', 'Diseased'],
      datasets: [{
        data: [healthy, diseased],
        backgroundColor: [GREEN + 'cc', RED + 'cc'],
        borderColor: [GREEN, RED],
        borderWidth: 2,
        hoverOffset: 6,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '70%',
      plugins: {
        legend: {
          position: 'bottom',
          labels: { font: { size: 11, family: "'Inter', sans-serif" }, padding: 16 },
        },
        tooltip: {
          callbacks: {
            label: ctx => ` ${ctx.label}: ${ctx.raw} (${
              Math.round(ctx.raw / (ctx.dataset.data.reduce((a,b)=>a+b,0)||1) * 100)
            }%)`,
          }
        }
      },
    }
  });
}

function renderDiseaseChart(distribution) {
  const ctx = document.getElementById('diseaseChart');
  if (!ctx) return;
  if (distribution.length === 0) return;

  const labels = distribution.map(d =>
    (d.disease_name || 'Unknown').replace(/_/g, ' ').replace(/___/g, ' – ')
  );
  const values = distribution.map(d => d.cnt);

  const palette = [
    FOREST + 'dd', OLIVE + 'dd', SAGE + 'dd',
    '#4CAF50dd', '#8BC34Add', '#CDDC39dd',
    '#795548dd', '#607D8Bdd', '#FF8F00dd', '#AD1457dd',
  ];

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: 'Detections',
        data: values,
        backgroundColor: labels.map((_, i) => palette[i % palette.length]),
        borderRadius: 6,
        borderSkipped: false,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: ctx => ` ${ctx.raw} detections` } },
      },
      scales: {
        x: {
          ticks: {
            font: { size: 10, family: "'Inter', sans-serif" },
            maxRotation: 35,
          },
          grid: { display: false },
        },
        y: {
          beginAtZero: true,
          ticks: { stepSize: 1, font: { size: 11 } },
          grid: { color: 'rgba(0,0,0,.05)' },
        }
      }
    }
  });
}

function renderSeverityChart(distribution) {
  const ctx = document.getElementById('severityChart');
  if (!ctx) return;
  if (distribution.length === 0) return;

  const colorMap = { Low: GREEN, Moderate: ORANGE, High: RED };
  const labels  = distribution.map(d => d.severity || 'Unknown');
  const values  = distribution.map(d => d.cnt);
  const colors  = labels.map(l => (colorMap[l] || '#9E9E9E') + 'cc');

  new Chart(ctx, {
    type: 'pie',
    data: {
      labels,
      datasets: [{
        data: values,
        backgroundColor: colors,
        borderWidth: 2,
        hoverOffset: 6,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'bottom',
          labels: { font: { size: 11, family: "'Inter', sans-serif" }, padding: 16 },
        },
      }
    }
  });
}

// ── Monitoring Sessions ───────────────────────────────────────────────────────
function loadMonitoringSessions() {
  const grid = document.getElementById('sessionsGrid');
  if (!grid) return;

  fetch('/api/sessions')
    .then(r => r.json())
    .then(data => {
      const sessions = data.sessions || [];
      const panel = document.getElementById('monitoringPanel');

      if (sessions.length === 0) {
        if (grid) grid.innerHTML = `
          <div style="padding:1.5rem; text-align:center; color:var(--gray-500)">
            <i class="fa-solid fa-seedling" style="font-size:1.8rem; margin-bottom:0.5rem; display:block"></i>
            No monitoring sessions yet.
            <a href="/progression" style="color:var(--forest); font-weight:600; margin-left:4px">Start tracking a plant →</a>
          </div>`;
        return;
      }

      grid.innerHTML = sessions.slice(0, 6).map(s => {
        const pct    = s.latest_infection_pct != null ? s.latest_infection_pct.toFixed(1) + '%' : '—';
        const scans  = s.total_scans || 0;
        const date   = s.updated_at ? new Date(s.updated_at).toLocaleDateString() : '—';
        return `
          <a href="/progression?session=${s.id}" class="session-mini-card">
            <div class="smc-label">${s.plant_label || s.crop_name}</div>
            <div class="smc-crop">${s.crop_name}</div>
            <div class="smc-stats">
              <span><i class="fa-solid fa-vial"></i> ${scans} scan${scans !== 1 ? 's' : ''}</span>
              <span><i class="fa-solid fa-gauge"></i> ${pct}</span>
              <span><i class="fa-solid fa-calendar"></i> ${date}</span>
            </div>
          </a>`;
      }).join('');
    })
    .catch(() => {
      const grid = document.getElementById('sessionsGrid');
      if (grid) grid.innerHTML = '';
    });
}
