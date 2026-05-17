document.addEventListener('DOMContentLoaded', () => {
    // Navigation
    const navItems = document.querySelectorAll('.nav-item');
    const sections = document.querySelectorAll('.content-section');

    navItems.forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            navItems.forEach(nav => nav.classList.remove('active'));
            sections.forEach(sec => sec.classList.remove('active'));
            
            item.classList.add('active');
            const targetId = item.getAttribute('data-target');
            document.getElementById(targetId).classList.add('active');

            if (targetId === 'gallery-section') {
                fetchOutputs();
            }
        });
    });

    // Toast functionality
    function showToast(msg) {
        const toast = document.getElementById('toast');
        toast.textContent = msg;
        toast.classList.add('show');
        setTimeout(() => toast.classList.remove('show'), 3000);
    }

    // Drag and Drop Upload
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');

    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => dropZone.classList.add('dragover'), false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => dropZone.classList.remove('dragover'), false);
    });

    dropZone.addEventListener('drop', handleDrop, false);
    fileInput.addEventListener('change', (e) => handleFiles(e.target.files), false);

    function handleDrop(e) {
        const dt = e.dataTransfer;
        const files = dt.files;
        handleFiles(files);
    }

    async function handleFiles(files) {
        if (!files.length) return;
        
        for (let file of files) {
            const formData = new FormData();
            formData.append('file', file);
            
            try {
                showToast(`Uploading ${file.name}...`);
                const res = await fetch('/api/upload', {
                    method: 'POST',
                    body: formData
                });
                if (res.ok) {
                    showToast(`Successfully uploaded ${file.name}`);
                }
            } catch (err) {
                console.error(err);
                showToast(`Failed to upload ${file.name}`);
            }
        }
    }

    // Start Pipeline
    const startBtn = document.getElementById('start-pipeline-btn');
    startBtn.addEventListener('click', async () => {
        const gameType = document.getElementById('game-type-select').value;
        try {
            const res = await fetch(`/api/process?game_type=${gameType}`, { method: 'POST' });
            if (res.ok) {
                showToast('Pipeline started!');
                // Switch to status tab
                navItems[1].click();
            }
        } catch (err) {
            console.error(err);
            showToast('Failed to start pipeline');
        }
    });

    // Status Polling
    const logOutput = document.getElementById('log-output');
    const statusIndicator = document.querySelector('.status-indicator');
    const sysStatusText = document.getElementById('sys-status-text');

    async function pollStatus() {
        try {
            const res = await fetch('/api/status');
            const data = await res.json();
            
            logOutput.innerHTML = data.logs.join('<br>');
            logOutput.scrollTop = logOutput.scrollHeight;

            // Update visual pipeline tracker
            const currentStep = data.current_step || 0;
            const steps = document.querySelectorAll('.step');
            const connectors = document.querySelectorAll('.step-connector');

            steps.forEach((step, index) => {
                step.classList.remove('active', 'completed');
                if (index < currentStep - 1) {
                    step.classList.add('completed');
                } else if (index === currentStep - 1 && data.status === 'processing') {
                    step.classList.add('active');
                } else if (index === currentStep - 1 && data.status === 'completed') {
                    step.classList.add('completed');
                }
            });

            connectors.forEach((conn, index) => {
                conn.classList.remove('active', 'completed');
                if (index < currentStep - 1) {
                    conn.classList.add('completed');
                } else if (index === currentStep - 1 && data.status === 'processing') {
                    conn.classList.add('active');
                } else if (index === currentStep - 1 && data.status === 'completed') {
                    conn.classList.add('completed');
                }
            });

            if (data.status === 'processing') {
                statusIndicator.classList.add('active');
                sysStatusText.textContent = `Processing Step ${currentStep}...`;
            } else if (data.status === 'completed') {
                statusIndicator.classList.remove('active');
                sysStatusText.textContent = 'Completed / Idle';
            } else {
                statusIndicator.classList.remove('active');
                sysStatusText.textContent = 'Idle';
            }
        } catch (err) {
            console.error(err);
        }
    }
    
    // Poll every 2 seconds
    setInterval(pollStatus, 2000);
    pollStatus();

    // Gallery
    const galleryGrid = document.getElementById('video-gallery');

    async function fetchOutputs() {
        try {
            const res = await fetch('/api/outputs');
            const videos = await res.json();
            
            galleryGrid.innerHTML = '';
            if (videos.length === 0) {
                galleryGrid.innerHTML = '<p style="color:var(--text-muted)">No videos generated yet.</p>';
                return;
            }

            videos.forEach(vid => {
                const card = document.createElement('div');
                card.className = 'video-card glass-panel';
                card.innerHTML = `
                    <div class="video-wrapper">
                        <video src="${vid.url}" controls preload="metadata" muted></video>
                    </div>
                    <div class="video-info">
                        <h4>${vid.filename}</h4>
                        <p>${vid.created} • ${vid.size} MB</p>
                        <div class="video-actions">
                            <a href="${vid.url}" download><i class="ph ph-download-simple"></i> Download</a>
                        </div>
                    </div>
                `;
                galleryGrid.appendChild(card);
            });
        } catch (err) {
            console.error(err);
        }
    }
});
