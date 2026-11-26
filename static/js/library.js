/**
 * LeafTrack-SG – Disease Library JavaScript
 * Loads, searches, and filters the disease library.
 */

let allDiseases = [];

document.addEventListener('DOMContentLoaded', () => {
  loadLibrary();

  document.getElementById('searchInput')?.addEventListener('input', filterLibrary);
});

function loadLibrary() {
  fetch('/api/diseases')
    .then(r => r.json())
    .then(data => {
      if (!data.success) throw new Error('Could not load disease library.');
      allDiseases = data.diseases || [];
      buildCropFilters();
      renderLibrary(allDiseases);
      updateStats(allDiseases.length);
    })
    .catch(err => {
      document.getElementById('diseaseGrid').innerHTML = `
        <div style="grid-column:1/-1; text-align:center; color:var(--gray-500); padding:3rem;">
          <i class="fa-solid fa-triangle-exclamation" style="font-size:2rem; margin-bottom:1rem;"></i>
          <p>Could not load disease library. Make sure the Flask server is running.</p>
        </div>
      `;
    });
}

function buildCropFilters() {
  const crops = [...new Set(allDiseases.map(d => d.crop_name))].sort();
  const group = document.getElementById('cropFilterGroup');
  if (!group) return;

  crops.forEach(crop => {
    const btn = document.createElement('button');
    btn.className = 'filter-btn';
    btn.setAttribute('data-crop', crop);
    btn.textContent = crop;
    btn.addEventListener('click', () => {
      group.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      filterLibrary();
    });
    group.appendChild(btn);
  });

  // All Crops button event
  group.querySelector('[data-crop="all"]')?.addEventListener('click', () => {
    group.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
    group.querySelector('[data-crop="all"]').classList.add('active');
    filterLibrary();
  });
}

function filterLibrary() {
  const query = (document.getElementById('searchInput')?.value || '').toLowerCase().trim();
  const activeCrop = document.querySelector('.filter-btn.active')?.getAttribute('data-crop') || 'all';

  let filtered = allDiseases;

  // Crop filter
  if (activeCrop !== 'all') {
    filtered = filtered.filter(d => d.crop_name === activeCrop);
  }

  // Search filter
  if (query) {
    filtered = filtered.filter(d =>
      (d.disease_name  || '').toLowerCase().includes(query) ||
      (d.crop_name     || '').toLowerCase().includes(query) ||
      (d.symptoms      || '').toLowerCase().includes(query) ||
      (d.description   || '').toLowerCase().includes(query) ||
      (d.prevention    || '').toLowerCase().includes(query)
    );
  }

  renderLibrary(filtered);
  updateStats(filtered.length);

  const noRes = document.getElementById('noLibraryResults');
  if (noRes) noRes.style.display = filtered.length === 0 ? 'block' : 'none';
}

function renderLibrary(diseases) {
  const grid = document.getElementById('diseaseGrid');
  if (!grid) return;

  if (diseases.length === 0) {
    grid.innerHTML = '';
    return;
  }

  grid.innerHTML = diseases.map(d => {
    const isHealthy = (d.disease_name || '').toLowerCase().includes('healthy');
    return `
      <div class="disease-card" data-id="${d.id}" onclick="openModal(${d.id})">
        <div class="disease-card-top">
          <span class="disease-crop-tag">${d.crop_name || 'Unknown'}</span>
          <div class="disease-card-name">${d.disease_name || 'Unknown Disease'}</div>
        </div>
        <div class="disease-card-body">
          <p class="disease-card-symptoms">${d.symptoms || 'No symptom description available.'}</p>
        </div>
        <div class="disease-card-footer">
          <span class="disease-card-link">
            <i class="fa-solid fa-arrow-right"></i> View Details
          </span>
          <span class="disease-crop-tag">${isHealthy ? '✓ Healthy' : '⚠ Disease'}</span>
        </div>
      </div>
    `;
  }).join('');
}

function updateStats(count) {
  const el = document.getElementById('diseaseCount');
  if (el) el.textContent = `Showing ${count} disease${count !== 1 ? 's' : ''}`;
}

// ── Modal ──────────────────────────────────────────────────────────
function openModal(id) {
  const disease = allDiseases.find(d => d.id === id);
  if (!disease) return;

  document.getElementById('modalCropTag').textContent     = disease.crop_name || '';
  document.getElementById('modalDiseaseName').textContent  = disease.disease_name || '';
  document.getElementById('modalSymptoms').textContent     = disease.symptoms    || 'No data.';
  document.getElementById('modalDescription').textContent  = disease.description || 'No data.';
  document.getElementById('modalPrevention').textContent   = disease.prevention  || 'No data.';

  const overlay = document.getElementById('modalOverlay');
  overlay.style.display = 'flex';
  document.body.style.overflow = 'hidden';
}

// Close modal
document.getElementById('modalClose')?.addEventListener('click', closeModal);
document.getElementById('modalCloseBtn')?.addEventListener('click', closeModal);
document.getElementById('modalOverlay')?.addEventListener('click', (e) => {
  if (e.target === document.getElementById('modalOverlay')) closeModal();
});

function closeModal() {
  document.getElementById('modalOverlay').style.display = 'none';
  document.body.style.overflow = '';
}

// Escape key
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') closeModal();
});
