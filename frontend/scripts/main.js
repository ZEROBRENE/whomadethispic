/**
 * WhoMadeThisPic - Frontend Logic
 */

document.addEventListener('DOMContentLoaded', () => {
    // API Config
    const API_URL = 'http://127.0.0.1:8000';

    // State
    let currentImage = null;
    let analysisResult = null;

    // Elements
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const screenHome = document.getElementById('screen-home');
    const screenAnalysis = document.getElementById('screen-analysis');
    const screenResults = document.getElementById('screen-results');
    const analysisPreview = document.getElementById('analysis-preview');
    const btnBackHome = document.getElementById('btn-back-home');
    const btnViewResults = document.getElementById('btn-view-results');
    const overallSummary = document.getElementById('overall-summary');
    const summaryText = document.getElementById('summary-text');

    // Navigation
    function showScreen(screenId) {
        [screenHome, screenAnalysis, screenResults].forEach(s => s.classList.add('hidden'));
        document.getElementById(`screen-${screenId}`).classList.remove('hidden');
    }

    // File Handling
    dropZone.addEventListener('click', () => fileInput.click());

    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('border-violet-500');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('border-violet-500');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('border-violet-500');
        const files = e.dataTransfer.files;
        if (files.length > 0) handleFile(files[0]);
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) handleFile(e.target.files[0]);
    });

    function handleFile(file) {
        if (!file.type.startsWith('image/')) {
            alert('Please select an image file.');
            return;
        }

        currentImage = file;

        // Show preview
        const reader = new FileReader();
        reader.onload = (e) => {
            analysisPreview.src = e.target.result;
            showScreen('analysis');
            startAnalysis(file);
        };
        reader.readAsDataURL(file);
    }

    // Analysis Logic
    async function startAnalysis(file) {
        // Reset steps
        document.querySelectorAll('.status-indicator').forEach(indicator => {
            indicator.className = 'status-indicator';
        });

        const steps = ['metadata', 'forensics', 'provenance', 'ml'];
        let currentStepIdx = 0;

        function updateStep(step, status) {
            const indicator = document.querySelector(`[data-step="${step}"] .status-indicator`);
            if (indicator) indicator.className = `status-indicator ${status}`;
        }

        // Fake progress through steps while uploading/processing
        const progressInterval = setInterval(() => {
            if (currentStepIdx < steps.length) {
                updateStep(steps[currentStepIdx], 'pending');
            }
        }, 800);

        try {
            const formData = new FormData();
            formData.append('file', file);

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

            // Complete all indicators
            steps.forEach(step => updateStep(step, 'complete'));

            // Show summary
            showSummary(analysisResult);

        } catch (error) {
            clearInterval(progressInterval);
            console.error('Analysis error:', error);
            alert(`Error: ${error.message}`);
            showScreen('home');
        }
    }

    function showSummary(result) {
        overallSummary.classList.remove('hidden');

        const findings = result.metadata_findings.length + result.forensics.length;
        const provenance = result.provenance.active ? 'Valid credentials found.' : 'No C2PA credentials.';

        summaryText.textContent = `Analysis complete for ${result.image_info.filename}. Found ${findings} forensic indicators. ${provenance}`;
    }

    // Results Dashboard
    btnViewResults.addEventListener('click', () => {
        renderResults(analysisResult);
        showScreen('results');
    });

    function renderResults(result) {
        screenResults.innerHTML = `
            <div class="flex items-center space-x-4 mb-12">
                <button id="btn-back-analysis" class="p-2 hover:bg-white/10 rounded-full transition-colors">
                    <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-neutral-400"><line x1="19" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/></svg>
                </button>
                <h2 class="text-3xl font-semibold">Forensic Report</h2>
            </div>

            <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
                <!-- Main Content -->
                <div class="lg:col-span-2 space-y-12">
                    <!-- Evidence Summary -->
                    <section class="space-y-6">
                        <h3 class="text-xl font-medium border-l-2 border-violet-500 pl-4">Evidence Summary</h3>
                        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                            ${[...result.metadata_findings, ...result.forensics].map(finding => `
                                <div class="p-5 bg-white/5 rounded border border-white/5 space-y-2">
                                    <div class="flex justify-between">
                                        <span class="text-violet-400 text-sm font-medium">${finding.title}</span>
                                        <span class="text-[10px] uppercase tracking-widest px-2 py-0.5 rounded bg-white/10 text-neutral-400">${finding.confidence}</span>
                                    </div>
                                    <p class="text-xs text-neutral-300 leading-relaxed">${finding.explanation}</p>
                                </div>
                            `).join('')}
                        </div>
                    </section>

                    <!-- Provenance -->
                    <section class="space-y-6">
                        <h3 class="text-xl font-medium border-l-2 border-violet-500 pl-4">Provenance & C2PA</h3>
                        <div class="p-6 bg-white/5 rounded border border-white/5 space-y-4">
                            <div class="flex items-center space-x-3">
                                <div class="w-2 h-2 rounded-full ${result.provenance.active ? 'bg-green-500' : 'bg-neutral-600'}"></div>
                                <span class="font-medium">${result.provenance.provenance_summary}</span>
                            </div>
                            ${result.provenance.active ? `
                                <div class="text-sm text-neutral-400 bg-black/20 p-4 rounded">
                                    <pre class="whitespace-pre-wrap overflow-auto max-h-48 text-[10px]">${JSON.stringify(result.provenance.manifest, null, 2)}</pre>
                                </div>
                            ` : ''}
                        </div>
                    </section>
                </div>

                <!-- Sidebar Info -->
                <div class="space-y-8">
                    <div class="p-6 bg-graphite rounded-lg border border-white/5 space-y-4">
                        <h4 class="text-xs uppercase tracking-widest text-neutral-500 font-bold">Image Information</h4>
                        <div class="space-y-3 text-sm">
                            <div class="flex justify-between">
                                <span class="text-neutral-500">Filename</span>
                                <span class="text-neutral-200">${result.image_info.filename}</span>
                            </div>
                            <div class="flex justify-between">
                                <span class="text-neutral-500">Format</span>
                                <span class="text-neutral-200">${result.image_info.format}</span>
                            </div>
                            <div class="flex justify-between">
                                <span class="text-neutral-500">Dimensions</span>
                                <span class="text-neutral-200">${result.image_info.dimensions.width} x ${result.image_info.dimensions.height}</span>
                            </div>
                            <div class="flex justify-between">
                                <span class="text-neutral-500">Size</span>
                                <span class="text-neutral-200">${(result.image_info.size_bytes / 1024).toFixed(1)} KB</span>
                            </div>
                        </div>
                    </div>

                    <div class="p-6 bg-graphite rounded-lg border border-white/5 space-y-4">
                        <h4 class="text-xs uppercase tracking-widest text-neutral-500 font-bold">ML Detection</h4>
                        <div class="space-y-2">
                            <p class="text-sm text-neutral-300">${result.ml_detection.interpretation}</p>
                            <p class="text-[10px] text-neutral-500 italic">${result.ml_detection.limitations}</p>
                        </div>
                    </div>
                </div>
            </div>
        `;

        document.getElementById('btn-back-analysis').addEventListener('click', () => showScreen('analysis'));
    }

    btnBackHome.addEventListener('click', () => showScreen('home'));

    // Check backend health
    async function checkHealth() {
        try {
            const response = await fetch(`${API_URL}/health`);
            const data = await response.json();
            console.log('Backend connected:', data);
        } catch (e) {
            console.warn('Backend not reachable. Ensure FastAPI is running on port 8000.');
        }
    }

    checkHealth();
});
