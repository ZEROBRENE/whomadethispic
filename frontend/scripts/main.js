/**
 * WhoMadeThisPic - Frontend Logic
 * Modernized Windows 95 Desktop Utility UI
 */

document.addEventListener('DOMContentLoaded', () => {
    const API_URL = 'http://127.0.0.1:8000';

    let currentImage = null;
    let analysisResult = null;
    let settings = { telemetry: false, pdfExport: 'summary' };

    // Elements
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const screens = {
        home: document.getElementById('screen-home'),
        analysis: document.getElementById('screen-analysis'),
        results: document.getElementById('screen-results'),
        about: document.getElementById('screen-about'),
        settings: document.getElementById('screen-settings')
    };

    // Navigation
    function showScreen(screenId) {
        Object.values(screens).forEach(s => s.classList.remove('active'));
        Object.values(screens).forEach(s => s.classList.add('hidden'));
        if (screens[screenId]) {
            screens[screenId].classList.remove('hidden');
            screens[screenId].classList.add('active');
        }
        // Update tabs
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.page === screenId);
        });
    }

    // Wire up all navigation buttons
    document.querySelectorAll('[data-page]').forEach(btn => {
        btn.addEventListener('click', () => showScreen(btn.dataset.page));
    });

    // File Handling
    dropZone.addEventListener('click', () => fileInput.click());

    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('dragover');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        const files = e.dataTransfer.files;
        if (files.length > 0) handleFile(files[0]);
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) handleFile(e.target.files[0]);
    });

    // Ctrl+V paste support
    document.addEventListener('paste', (e) => {
        const items = e.clipboardData?.items;
        if (!items) return;
        for (const item of items) {
            if (item.type.startsWith('image/')) {
                const file = item.getAsFile();
                if (file) handleFile(file);
                break;
            }
        }
    });

    function handleFile(file) {
        if (!file.type.startsWith('image/')) {
            alert('Please select an image file.');
            return;
        }
        currentImage = file;
        const reader = new FileReader();
        reader.onload = (e) => {
            document.getElementById('analysis-preview').src = e.target.result;
            showScreen('analysis');
            startAnalysis(file);
        };
        reader.readAsDataURL(file);
    }

    // Analysis Logic
    async function startAnalysis(file) {
        const steps = ['metadata', 'forensics', 'provenance', 'ml'];
        const progressSegments = document.querySelectorAll('.progress-segment');
        const progressLabel = document.getElementById('progress-label');

        // Reset
        document.querySelectorAll('.step-status').forEach(s => {
            s.className = 'step-status pending';
            s.textContent = '●';
        });
        progressSegments.forEach(s => s.classList.remove('filled'));
        document.getElementById('overall-summary').classList.add('hidden');

        let progress = 0;
        const progressInterval = setInterval(() => {
            if (progress < progressSegments.length) {
                progressSegments[progress].classList.add('filled');
                progress++;
            }
        }, 300);

        try {
            const formData = new FormData();
            formData.append('file', file);

            progressLabel.textContent = 'Uploading image...';

            const response = await fetch(`${API_URL}/analyze`, {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.detail || 'Analysis failed');
            }

            analysisResult = await response.json();
            clearInterval(progressInterval);

            // Fill all progress segments
            progressSegments.forEach(s => s.classList.add('filled'));
            progressLabel.textContent = 'Analysis complete.';

            // Complete all step indicators
            steps.forEach(step => {
                const status = document.querySelector(`[data-step="${step}"] .step-status`);
                if (status) {
                    status.className = 'step-status complete';
                    status.textContent = '✓';
                }
            });

            showSummary(analysisResult);

        } catch (error) {
            clearInterval(progressInterval);
            console.error('Analysis error:', error);
            alert(`Error: ${error.message}`);
            showScreen('home');
        }
    }

    function showSummary(result) {
        const overallSummary = document.getElementById('overall-summary');
        const summaryText = document.getElementById('summary-text');
        overallSummary.classList.remove('hidden');

        const findings = result.metadata_findings.length + result.forensics.length;
        const provenance = result.provenance.active ? 'Valid credentials found.' : 'No C2PA credentials.';
        summaryText.textContent = `Analysis complete for ${result.image_info.filename}. Found ${findings} forensic indicators. ${provenance}`;
    }

    // Results Dashboard
    document.getElementById('btn-view-results').addEventListener('click', () => {
        renderResults(analysisResult);
        showScreen('results');
    });

    document.getElementById('btn-back-home').addEventListener('click', () => showScreen('home'));

    function renderResults(result) {
        const aiScore = computeAiScore(result);
        const verdict = getVerdict(aiScore);

        const allFindings = [...result.metadata_findings, ...result.forensics];

        const container = document.getElementById('screen-results');
        container.innerHTML = `
            <div class="results-container">
                <div class="results-header">
                    <button class="beveled-btn" onclick="showScreen('analysis')">← Back</button>
                    <h2 class="results-title">Forensic Report</h2>
                    <button class="beveled-btn primary" id="btn-export-pdf">📄 Export Report (PDF)</button>
                </div>

                <div class="results-grid">
                    <!-- Main Content -->
                    <div>
                        <!-- AI Verdict -->
                        <div class="results-section">
                            <div class="section-title">AI Detection Verdict</div>
                            <div style="text-align: center; padding: 16px;">
                                <div class="ai-percentage ${verdict}">${aiScore}%</div>
                                <div style="font-size: 12px; color: var(--color-mute); margin-bottom: 8px;">AI Likelihood</div>
                                <span class="verdict-large ${verdict}">${verdict.toUpperCase()}</span>
                                <div style="font-size: 11px; color: var(--color-mute); margin-top: 8px;">
                                    ${verdict === 'low' ? 'Likely authentic image' : verdict === 'medium' ? 'Uncertain — manual review recommended' : 'High likelihood of AI generation'}
                                </div>
                            </div>
                        </div>

                        <!-- Evidence Summary -->
                        <div class="results-section">
                            <div class="section-title">Detection Signals</div>
                            <div class="evidence-grid">
                                ${allFindings.map(finding => `
                                    <div class="evidence-card">
                                        <div class="evidence-title">${finding.title}</div>
                                        <p class="evidence-text">${finding.explanation}</p>
                                        <div class="evidence-confidence">Confidence: ${finding.confidence}</div>
                                    </div>
                                `).join('')}
                            </div>
                        </div>

                        <!-- Provenance -->
                        <div class="results-section">
                            <div class="section-title">Provenance & C2PA</div>
                            <div class="sunken-panel">
                                <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                                    <div style="width: 8px; height: 8px; border-radius: 50%; background: ${result.provenance.active ? 'var(--color-accent-green)' : 'var(--win-dark)'};"></div>
                                    <span style="font-size: 13px; font-weight: 600;">${result.provenance.provenance_summary}</span>
                                </div>
                                ${result.provenance.active ? `
                                    <div style="background: var(--color-surface-soft); padding: 8px; border: 1px solid var(--win-dark); max-height: 150px; overflow: auto;">
                                        <pre style="font-size: 10px; font-family: var(--font-mono); margin: 0; white-space: pre-wrap;">${JSON.stringify(result.provenance.manifest, null, 2)}</pre>
                                    </div>
                                ` : ''}
                            </div>
                        </div>
                    </div>

                    <!-- Sidebar -->
                    <div>
                        <div class="sidebar-card">
                            <div class="sidebar-title">Image Information</div>
                            <div class="sidebar-row">
                                <span class="sidebar-label">Filename</span>
                                <span class="sidebar-value">${result.image_info.filename}</span>
                            </div>
                            <div class="sidebar-row">
                                <span class="sidebar-label">Format</span>
                                <span class="sidebar-value">${result.image_info.format}</span>
                            </div>
                            <div class="sidebar-row">
                                <span class="sidebar-label">Dimensions</span>
                                <span class="sidebar-value">${result.image_info.dimensions.width} × ${result.image_info.dimensions.height}</span>
                            </div>
                            <div class="sidebar-row">
                                <span class="sidebar-label">Size</span>
                                <span class="sidebar-value">${(result.image_info.size_bytes / 1024).toFixed(1)} KB</span>
                            </div>
                        </div>

                        <div class="sidebar-card">
                            <div class="sidebar-title">ML Detection</div>
                            <p style="font-size: 12px; color: var(--color-body); margin: 0 0 4px;">${result.ml_detection.interpretation}</p>
                            <p style="font-size: 10px; color: var(--color-mute); font-style: italic; margin: 0;">${result.ml_detection.limitations}</p>
                        </div>

                        <div class="sidebar-card">
                            <div class="sidebar-title">Export</div>
                            <button class="beveled-btn primary full-width" id="btn-export-pdf-2">📄 Export PDF</button>
                        </div>
                    </div>
                </div>
            </div>
        `;

        // Wire up PDF export buttons
        ['btn-export-pdf', 'btn-export-pdf-2'].forEach(id => {
            const btn = document.getElementById(id);
            if (btn) btn.addEventListener('click', () => exportPdf(result));
        });
    }

    function computeAiScore(result) {
        // Heuristic: count high-confidence forensic findings
        const findings = [...result.metadata_findings, ...result.forensics];
        let score = 20; // base
        findings.forEach(f => {
            if (f.confidence === 'high') score += 25;
            else if (f.confidence === 'medium') score += 12;
            else if (f.confidence === 'informational') score += 3;
        });
        // Missing metadata nudges up
        const noExif = result.metadata_findings.some(f => f.title.includes('No EXIF'));
        if (noExif) score += 8;
        return Math.min(99, Math.max(1, score));
    }

    function getVerdict(score) {
        if (score < 35) return 'low';
        if (score < 65) return 'medium';
        return 'high';
    }

    async function exportPdf(result) {
        try {
            const aiScore = computeAiScore(result);
            const verdict = getVerdict(aiScore);
            const response = await fetch(`${API_URL}/export/pdf`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ result, ai_score: aiScore, verdict })
            });
            if (!response.ok) throw new Error('PDF export failed');
            const blob = await response.blob();
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `whomadethispic_report_${Date.now()}.pdf`;
            a.click();
            URL.revokeObjectURL(url);
        } catch (e) {
            alert('PDF export error: ' + e.message);
        }
    }

    // Settings
    window.saveSettings = function() {
        settings.telemetry = document.getElementById('toggle-telemetry').checked;
        settings.pdfExport = document.getElementById('pdf-export-option').value;
        localStorage.setItem('wftp_settings', JSON.stringify(settings));
        showScreen('home');
    };

    // Load settings
    try {
        const saved = localStorage.getItem('wftp_settings');
        if (saved) {
            settings = JSON.parse(saved);
            document.getElementById('toggle-telemetry').checked = settings.telemetry || false;
            document.getElementById('pdf-export-option').value = settings.pdfExport || 'summary';
        }
    } catch (e) {}

    // Clock
    function updateClock() {
        const now = new Date();
        const timeStr = now.toLocaleTimeString('en-US', { hour12: false });
        const shortTime = now.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
        document.getElementById('clock').textContent = timeStr;
        document.getElementById('tray-clock').textContent = shortTime;
    }
    setInterval(updateClock, 1000);
    updateClock();

    // Health check
    async function checkHealth() {
        try {
            const response = await fetch(`${API_URL}/health`);
            const data = await response.json();
            console.log('Backend connected:', data);
            document.querySelector('.status-item').textContent = 'Ready — Backend connected';
        } catch (e) {
            console.warn('Backend not reachable.');
            document.querySelector('.status-item').textContent = 'Backend not reachable';
        }
    }
    checkHealth();
});
