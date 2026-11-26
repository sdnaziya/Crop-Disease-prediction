/**
 * LeafTrack-SG – Disease Progression Monitoring
 * Handles the /progression page and the "Track This Plant" modal on /results.
 */

/* ═══════════════════════════════════════════════════════════════
   TRACK-PLANT MODAL  (used on the /results page)
   ═══════════════════════════════════════════════════════════════ */

let _currentPredictionData = null;

/** Called by results.js when "Track This Plant" is clicked. */
window.openTrackModal = function (predData) {
  _currentPredictionData = predData;

  // Pre-fill plant label from leaf name
  const labelInput = document.getElementById('plantLabel');
  if (labelInput && predData) {
    labelInput.value = predData.leaf_name || predData.crop_name || '';
  }

  // Load existing sessions into the dropdown
  _loadSessionsIntoSelect('existingSession');

  const modal = document.getElementById('trackModal');
  if (modal) {
    modal.style.display = 'flex';
    document.body.style.overflow = 'hidden';
  }
};

function _closeTrackModal() {
  const modal = document.getElementById('trackModal');
  if (modal) modal.style.display = 'none';
  document.body.style.overflow = '';
}

function _loadSessionsIntoSelect(selectId) {
  const sel = document.getElementById(selectId);
  if (!sel) return;

  // Keep the first "Create new" option, clear the rest
  while (sel.options.length > 1) sel.remove(1);

  fetch('/api/sessions')
    .then(r => r.json())
    .then(data => {
      (data.sessions || []).forEach(s => {
        const opt = document.createElement('option');
        opt.value = s.id;
        opt.textContent = `${s.plant_label} (${s.total_scans || 0} scans)`;
        sel.appendChild(opt);
      });
    })
    .catch(() => { /* silently ignore */ });
}

// Wire up modal buttons once the DOM is ready
document.addEventListener('DOMContentLoaded', () => {
  document.getElementById('trackModalClose')
    ?.addEventListener('click', _closeTrackModal);
  document.getElementById('trackModalCancel')
    ?.addEventListener('click', _closeTrackModal);

  document.getElementById('confirmTrackBtn')
    ?.addEventListener('click', _handleConfirmTrack);

  // Close on overlay click
  document.getElementById('trackModal')
    ?.addEventListener('click', e => {
      if (e.target === document.getElementById('trackModal')) _closeTrackModal();
    });
});

async function _handleConfirmTrack() {
  const btn      = document.getElementById('confirmTrackBtn');
  const labelVal = (document.getElementById('plantLabel')?.value || '').trim();
  const selVal   = document.getElementById('existingSession')?.value || '';
  const notes    = (document.getElementById('trackNotes')?.value || '').trim();
  const predData = _currentPredictionData;

  if (!labelVal) {
    if (window.showToast) showToast('Please enter a plant label.', 'warning');
    return;
  }
  if (!predData?.prediction_id) {
    if (window.showToast) showToast('No prediction linked. Run an analysis first.', 'error');
    return;
  }

  btn.disabled = true;
  btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Saving...';

  try {
    let sessionId = selVal;

    // Create a new session if none selected
    if (!sessionId) {
      const createResp = await fetch('/api/sessions', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          plant_label:  labelVal,
          crop_name:    predData.crop_name || '',
          disease_name: predData.disease_name || '',
          notes:        notes,
        }),
      });
      const createData = await createResp.json();
      if (!createData.success) throw new Error(createData.error || 'Failed to create session.');
      sessionId = createData.session_id;
    }

    // Link prediction to session
    const linkResp = await fetch(`/api/sessions/${sessionId}/link`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ prediction_id: predData.prediction_id }),
    });
    const linkData = await linkResp.json();
    if (!linkData.success) throw new Error(linkData.error || 'Failed to link prediction.');

    if (window.showToast) showToast('Diagnosis linked to monitoring session!', 'success');
    _closeTrackModal();

    // Offer navigation to the progression page
    setTimeout(() => {
      if (confirm('Diagnosis saved to monitoring session. View progression chart now?')) {
        window.location.href = `/progression?session=${sessionId}`;
      }
    }, 400);

  } catch (err) {
    if (window.showToast) showToast('Error: ' + err.message, 'error');
  } finally {
    btn.disabled = false;
    btn.innerHTML = '<i class="fa-solid fa-link"></i> Link to Session';
  }
}


/* ═══════════════════════════════════════════════════════════════
   PROGRESSION PAGE  (/progression)
   ═══════════════════════════════════════════════════════════════ */

let _allSessions    = [];
let _activeSession  = null;
let _trendChart     = null;

// Only initialise if we're on the progression page
if (document.getElementById('sessionListItems')) {
  document.addEventListener('DOMContentLoaded', initProgressionPage);
}

function initProgressionPage() {
  loadAllSessions();

  // Check URL for ?session=<id> and auto-open
  const params    = new URLSearchParams(window.location.search);
  const urlSession = params.get('session');
  if (urlSession) {
    // Load after sessions are fetched
    window._autoOpenSession = urlSession;
  }

  // New session modal wiring
  document.getElementById('newSessionBtn')
    ?.addEventListener('click', () => {
      document.getElementById('newSessionModal').style.display = 'flex';
      document.body.style.overflow = 'hidden';
    });
  document.getElementById('newSessionModalClose')
    ?.addEventListener('click', _closeNewSessionModal);
  document.getElementById('newSessionModalCancel')
    ?.addEventListener('click', _closeNewSessionModal);
  document.getElementById('createSessionBtn')
    ?.addEventListener('click', _handleCreateSession);

  document.getElementById('newSessionModal')
    ?.addEventListener('click', e => {
      if (e.target === document.getElementById('newSessionModal')) _closeNewSessionModal();
    });
}

function _closeNewSessionModal() {
  // Hide the modal
  document.getElementById('newSessionModal').style.display = 'none';
  document.body.style.overflow = '';

  // Clear all form fields so no data persists after canceling
  ['newPlantLabel', 'newCropName', 'newDiseaseName', 'newNotes'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.value = '';
  });
}

function loadAllSessions() {
  fetch('/api/sessions')
    .then(r => r.json())
    .then(data => {
      _allSessions = data.sessions || [];
      renderSessionList(_allSessions);

      if (window._autoOpenSession) {
        openSession(window._autoOpenSession);
        window._autoOpenSession = null;
      }
    })
    .catch(() => {
      const el = document.getElementById('sessionListItems');
      if (el) el.innerHTML = '<div style="padding:1rem; color:var(--gray-500); font-size:0.85rem">Could not load sessions.</div>';
    });
}

function renderSessionList(sessions) {
  const container = document.getElementById('sessionListItems');
  const emptyEl   = document.getElementById('sessionListEmpty');
  if (!container) return;

  if (sessions.length === 0) {
    if (emptyEl) emptyEl.style.display = 'flex';
    container.innerHTML = '';
    return;
  }
  if (emptyEl) emptyEl.style.display = 'none';

  container.innerHTML = sessions.map(s => {
    const scans   = s.total_scans || 0;
    const pct     = s.latest_infection_pct != null ? s.latest_infection_pct.toFixed(1) + '%' : '—';
    const updated = s.updated_at ? new Date(s.updated_at).toLocaleDateString() : '—';
    return `
      <div class="session-item" data-id="${s.id}" onclick="openSession('${s.id}')">
        <div class="session-item-dot"></div>
        <div class="session-item-info">
          <div class="session-item-label">${s.plant_label || s.crop_name}</div>
          <div class="session-item-sub">${s.crop_name} · ${updated}</div>
        </div>
        <div class="session-item-scans">${scans} scan${scans !== 1 ? 's' : ''}<br><small>${pct}</small></div>
      </div>`;
  }).join('');
}

function openSession(sessionId) {
  // Highlight active item
  document.querySelectorAll('.session-item').forEach(el => {
    el.classList.toggle('active', el.dataset.id === sessionId);
  });

  _activeSession = sessionId;
  document.getElementById('detailEmpty').style.display   = 'none';
  document.getElementById('detailContent').style.display = 'block';

  // Show loading state
  document.getElementById('detailPlantLabel').textContent = 'Loading...';
  document.getElementById('progressionSummary').textContent = '';
  document.getElementById('alertsContainer').innerHTML = '';
  document.getElementById('scanTimeline').innerHTML    = '';

  fetch(`/api/sessions/${sessionId}/progression`)
    .then(r => r.json())
    .then(data => {
      if (!data.success) throw new Error(data.error);
      renderSessionDetail(data.session, data.analysis);
    })
    .catch(err => {
      document.getElementById('detailPlantLabel').textContent = 'Error loading session.';
      document.getElementById('progressionSummary').textContent = err.message;
    });
}

function renderSessionDetail(session, analysis) {
  // Header
  document.getElementById('detailPlantLabel').textContent =
    session.plant_label || session.crop_name;
  document.getElementById('detailCropDisease').textContent =
    `${session.crop_name}${session.disease_name ? ' · ' + session.disease_name : ''}`;

  // Trend badge
  const trendBadge = document.getElementById('trendBadge');
  const trendIcon  = document.getElementById('trendIcon');
  const trendLabel = document.getElementById('trendLabel');
  if (trendBadge) {
    trendBadge.style.background = analysis.trend_color + '1a';
    trendBadge.style.color      = analysis.trend_color;
    trendIcon.className  = `fa-solid ${analysis.trend_icon}`;
    trendLabel.textContent = analysis.trend;
  }

  // Summary
  document.getElementById('progressionSummary').textContent = analysis.summary;

  // Stats
  document.getElementById('dsScanCount').textContent =
    analysis.scan_count || '—';
  document.getElementById('dsFirstPct').textContent =
    analysis.first_infection_pct != null ? analysis.first_infection_pct.toFixed(1) + '%' : '—';
  document.getElementById('dsLatestPct').textContent =
    analysis.latest_infection_pct != null ? analysis.latest_infection_pct.toFixed(1) + '%' : '—';

  const overall = analysis.overall_change;
  const overallEl = document.getElementById('dsOverallChange');
  if (overallEl) {
    overallEl.textContent = (overall != null) ? (overall >= 0 ? '+' : '') + overall.toFixed(1) + '%' : '—';
    overallEl.style.color = overall > 2 ? '#B71C1C' : overall < -2 ? '#2E7D32' : '#F57F17';
  }

  const avg = analysis.avg_change_per_scan;
  const avgEl = document.getElementById('dsAvgChange');
  if (avgEl) {
    avgEl.textContent = avg != null ? (avg >= 0 ? '+' : '') + avg.toFixed(1) + '%' : '—';
    avgEl.style.color = avg > 1 ? '#B71C1C' : avg < -1 ? '#2E7D32' : '#F57F17';
  }

  // Alerts
  renderAlerts(analysis.alerts || []);

  // Chart
  renderTrendChart(analysis.data_points || []);

  // Timeline
  renderTimeline(analysis.data_points || []);
}

function renderAlerts(alerts) {
  const container = document.getElementById('alertsContainer');
  if (!container) return;

  const iconMap = {
    critical: 'fa-triangle-exclamation',
    warning:  'fa-circle-exclamation',
    success:  'fa-circle-check',
    info:     'fa-circle-info',
  };

  container.innerHTML = alerts.map(a => `
    <div class="alert-banner ${a.level}">
      <i class="fa-solid ${iconMap[a.level] || 'fa-circle-info'}"></i>
      <span>${a.message}</span>
    </div>`).join('');
}

function renderTrendChart(dataPoints) {
  const ctx = document.getElementById('trendChart');
  if (!ctx) return;

  if (_trendChart) { _trendChart.destroy(); _trendChart = null; }

  if (dataPoints.length < 1) {
    ctx.getContext('2d').clearRect(0, 0, ctx.width, ctx.height);
    return;
  }

  const labels = dataPoints.map((d, i) => {
    const date = d.date ? new Date(d.date).toLocaleDateString() : `Scan ${i + 1}`;
    return date;
  });
  const values = dataPoints.map(d => d.infection_pct || 0);

  // Color each point by severity
  const pointColors = values.map(v =>
    v >= 50 ? '#B71C1C' : v >= 20 ? '#F57F17' : '#2E7D32'
  );

  _trendChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label: 'Infection Area (%)',
        data: values,
        borderColor: '#153D2B',
        backgroundColor: 'rgba(21,61,43,.08)',
        borderWidth: 2.5,
        pointBackgroundColor: pointColors,
        pointBorderColor: '#fff',
        pointBorderWidth: 2,
        pointRadius: 6,
        pointHoverRadius: 8,
        fill: true,
        tension: 0.3,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: ctx => ` ${ctx.raw.toFixed(1)}% infected`,
            afterLabel: ctx => {
              const dp = dataPoints[ctx.dataIndex];
              return dp ? `Severity: ${dp.severity}` : '';
            },
          }
        }
      },
      scales: {
        x: {
          grid: { display: false },
          ticks: { font: { size: 11, family: "'Inter', sans-serif" } }
        },
        y: {
          beginAtZero: true,
          max: 100,
          ticks: {
            callback: v => v + '%',
            font: { size: 11 }
          },
          grid: { color: 'rgba(0,0,0,.05)' }
        }
      }
    }
  });
}

function renderTimeline(dataPoints) {
  const container = document.getElementById('scanTimeline');
  if (!container) return;

  if (dataPoints.length === 0) {
    container.innerHTML = '<p style="color:var(--gray-500); font-size:0.85rem; padding:1rem">No scans recorded yet.</p>';
    return;
  }

  container.innerHTML = dataPoints.map((dp, i) => {
    const isLatest = i === dataPoints.length - 1;
    const prev     = i > 0 ? dataPoints[i - 1].infection_pct : null;
    const delta    = prev != null ? dp.infection_pct - prev : null;
    const dotClass = dp.is_healthy ? 'healthy' : isLatest ? 'latest' : '';
    const date     = dp.date ? new Date(dp.date).toLocaleString() : `Scan ${i + 1}`;

    let deltaHtml = '';
    if (delta != null) {
      const cls = delta > 0.5 ? 'up' : delta < -0.5 ? 'down' : 'same';
      const sign = delta > 0 ? '+' : '';
      deltaHtml = `<span class="scan-delta ${cls}">${sign}${delta.toFixed(1)}%</span>`;
    }

    const barWidth = Math.min(dp.infection_pct || 0, 100);
    const barColor = dp.infection_pct >= 50 ? '#B71C1C' : dp.infection_pct >= 20 ? '#F57F17' : '#2E7D32';

    return `
      <div class="scan-entry">
        <div class="scan-dot-wrap">
          <div class="scan-dot ${dotClass}"></div>
          ${i < dataPoints.length - 1 ? '<div class="scan-line"></div>' : ''}
        </div>
        <div class="scan-info">
          <div class="scan-date">Scan ${i + 1} · ${date}</div>
          <div class="scan-disease">${dp.disease_name || 'Unknown'} · ${dp.severity || '—'}</div>
          <div class="scan-pct-row">
            <div class="scan-pct-bar-wrap">
              <div class="scan-pct-bar" style="width:${barWidth}%; background:${barColor}"></div>
            </div>
            <span class="scan-pct-label">${(dp.infection_pct || 0).toFixed(1)}%</span>
            ${deltaHtml}
          </div>
        </div>
      </div>`;
  }).join('');
}

async function _handleCreateSession() {
  const btn         = document.getElementById('createSessionBtn');
  const plantLabel  = document.getElementById('newPlantLabel')?.value.trim();
  const cropName    = document.getElementById('newCropName')?.value.trim();
  const diseaseName = document.getElementById('newDiseaseName')?.value.trim() || '';
  const notes       = document.getElementById('newNotes')?.value.trim() || '';

  if (!plantLabel || !cropName) {
    if (window.showToast) showToast('Plant label and crop name are required.', 'warning');
    return;
  }

  btn.disabled = true;
  btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Creating...';

  try {
    const resp = await fetch('/api/sessions', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ plant_label: plantLabel, crop_name: cropName,
                             disease_name: diseaseName, notes }),
    });
    const data = await resp.json();
    if (!data.success) throw new Error(data.error || 'Failed to create session.');

    _closeNewSessionModal();
    if (window.showToast) showToast('Monitoring session created!', 'success');

    // Clear inputs
    ['newPlantLabel','newCropName','newDiseaseName','newNotes']
      .forEach(id => { const el = document.getElementById(id); if (el) el.value = ''; });

    loadAllSessions();
    setTimeout(() => openSession(data.session_id), 300);

  } catch (err) {
    if (window.showToast) showToast('Error: ' + err.message, 'error');
  } finally {
    btn.disabled = false;
    btn.innerHTML = '<i class="fa-solid fa-plus"></i> Create Session';
  }
}
