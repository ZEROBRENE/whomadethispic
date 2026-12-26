/** WhoMadeThisPic frontend logic. */
(() => {
    // Same origin when served by the backend; fixed address when opened from disk
    const API = location.protocol.startsWith('http') ? '' : 'http://127.0.0.1:8000';
    const $ = (id) => document.getElementById(id);
    // Filenames and metadata come from untrusted images: always escape
    const esc = (v) => String(v ?? '').replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
    let previewUrl = null;
    let busy = false;

    function show(name) {
        document.querySelectorAll('.screen').forEach((s) => { s.hidden = s.id !== `screen-${name}`; });
        $('app-window').hidden = false;
        $('btn-task').classList.add('pressed');
        $('viewer').hidden = true;
    }

    function alertBox(message) {
        $('dialog-text').textContent = message;
        $('dialog').hidden = false;
        $('dialog-ok').focus();
    }

    const openPicker = () => $('file-input').click();

    async function openViewer(kind, name) {
        $('viewer-title').textContent = name;
        $('viewer-text').textContent = 'Opening…';
        $('viewer').hidden = false;
        $('viewer-close').focus();
        try {
            const response = await fetch(`${API}/repo/${kind}/${encodeURIComponent(name)}`);
            if (!response.ok) throw new Error();
            const data = await response.json();
            $('viewer-title').textContent = data.name;
            $('viewer-text').textContent = data.text;
        } catch {
            $('viewer-text').textContent = 'Could not open this. Start the app with launch.bat.';
        }
    }

    async function analyze(file) {
        if (busy) return;
        if (!file.type.startsWith('image/')) return alertBox('Please choose a PNG, JPG or WEBP image.');
        busy = true;
        if (previewUrl) URL.revokeObjectURL(previewUrl);
        previewUrl = URL.createObjectURL(file);
        $('preview').src = previewUrl;
        $('working-text').textContent = `Inspecting ${file.name}…`;
        $('status').textContent = 'Working…';
        show('working');
        try {
            const body = new FormData();
            body.append('file', file);
            const response = await fetch(`${API}/analyze`, { method: 'POST', body });
            const data = await response.json();
            if (!response.ok) throw new Error(data.detail || 'Analysis failed');
            render(data);
            show('results');
            $('status').textContent = `Done: ${file.name}`;
        } catch (error) {
            show('home');
            $('status').textContent = 'Ready';
            alertBox(error instanceof TypeError
                ? 'Cannot reach the local server. Start the app with launch.bat.'
                : error.message);
        } finally {
            busy = false;
        }
    }

    const rows = (pairs) => `<table>${pairs.map(([k, v]) => `<tr><th>${esc(k)}</th><td>${esc(v)}</td></tr>`).join('')}</table>`;

    function render(result) {
        const { verdict, image_info: info, provenance, metadata } = result;
        const signals = [...result.metadata_findings, ...result.forensics];
        const exif = Object.entries(metadata.exif || {})
            .map(([k, v]) => [k, typeof v === 'object' ? JSON.stringify(v) : v]);
        const tabs = {
            Signals: signals.map((f) => `<div class="signal"><b>${esc(f.title)}</b><p>${esc(f.explanation)}</p></div>`).join(''),
            Metadata: exif.length ? rows(exif) : '<p>This file has no EXIF metadata.</p>',
            Credentials: `<p><b>${esc(provenance.provenance_summary)}</b></p>` +
                (provenance.manifest ? `<pre>${esc(JSON.stringify(provenance.manifest, null, 2))}</pre>` : ''),
        };

        $('screen-results').innerHTML = `
            <div class="results">
                <aside class="shot">
                    <img src="${previewUrl}" alt="Inspected image">
                    ${rows([['File', info.filename], ['Format', info.format],
                        ['Size', `${info.dimensions.width} × ${info.dimensions.height}`],
                        ['Weight', `${(info.size_bytes / 1024).toFixed(1)} KB`]])}
                    <button class="btn primary" id="btn-pdf">Save PDF report</button>
                    <button class="btn" data-action="open">Inspect another…</button>
                </aside>
                <div>
                    <div class="verdict ${esc(verdict.code)}">
                        <small>Verdict · evidence strength: ${esc(verdict.strength)}</small>
                        <h2>${esc(verdict.label)}</h2>
                        <p>${esc(verdict.summary)}</p>
                        <ul>${verdict.reasons.map((r) => `<li>${esc(r)}</li>`).join('')}</ul>
                    </div>
                    <div class="tabs" role="tablist">
                        ${Object.keys(tabs).map((t, i) => `<button role="tab" data-tab="${t}" aria-selected="${!i}">${t}</button>`).join('')}
                    </div>
                    <div class="panel" id="panel">${tabs.Signals}</div>
                </div>
            </div>`;

        $('screen-results').querySelectorAll('[data-tab]').forEach((button) => {
            button.onclick = () => {
                $('screen-results').querySelectorAll('[data-tab]').forEach((b) => b.setAttribute('aria-selected', b === button));
                $('panel').innerHTML = tabs[button.dataset.tab];
            };
        });
        $('btn-pdf').onclick = () => savePdf(result);
    }

    async function savePdf(result) {
        const button = $('btn-pdf');
        button.disabled = true;
        button.textContent = 'Creating PDF…';
        try {
            const response = await fetch(`${API}/export/pdf`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ result, detail: $('set-pdf').value }),
            });
            if (!response.ok) throw new Error((await response.json()).detail);
            const link = document.createElement('a');
            link.href = URL.createObjectURL(await response.blob());
            link.download = `${result.image_info.filename.replace(/\.[^.]+$/, '')}-report.pdf`;
            document.body.appendChild(link);
            link.click();
            link.remove();
            // Revoking at once can cancel the download in some browsers
            setTimeout(() => URL.revokeObjectURL(link.href), 30000);
            $('status').textContent = 'PDF saved to your Downloads folder';
        } catch (error) {
            alertBox(`PDF export failed: ${error.message}`);
        } finally {
            button.disabled = false;
            button.textContent = 'Save PDF report';
        }
    }

    document.addEventListener('click', (e) => {
        const target = e.target.closest('[data-page], [data-action="open"]');
        if (target) target.dataset.page ? show(target.dataset.page) : openPicker();
        const item = e.target.closest('[data-file], [data-folder]');
        if (item) openViewer(item.dataset.file ? 'file' : 'folder', item.dataset.file || item.dataset.folder);
    });
    $('drop-zone').onclick = openPicker;
    $('drop-zone').onkeydown = (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openPicker(); } };
    $('file-input').onchange = (e) => { if (e.target.files[0]) analyze(e.target.files[0]); e.target.value = ''; };
    // Accept drops anywhere so a near miss does not navigate away from the app
    document.addEventListener('dragover', (e) => { e.preventDefault(); $('drop-zone').classList.add('over'); });
    document.addEventListener('dragleave', (e) => { if (!e.relatedTarget) $('drop-zone').classList.remove('over'); });
    document.addEventListener('drop', (e) => {
        e.preventDefault();
        $('drop-zone').classList.remove('over');
        if (e.dataTransfer.files[0]) analyze(e.dataTransfer.files[0]);
    });
    document.addEventListener('paste', (e) => {
        const item = [...(e.clipboardData?.items || [])].find((i) => i.type.startsWith('image/'));
        if (item) analyze(item.getAsFile());
    });

    $('viewer-close').onclick = () => { $('viewer').hidden = true; };
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape') $('viewer').hidden = true; });
    const toggleWindow = () => {
        const win = $('app-window');
        win.hidden = !win.hidden;
        $('btn-task').classList.toggle('pressed', !win.hidden);
    };
    $('btn-task').onclick = toggleWindow;
    $('btn-min').onclick = toggleWindow;
    $('btn-close').onclick = () => { show('home'); $('status').textContent = 'Ready'; toggleWindow(); };
    $('btn-max').onclick = () => $('app-window').classList.toggle('max');
    $('title-bar').ondblclick = () => $('app-window').classList.toggle('max');
    $('dialog-ok').onclick = () => { $('dialog').hidden = true; };

    const load = (key, fallback) => { try { return localStorage.getItem(key) || fallback; } catch { return fallback; } };
    const save = (key, value) => { try { localStorage.setItem(key, value); } catch { /* storage blocked */ } };
    $('set-theme').value = load('wmtp-theme', 'day') === 'night' ? 'night' : 'day';
    $('set-pdf').value = load('wmtp-pdf', 'full');
    document.body.className = $('set-theme').value;
    $('set-theme').onchange = (e) => { document.body.className = e.target.value; save('wmtp-theme', e.target.value); };
    $('set-pdf').onchange = (e) => save('wmtp-pdf', e.target.value);

    const tick = () => { $('clock').textContent = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }); };
    tick();
    setInterval(tick, 15000);
})();
