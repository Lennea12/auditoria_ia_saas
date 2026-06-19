const textInput = document.getElementById('textInput');
const documentType = document.getElementById('documentType');
const standard = document.getElementById('standard');
const analyzeBtn = document.getElementById('analyzeBtn');
const sampleBtn = document.getElementById('sampleBtn');
const counter = document.getElementById('counter');

const emptyState = document.getElementById('emptyState');
const loadingState = document.getElementById('loadingState');
const results = document.getElementById('results');
const modeBadge = document.getElementById('modeBadge');

textInput.addEventListener('input', () => {
  counter.textContent = `${textInput.value.length} caracteres`;
});

sampleBtn.addEventListener('click', () => {
  documentType.value = 'legal';
  standard.value = 'Cláusulas de riesgo, claridad contractual y cumplimiento básico';
  textInput.value = `Contrato de prestación de servicios celebrado entre la Empresa Alfa y el proveedor Beta. El proveedor se obliga a entregar los servicios de consultoría tecnológica en un plazo de 30 días naturales. En caso de incumplimiento, podrá existir penalización económica y rescisión del contrato. Las partes aceptan mantener confidencialidad sobre toda información técnica y comercial. El documento no especifica el procedimiento de solución de controversias ni la jurisdicción aplicable. Tampoco se incluye un apartado claro de firmas, responsables, fechas de revisión o anexos técnicos.`;
  counter.textContent = `${textInput.value.length} caracteres`;
});

analyzeBtn.addEventListener('click', async () => {
  const text = textInput.value.trim();
  if (text.length < 30) {
    alert('Escribe al menos 30 caracteres para analizar.');
    return;
  }

  setLoading(true);
  try {
    const response = await fetch('/api/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        text,
        document_type: documentType.value,
        standard: standard.value
      })
    });

    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Error al analizar');

    renderResults(data);
    await loadHistory();
  } catch (error) {
    alert(error.message);
  } finally {
    setLoading(false);
  }
});

function setLoading(isLoading) {
  analyzeBtn.disabled = isLoading;
  analyzeBtn.textContent = isLoading ? 'Analizando...' : 'Auditar con IA';
  emptyState.classList.add('d-none');
  loadingState.classList.toggle('d-none', !isLoading);
  if (isLoading) results.classList.add('d-none');
}

function renderResults(data) {
  results.classList.remove('d-none');
  emptyState.classList.add('d-none');
  loadingState.classList.add('d-none');

  document.getElementById('scoreValue').textContent = data.score ?? 0;
  document.getElementById('riskValue').textContent = data.risk_level ?? '-';
  document.getElementById('auditId').textContent = `Auditoría #${data.audit_id}`;
  document.getElementById('summaryText').textContent = data.summary || 'Sin resumen.';
  modeBadge.textContent = data.mode === 'gemini' ? 'IA real: Gemini' : 'Modo demo';
  modeBadge.className = data.mode === 'gemini' ? 'badge rounded-pill text-bg-success' : 'badge rounded-pill text-bg-warning';

  renderChart(data.metrics || {});
  renderFindings(data.findings || []);
  renderRecommendations(data.recommendations || []);
}

function renderFindings(findings) {
  const container = document.getElementById('findingsList');
  container.innerHTML = '';
  findings.forEach(item => {
    const severity = (item.severity || 'Baja').toLowerCase();
    const div = document.createElement('div');
    div.className = 'item-card';
    div.innerHTML = `
      <span class="severity sev-${severity}">${item.severity || 'Baja'}</span>
      <strong>${escapeHtml(item.title || 'Hallazgo')}</strong>
      <p>${escapeHtml(item.detail || '')}</p>
    `;
    container.appendChild(div);
  });
}

function renderRecommendations(recommendations) {
  const container = document.getElementById('recommendationsList');
  container.innerHTML = '';
  recommendations.forEach((text, index) => {
    const div = document.createElement('div');
    div.className = 'item-card';
    div.innerHTML = `<strong>Recomendación ${index + 1}</strong><p>${escapeHtml(text)}</p>`;
    container.appendChild(div);
  });
}

function renderChart(metrics) {
  const canvas = document.getElementById('chart');
  const ctx = canvas.getContext('2d');
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  const labels = [
    ['Claridad', metrics.clarity ?? 0],
    ['Cumplimiento', metrics.compliance ?? 0],
    ['Riesgo legal', metrics.legal_risk ?? 0],
    ['Estilo', metrics.style ?? 0]
  ];

  const maxWidth = canvas.width - 220;
  const startX = 150;
  const startY = 45;
  const barHeight = 34;
  const gap = 34;

  ctx.font = '18px system-ui';
  ctx.fillStyle = '#edf3ff';
  labels.forEach(([label, value], i) => {
    const y = startY + i * (barHeight + gap);
    const width = Math.max(8, (Number(value) / 100) * maxWidth);

    ctx.fillStyle = '#9aa8c7';
    ctx.fillText(label, 18, y + 24);

    const gradient = ctx.createLinearGradient(startX, 0, startX + maxWidth, 0);
    gradient.addColorStop(0, '#6d5dfc');
    gradient.addColorStop(1, '#00d4ff');

    roundRect(ctx, startX, y, maxWidth, barHeight, 14, 'rgba(255,255,255,.08)');
    roundRect(ctx, startX, y, width, barHeight, 14, gradient);

    ctx.fillStyle = '#edf3ff';
    ctx.fillText(`${value}/100`, startX + maxWidth + 22, y + 24);
  });
}

function roundRect(ctx, x, y, w, h, r, fill) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
  ctx.fillStyle = fill;
  ctx.fill();
}

async function loadHistory() {
  const response = await fetch('/api/history');
  const items = await response.json();
  const container = document.getElementById('historyList');
  container.innerHTML = '';
  items.forEach(item => {
    const row = document.createElement('div');
    row.className = 'history-row';
    row.innerHTML = `
      <span>#${item.id}</span>
      <span>${escapeHtml(item.document_type)}</span>
      <span>${item.score}/100</span>
      <span>${escapeHtml(item.risk_level)}</span>
    `;
    container.appendChild(row);
  });
}

function escapeHtml(value) {
  return String(value)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#039;');
}
