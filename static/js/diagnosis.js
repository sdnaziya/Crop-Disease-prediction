/**
 * LeafTrack-SG – Diagnosis Studio JavaScript
 * Handles image upload, preview, validation and AI prediction pipeline.
 */

const dropZone    = document.getElementById('dropZone');
const fileInput   = document.getElementById('fileInput');
const browseBtn   = document.getElementById('browseBtn');
const dropIdle    = document.getElementById('dropIdle');
const dropPreview = document.getElementById('dropPreview');
const previewImg  = document.getElementById('previewImg');
const imageInfo   = document.getElementById('imageInfo');
const removeBtn   = document.getElementById('removeBtn');
const analyseBtn  = document.getElementById('analyseBtn');
const validationMsg = document.getElementById('validationMsg');
const statusPanel   = document.getElementById('statusPanel');
const loadingCard   = document.getElementById('loadingCard');
const modelWarning  = document.getElementById('modelWarning');
const modelWarningMsg = document.getElementById('modelWarningMsg');

let selectedFile = null;

// ── Check model status on page load ──────────────────────────────
fetch('/api/health')
  .then(r => r.json())
  .then(data => {
    if (data.classifier_model !== 'ready') {
      modelWarning.style.display = 'block';
      modelWarningMsg.textContent =
        'The AI classifier has not been trained yet. ' +
        'Please follow the training instructions in README.md. ' +
        'You can still upload an image but analysis will fail until models are trained.';
    }
  })
  .catch(() => { /* Server might not be running yet */ });

// ── Browse button ─────────────────────────────────────────────────
browseBtn.addEventListener('click', () => fileInput.click());

// ── File input change ─────────────────────────────────────────────
fileInput.addEventListener('change', (e) => {
  if (e.target.files.length > 0) {
    handleFile(e.target.files[0]);
  }
});

// ── Drag & Drop ───────────────────────────────────────────────────
dropZone.addEventListener('dragover', (e) => {
  e.preventDefault();
  dropZone.classList.add('drag-over');
});
dropZone.addEventListener('dragleave', () => {
  dropZone.classList.remove('drag-over');
});
dropZone.addEventListener('drop', (e) => {
  e.preventDefault();
  dropZone.classList.remove('drag-over');
  const files = e.dataTransfer.files;
  if (files.length > 0) handleFile(files[0]);
});

// ── Click on drop zone (not on button) ───────────────────────────
dropZone.addEventListener('click', (e) => {
  if (e.target === dropZone || e.target === dropIdle) {
    fileInput.click();
  }
});

// ── Remove image ──────────────────────────────────────────────────
removeBtn.addEventListener('click', () => {
  selectedFile = null;
  fileInput.value = '';
  dropIdle.style.display = 'flex';
  dropPreview.style.display = 'none';
  analyseBtn.disabled = true;
  hideValidation();
});

// ── Analyse button ────────────────────────────────────────────────
analyseBtn.addEventListener('click', () => {
  if (!selectedFile) return;
  runPrediction(selectedFile);
});

// ── Handle file selection ─────────────────────────────────────────
function handleFile(file) {
  hideValidation();

  // Validate type
  const allowed = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp', 'image/bmp'];
  if (!allowed.includes(file.type)) {
    showValidation('Unsupported file type. Please upload a JPG, PNG, WebP or BMP image.');
    return;
  }

  // Validate size (10 MB)
  if (file.size > 10 * 1024 * 1024) {
    showValidation('File is too large. Maximum allowed size is 10 MB.');
    return;
  }

  selectedFile = file;
  analyseBtn.disabled = false;

  // Show preview
  const reader = new FileReader();
  reader.onload = (e) => {
    previewImg.src = e.target.result;
    dropIdle.style.display = 'none';
    dropPreview.style.display = 'flex';

    // Show image info
    const img = new Image();
    img.onload = () => {
      imageInfo.textContent =
        `${file.name}  ·  ${img.width}×${img.height}px  ·  ` +
        `${(file.size / 1024).toFixed(1)} KB`;
    };
    img.src = e.target.result;
  };
  reader.readAsDataURL(file);
}

// ── Run AI Prediction ─────────────────────────────────────────────
function runPrediction(file) {
  analyseBtn.disabled = true;
  analyseBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Analysing...';

  // Show loading card
  loadingCard.style.display = 'block';
  document.querySelectorAll('.status-idle-card').forEach(c => c.style.display = 'none');

  animateLoadingSteps();

  const formData = new FormData();
  formData.append('file', file);

  fetch('/api/predict', {
    method: 'POST',
    body: formData,
  })
  .then(async (resp) => {
    const data = await resp.json();
    // 401 = session expired or not logged in
    if (resp.status === 401 || data.login_required) {
      window.location.href = '/login?next=/diagnosis';
      return;
    }
    if (!resp.ok || !data.success) {
      throw new Error(data.error || 'Prediction failed. Please try again.');
    }
    return data;
  })
  .then(data => {
    // Store result for the results page
    sessionStorage.setItem('leaftrackResult', JSON.stringify(data));

    // Also store a preview of the original image
    const reader = new FileReader();
    reader.onload = (e) => {
      sessionStorage.setItem('leaftrackOriginalImage', e.target.result);
      window.location.href = '/results';
    };
    reader.readAsDataURL(file);
  })
  .catch(err => {
    loadingCard.style.display = 'none';
    document.querySelectorAll('.status-idle-card').forEach(c => c.style.display = 'block');
    analyseBtn.disabled = false;
    analyseBtn.innerHTML = '<i class="fa-solid fa-magnifying-glass-chart"></i> Analyse Leaf';
    showValidation(err.message || 'An error occurred. Please check if the server is running.');
    if (window.showToast) showToast(err.message, 'error');
  });
}

// ── Animate loading steps ─────────────────────────────────────────
function animateLoadingSteps() {
  const steps = [
    document.getElementById('lstep1'),
    document.getElementById('lstep2'),
    document.getElementById('lstep3'),
    document.getElementById('lstep4'),
    document.getElementById('lstep5'),
  ];

  // Reset
  steps.forEach(s => { s.classList.remove('active', 'done'); });

  let current = 0;
  const delays = [0, 800, 1800, 3000, 4500];

  delays.forEach((delay, idx) => {
    setTimeout(() => {
      if (steps[idx - 1]) steps[idx - 1].classList.replace('active', 'done');
      if (steps[idx]) steps[idx].classList.add('active');
    }, delay);
  });
}

// ── Helpers ───────────────────────────────────────────────────────
function showValidation(msg) {
  validationMsg.textContent = msg;
  validationMsg.style.display = 'block';
}
function hideValidation() {
  validationMsg.style.display = 'none';
  validationMsg.textContent = '';
}
