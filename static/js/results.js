/**
 * LeafTrack-SG – Results Page JavaScript
 * Loads and renders AI prediction results from sessionStorage.
 */

document.addEventListener('DOMContentLoaded', () => {
  const resultJSON = sessionStorage.getItem('leaftrackResult');
  const originalImage = sessionStorage.getItem('leaftrackOriginalImage');

  const noResults = document.getElementById('noResults');
  const resultsContent = document.getElementById('resultsContent');

  if (!resultJSON) {
    noResults.style.display = 'block';
    return;
  }

  let data;
  try {
    data = JSON.parse(resultJSON);
  } catch (e) {
    noResults.style.display = 'block';
    return;
  }

  resultsContent.style.display = 'block';
  renderResults(data, originalImage);
});

function renderResults(data, originalImageSrc) {
  // ── Header badge ───────────────────────────────────────────────
  const badge = document.getElementById('resultsBadge');
  const title = document.getElementById('resultsTitle');
  const meta  = document.getElementById('resultsMeta');

  if (data.is_healthy) {
    badge.innerHTML = '<i class="fa-solid fa-circle-check"></i> Healthy Leaf';
    badge.style.background = 'rgba(46,125,50,.2)';
    badge.style.color = '#fff';
    title.textContent = `${data.leaf_name || data.crop_name || 'Leaf'} — Healthy`;
  } else if (data.crop_name === 'No Leaf' || data.leaf_name === 'No Leaf Detected') {
    badge.innerHTML = '<i class="fa-solid fa-image"></i> No Leaf Detected';
    badge.style.background = 'rgba(0,0,0,.18)';
    badge.style.color = '#fff';
    title.textContent = 'No Leaf Detected in This Image';
  } else {
    badge.innerHTML = '<i class="fa-solid fa-triangle-exclamation"></i> Disease Detected';
    badge.style.background = 'rgba(183,28,28,.2)';
    badge.style.color = '#fff';
    title.textContent = `${data.disease_name}`;
  }
  meta.textContent = `${data.leaf_name || data.crop_name}  ·  ${new Date().toLocaleString()}`;

  // ── Images ─────────────────────────────────────────────────────
  const origImg    = document.getElementById('origImage');
  const overlayImg = document.getElementById('overlayImage');
  const gradcamImg = document.getElementById('gradcamImage');
  const maskImg    = document.getElementById('maskImage');

  if (originalImageSrc) {
    origImg.src = originalImageSrc;
  } else {
    origImg.closest('.image-panel').style.display = 'none';
  }

  if (data.overlay_b64) {
    overlayImg.src = 'data:image/png;base64,' + data.overlay_b64;
  } else {
    overlayImg.closest('.image-panel').style.display = 'none';
  }

  if (data.gradcam_overlay_b64) {
    gradcamImg.src = 'data:image/png;base64,' + data.gradcam_overlay_b64;
  } else if (data.gradcam_b64) {
    gradcamImg.src = 'data:image/png;base64,' + data.gradcam_b64;
  } else {
    gradcamImg.closest('.image-panel').style.display = 'none';
  }

  if (data.mask_b64) {
    maskImg.src = 'data:image/png;base64,' + data.mask_b64;
  } else {
    maskImg.closest('.image-panel').style.display = 'none';
  }

  // ── Diagnosis Status ───────────────────────────────────────────
  const statusIcon  = document.getElementById('statusIcon');
  const statusLabel = document.getElementById('statusLabel');
  const cropName    = document.getElementById('cropName');
  const diseaseName = document.getElementById('diseaseName');

  if (data.is_healthy) {
    statusIcon.innerHTML = '<i class="fa-solid fa-heart-pulse"></i>';
    statusIcon.className = 'status-icon healthy';
    statusLabel.textContent = 'HEALTHY';
  } else {
    statusIcon.innerHTML = '<i class="fa-solid fa-virus"></i>';
    statusIcon.className = 'status-icon diseased';
    statusLabel.textContent = 'DISEASED';
  }
  cropName.textContent    = data.leaf_name || data.crop_name || '—';
  diseaseName.textContent = data.is_healthy ? 'No Disease Detected' : (data.disease_name || '—');

  // Leaf name and plant name detail row
  const leafNameEl  = document.getElementById('leafNameDisplay');
  const plantNameEl = document.getElementById('plantNameDisplay');
  if (leafNameEl)  leafNameEl.textContent  = data.leaf_name  || data.crop_name || '—';
  if (plantNameEl) plantNameEl.textContent = data.plant_name ? `Plant: ${data.plant_name}` : '';

  // ── Confidence bar ─────────────────────────────────────────────
  const confBar   = document.getElementById('confBar');
  const confValue = document.getElementById('confValue');
  const conf = parseFloat(data.confidence) || 0;
  setTimeout(() => { confBar.style.width = conf + '%'; }, 100);
  confValue.textContent = conf.toFixed(1) + '%';

  // ── Severity ───────────────────────────────────────────────────
  const severityArc   = document.getElementById('severityArc');
  const severityPct   = document.getElementById('severityPct');
  const severityBadge = document.getElementById('severityBadge');
  const severityDesc  = document.getElementById('severityDesc');
  const severityDisc  = document.getElementById('severityDisclaimer');

  const infPct  = parseFloat(data.infection_percentage) || 0;
  const sevLevel = data.severity_level || 'None';
  const sevColor = data.severity_color || (window.severityColor ? severityColor(sevLevel) : '#9e9e9e');

  severityPct.textContent = infPct.toFixed(1) + '%';
  severityArc.style.borderColor = sevColor;
  severityPct.style.color = sevColor;

  severityBadge.textContent = sevLevel;
  severityBadge.className = 'severity-badge-large severity-' + sevLevel.toLowerCase();
  severityBadge.style.background = sevColor + '1a';
  severityBadge.style.color      = sevColor;

  severityDesc.textContent = data.severity_description || '';
  if (severityDisc) severityDisc.textContent = data.severity_disclaimer || '';

  // ── Top 5 ──────────────────────────────────────────────────────
  const top5List = document.getElementById('top5List');
  if (data.top5_predictions && top5List) {
    top5List.innerHTML = '';
    data.top5_predictions.forEach(pred => {
      const pct = (parseFloat(pred.confidence) * 100).toFixed(1);
      const label = pred.label.replace(/_/g, ' ').replace(/___/g, ' – ');
      const item = document.createElement('div');
      item.className = 'top5-item';
      item.innerHTML = `
        <span class="top5-label" title="${label}">${label}</span>
        <div class="top5-bar-wrap">
          <div class="top5-bar" style="width:${Math.min(pct,100)}%"></div>
        </div>
        <span class="top5-pct">${pct}%</span>
      `;
      top5List.appendChild(item);
    });
  }

  // ── Disease Info ───────────────────────────────────────────────
  document.getElementById('symptomsText').textContent   = data.symptoms    || 'No symptom data available.';
  document.getElementById('descriptionText').textContent = data.description || 'No description available.';

  // ── Recommendations ────────────────────────────────────────────
  renderList('immediateActionsList', data.immediate_actions || []);
  renderList('preventionList', data.prevention || []);

  const organicCard = document.getElementById('organicCard');
  const organicText = document.getElementById('organicText');
  if (data.organic_options) {
    organicCard.style.display = 'block';
    organicText.textContent = data.organic_options;
  }

  // What to Avoid
  const avoidCard = document.getElementById('avoidCard');
  if (avoidCard && data.what_to_avoid && data.what_to_avoid.length > 0) {
    avoidCard.style.display = 'block';
    renderList('avoidList', data.what_to_avoid);
  }

  // General Tips
  const tipsCard = document.getElementById('tipsCard');
  if (tipsCard && data.general_tips && data.general_tips.length > 0) {
    tipsCard.style.display = 'block';
    renderList('tipsList', data.general_tips);
  }

  // ── Severity-Based Actions ──────────────────────────────────────
  if (data.severity_actions && data.severity_actions.length > 0 && !data.is_healthy) {
    const sevSec = document.getElementById('severityActionsSection');
    const sevLabel = document.getElementById('severityActionsLabel');
    const sevList  = document.getElementById('severityActionsList');
    if (sevSec) {
      sevSec.style.display = 'block';
      if (sevLabel) sevLabel.textContent = data.severity_level || '';
      renderList('severityActionsList', data.severity_actions);
    }
  }

  // ── Field Management ────────────────────────────────────────────
  const fm = data.field_management;
  if (fm && (fm.watering || fm.soil || fm.fertilizer || fm.hygiene)) {
    const fmSec = document.getElementById('fieldMgmtSection');
    if (fmSec) {
      fmSec.style.display = 'block';
      setText('fm_watering_text', fm.watering || '');
      setText('fm_soil_text',     fm.soil     || '');
      setText('fm_fert_text',     fm.fertilizer || '');
      setText('fm_hygiene_text',  fm.hygiene  || '');
    }
  }

  // ── Fungicide Guide ─────────────────────────────────────────────
  const fg = data.fungicide_guide;
  if (fg && (fg.note || (fg.options && fg.options.length > 0))) {
    const fgSec = document.getElementById('fungicideSection');
    if (fgSec) {
      fgSec.style.display = 'block';
      const noteEl = document.getElementById('fungicideNote');
      if (noteEl) noteEl.textContent = fg.note || '';
      if (fg.options && fg.options.length > 0) {
        const tableWrap = document.getElementById('fungicideTableWrap');
        const tbody     = document.getElementById('fungicideTableBody');
        if (tableWrap) tableWrap.style.display = 'block';
        if (tbody) {
          tbody.innerHTML = fg.options.map(o => `
            <tr>
              <td><strong>${o.product || ''}</strong></td>
              <td>${o.type || ''}</td>
              <td>${o.timing || ''}</td>
            </tr>
          `).join('');
        }
      }
    }
  }

  // ── Protect Healthy Plants ──────────────────────────────────────
  if (data.protect_healthy && data.protect_healthy.length > 0 && !data.is_healthy) {
    const phSec = document.getElementById('protectHealthySection');
    if (phSec) {
      phSec.style.display = 'block';
      renderList('protectHealthyList', data.protect_healthy);
    }
  }

  // ── Farmer Advisory ─────────────────────────────────────────────
  if (data.farmer_advisory) {
    const faSec = document.getElementById('farmerAdvisorySection');
    const faText = document.getElementById('farmerAdvisoryText');
    if (faSec) faSec.style.display = 'block';
    if (faText) faText.textContent = data.farmer_advisory;
  }

  // ── Quality Warning Banner ──────────────────────────────────────
  const qualityBanner = document.getElementById('qualityBanner');
  const qualityMsg    = document.getElementById('qualityMsg');
  if (data.quality_warning && qualityBanner) {
    qualityBanner.style.display = 'block';
    if (qualityMsg) qualityMsg.textContent = data.quality_warning;
  }

  // ── Uncertainty Banner ──────────────────────────────────────────
  const uncertaintyBanner = document.getElementById('uncertaintyBanner');
  const uncertaintyMsg    = document.getElementById('uncertaintyMsg');
  const uncertaintyPct    = document.getElementById('uncertaintyPct');
  if (data.is_uncertain && uncertaintyBanner) {
    uncertaintyBanner.style.display = 'block';
    if (uncertaintyMsg) {
      let msg = data.uncertainty_message || '';
      uncertaintyMsg.textContent = msg;
    }
    if (uncertaintyPct) uncertaintyPct.textContent = `Uncertainty: ${data.uncertainty_score || 0}%`;
  }

  // ── Supported Crops Notice ──────────────────────────────────────
  const supportedNotice = document.getElementById('supportedCropsNotice');
  const supportedText   = document.getElementById('supportedCropsText');
  if (data.supported_crops && data.supported_crops.length > 0 && supportedNotice) {
    supportedNotice.style.display = 'block';
    supportedText.textContent =
      `This model was trained on: ${data.supported_crops.join(', ')}. ` +
      `Uploading leaves from other crops will produce uncertain results.`;
  }

  // ── Track Plant Button ──────────────────────────────────────────
  const trackBtn = document.getElementById('trackPlantBtn');
  if (trackBtn) {
    trackBtn.style.display = 'inline-flex';
    trackBtn.addEventListener('click', () => {
      if (window.openTrackModal) window.openTrackModal(data);
    });
  }

  // ── Warnings ───────────────────────────────────────────────────
  if (data.model_warnings && data.model_warnings.length > 0) {
    if (window.showToast) {
      data.model_warnings.forEach(w => showToast(w, 'warning'));
    }
  }

  // ── Guest nudge: show Sign In prompt if result was not saved ───
  if (data.guest_mode) {
    const actionsSection = document.querySelector('.results-actions');
    if (actionsSection) {
      const nudge = document.createElement('div');
      nudge.style.cssText = `
        width:100%; text-align:center; padding:0.75rem 1rem;
        background:rgba(21,61,43,.06); border-radius:10px;
        font-size:0.86rem; color:var(--forest); margin-top:0.5rem;
      `;
      nudge.innerHTML = `
        <i class="fa-solid fa-bookmark" style="margin-right:6px"></i>
        This result was <strong>not saved</strong> (guest mode).
        <a href="/signup" style="color:var(--forest);font-weight:700;margin-left:4px">
          Create a free account
        </a> to save history and track plant health over time.
      `;
      actionsSection.after(nudge);
    }
  }

  // ── PDF Download ───────────────────────────────────────────────
  const downloadBtn = document.getElementById('downloadReportBtn');
  if (downloadBtn) {
    downloadBtn.addEventListener('click', () => {
      downloadReport(data, originalImageSrc);
    });
  }
}

function renderList(elementId, items) {
  const el = document.getElementById(elementId);
  if (!el) return;
  if (!items || items.length === 0) {
    el.innerHTML = '<li>No specific recommendations available.</li>';
    return;
  }
  el.innerHTML = items.map(item => `<li>${item}</li>`).join('');
}

function setText(id, text) {
  const el = document.getElementById(id);
  if (el) el.textContent = text;
}

// ── PDF Report Generation ─────────────────────────────────────────
function downloadReport(data, originalImageSrc) {
  const btn = document.getElementById('downloadReportBtn');
  btn.disabled = true;
  btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Generating...';

  const payload = {
    prediction_data: {
      ...data,
      original_image_b64: originalImageSrc
        ? originalImageSrc.replace(/^data:image\/\w+;base64,/, '')
        : '',
    }
  };

  fetch('/api/generate_report', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  .then(resp => {
    if (!resp.ok) return resp.json().then(e => Promise.reject(e.error));
    return resp.blob();
  })
  .then(blob => {
    const url = URL.createObjectURL(blob);
    const a   = document.createElement('a');
    a.href = url;
    a.download = `LeafTrack_Report_${Date.now()}.pdf`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
    if (window.showToast) showToast('Report downloaded successfully!', 'success');
  })
  .catch(err => {
    if (window.showToast) showToast('Report generation failed: ' + err, 'error');
  })
  .finally(() => {
    btn.disabled = false;
    btn.innerHTML = '<i class="fa-solid fa-file-pdf"></i> Download Report (PDF)';
  });
}
