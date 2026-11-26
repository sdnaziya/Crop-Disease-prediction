/**
 * LeafTrack-SG – Report Generation JavaScript
 * Handles multi-step form, image upload, AI analysis, and PDF generation.
 */

let currentStep  = 1;
let uploadedFile  = null;
let uploadedImageB64 = null;

document.addEventListener('DOMContentLoaded', () => {
  initStepNavigation();
  initFungicideToggle();
  initUpload();
  initGenerate();
});

/* ═══════════════════════════════════════════════════════════════
   STEP NAVIGATION
   ═══════════════════════════════════════════════════════════════ */

function initStepNavigation() {
  // Step 1 → 2
  document.getElementById('next1')?.addEventListener('click', () => {
    const loc = document.getElementById('farmLocation').value.trim();
    const name = document.getElementById('farmerName').value.trim();
    if (!loc) { showToast('Please enter your farm location.', 'warning'); return; }
    if (!name) { showToast('Please enter your name.', 'warning'); return; }
    goToStep(2);
  });

  // Step 2 → 3
  document.getElementById('next2')?.addEventListener('click', () => {
    const crop = document.getElementById('mainCrop').value;
    if (!crop) { showToast('Please select your main crop.', 'warning'); return; }
    goToStep(3);
  });
  document.getElementById('back2')?.addEventListener('click', () => goToStep(1));

  // Step 3 → 4
  document.getElementById('next3')?.addEventListener('click', () => goToStep(4));
  document.getElementById('back3')?.addEventListener('click', () => goToStep(2));

  // Step 4 back
  document.getElementById('back4')?.addEventListener('click', () => goToStep(3));
}

function goToStep(step) {
  // Hide all steps
  for (let i = 1; i <= 4; i++) {
    const el = document.getElementById(`step${i}`);
    if (el) el.style.display = (i === step) ? 'block' : 'none';
  }

  // Update progress indicator
  document.querySelectorAll('.progress-step').forEach((el, idx) => {
    const circle = el.querySelector('.step-circle');
    const stepNum = idx + 1;
    circle.classList.remove('active', 'completed');
    el.classList.remove('active');
    if (stepNum < step) {
      circle.classList.add('completed');
    } else if (stepNum === step) {
      circle.classList.add('active');
      el.classList.add('active');
    }
  });

  // Update progress lines
  for (let i = 1; i <= 3; i++) {
    const line = document.getElementById(`line${i}`);
    if (line) line.classList.toggle('active', i < step);
  }

  currentStep = step;
}

/* ═══════════════════════════════════════════════════════════════
   FUNGICIDE TOGGLE
   ═══════════════════════════════════════════════════════════════ */

function initFungicideToggle() {
  const yesRadio = document.getElementById('fungYes');
  const noRadio  = document.getElementById('fungNo');
  const productGroup = document.getElementById('fungicideProductGroup');

  const update = () => {
    productGroup.style.display = yesRadio.checked ? 'block' : 'none';
  };
  yesRadio?.addEventListener('change', update);
  noRadio?.addEventListener('change', update);
}

/* ═══════════════════════════════════════════════════════════════
   IMAGE UPLOAD
   ═══════════════════════════════════════════════════════════════ */

function initUpload() {
  const uploadArea  = document.getElementById('reportUpload');
  const fileInput    = document.getElementById('reportFileInput');
  const idle         = document.getElementById('reportUploadIdle');
  const preview      = document.getElementById('reportUploadPreview');
  const previewImg   = document.getElementById('reportPreviewImg');
  const removeBtn    = document.getElementById('reportRemoveBtn');

  // Click to browse
  uploadArea.addEventListener('click', (e) => {
    if (e.target.closest('#reportRemoveBtn')) return;
    fileInput.click();
  });

  // File selected
  fileInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) handleFile(e.target.files[0]);
  });

  // Drag & drop
  uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.classList.add('drag-over');
  });
  uploadArea.addEventListener('dragleave', () => uploadArea.classList.remove('drag-over'));
  uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.classList.remove('drag-over');
    if (e.dataTransfer.files.length > 0) handleFile(e.dataTransfer.files[0]);
  });

  // Remove
  removeBtn.addEventListener('click', (e) => {
    e.stopPropagation();
    uploadedFile = null;
    uploadedImageB64 = null;
    fileInput.value = '';
    idle.style.display = 'flex';
    preview.style.display = 'none';
  });

  function handleFile(file) {
    const allowed = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp', 'image/bmp'];
    if (!allowed.includes(file.type)) {
      showToast('Unsupported file type. Use JPG, PNG, WebP or BMP.', 'error');
      return;
    }
    if (file.size > 10 * 1024 * 1024) {
      showToast('File too large. Maximum 10 MB.', 'error');
      return;
    }

    uploadedFile = file;
    const reader = new FileReader();
    reader.onload = (e) => {
      previewImg.src = e.target.result;
      uploadedImageB64 = e.target.result;
      idle.style.display = 'none';
      preview.style.display = 'flex';
    };
    reader.readAsDataURL(file);
  }
}

/* ═══════════════════════════════════════════════════════════════
   GENERATE REPORT
   ═══════════════════════════════════════════════════════════════ */

function initGenerate() {
  const btn = document.getElementById('generateReportBtn');
  btn?.addEventListener('click', generateReport);
}

async function generateReport() {
  const btn = document.getElementById('generateReportBtn');

  // Validate image upload
  if (!uploadedFile) {
    showToast('Please upload a leaf image for AI analysis.', 'warning');
    return;
  }

  // Collect form data
  const symptoms = [];
  document.querySelectorAll('.symptom-check:checked').forEach(cb => symptoms.push(cb.value));

  const formData = {
    farm_location:      document.getElementById('farmLocation').value.trim(),
    farmer_name:         document.getElementById('farmerName').value.trim(),
    email:               document.getElementById('emailAddr').value.trim(),
    language:            document.getElementById('language').value,
    crop_name:           document.getElementById('mainCrop').value,
    planting_date:       document.getElementById('plantingDate').value,
    farm_size:           document.getElementById('farmSize').value.trim(),
    growth_stage:        document.getElementById('growthStage').value,
    fungicide_used:      document.querySelector('input[name="fungicide"]:checked')?.value || 'Not specified',
    fungicide_product:   document.getElementById('fungicideProduct').value.trim(),
    symptoms:            symptoms,
    additional_description: document.getElementById('additionalDesc').value.trim(),
  };

  // Show loading
  const loading = document.getElementById('reportLoading');
  const loadingText = document.getElementById('reportLoadingText');
  loading.style.display = 'flex';
  btn.disabled = true;

  try {
    // Step 1: Upload image to AI prediction API
    loadingText.textContent = 'Analysing leaf image with AI...';
    const predResult = await runPrediction(uploadedFile);

    // Step 2: Generate PDF with prediction + form data
    loadingText.textContent = 'Generating PDF report...';
    const pdfBlob = await generatePDF(predResult, formData, uploadedImageB64);

    // Step 3: Download
    loadingText.textContent = 'Preparing download...';
    const url = URL.createObjectURL(pdfBlob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `LeafTrack_Crop_Disease_Report.pdf`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);

    showToast('Report generated and downloaded successfully!', 'success');
  } catch (err) {
    showToast('Report generation failed: ' + err.message, 'error');
    console.error(err);
  } finally {
    loading.style.display = 'none';
    btn.disabled = false;
    btn.innerHTML = '<i class="fa-solid fa-file-pdf"></i> Generate Report';
  }
}

async function runPrediction(file) {
  const formData = new FormData();
  formData.append('file', file);

  const resp = await fetch('/api/predict', { method: 'POST', body: formData });
  const data = await resp.json();

  if (!resp.ok || !data.success) {
    throw new Error(data.error || 'AI prediction failed.');
  }

  return data;
}

async function generatePDF(predData, formData, originalImageB64) {
  // Add original image to prediction data
  const fullPredData = {
    ...predData,
    original_image_b64: originalImageB64
      ? originalImageB64.replace(/^data:image\/\w+;base64,/, '')
      : '',
  };

  const resp = await fetch('/api/generate_full_report', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      prediction_data: fullPredData,
      form_data: formData,
    }),
  });

  if (!resp.ok) {
    const err = await resp.json().catch(() => ({}));
    throw new Error(err.error || 'PDF generation failed.');
  }

  return resp.blob();
}
