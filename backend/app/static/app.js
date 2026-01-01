document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const fileInfo = document.getElementById('file-info');
    const filenameDisplay = document.getElementById('filename');
    const generateBtn = document.getElementById('generate-btn');
    const removeFileBtn = document.getElementById('remove-file');
    const spinner = document.getElementById('loading-spinner');
    const resultsSection = document.getElementById('results-section');
    const testCaseBody = document.getElementById('test-case-body');

    let currentFile = null;

    // Drag & Drop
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
        if (e.dataTransfer.files.length) {
            handleFile(e.dataTransfer.files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length) {
            handleFile(e.target.files[0]);
        }
    });

    removeFileBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        currentFile = null;
        fileInput.value = '';
        fileInfo.classList.add('hidden');
        generateBtn.disabled = true;
        document.querySelector('.upload-icon').style.display = 'block';
        document.querySelector('.upload-area p').style.display = 'block';
    });

    function handleFile(file) {
        currentFile = file;
        filenameDisplay.textContent = file.name;
        fileInfo.classList.remove('hidden');
        generateBtn.disabled = false;

        // Hide default placeholder text for cleaner look
        document.querySelector('.upload-icon').style.display = 'none';
        document.querySelector('.upload-area p').style.display = 'none';
    }

    // Generate with Progress Streaming
    generateBtn.addEventListener('click', async () => {
        if (!currentFile) return;

        setLoading(true);
        resultsSection.classList.add('hidden');

        // Show progress bar
        const progressContainer = document.getElementById('progress-container');
        const progressBar = document.getElementById('progress-bar');
        const progressText = document.getElementById('progress-text');

        if (progressContainer) {
            progressContainer.classList.remove('hidden');
            progressBar.style.width = '0%';
            progressText.textContent = '准备中...';
        }

        const formData = new FormData();
        formData.append('file', currentFile);

        try {
            // 1. Upload
            progressText.textContent = '正在上传...';
            const uploadRes = await fetch('/api/upload', {
                method: 'POST',
                body: formData
            });
            const uploadData = await uploadRes.json();
            if (uploadData.error) throw new Error(uploadData.error);

            progressBar.style.width = '20%';

            // 2. Analyze (Stream)
            const response = await fetch('/api/analyze', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ filename: uploadData.filename })
            });

            const reader = response.body.getReader();
            const decoder = new TextDecoder();
            let accumulatedData = '';

            while (true) {
                const { done, value } = await reader.read();
                if (done) break;

                accumulatedData += decoder.decode(value, { stream: true });
                const lines = accumulatedData.split('\n');

                // Process all complete lines
                accumulatedData = lines.pop(); // Keep the last partial line

                for (const line of lines) {
                    if (!line.trim()) continue;
                    try {
                        const event = JSON.parse(line);

                        // Update Progress
                        if (event.progress) {
                            progressBar.style.width = `${event.progress}%`;
                        }

                        if (event.status === 'parsing') progressText.textContent = '正在解析文档...';
                        if (event.status === 'analyzing_images') progressText.textContent = '正在分析图片界面...';
                        if (event.status === 'generating_cases') progressText.textContent = 'AI 正在生成测试用例...';
                        if (event.status === 'finalizing') progressText.textContent = '正在整理结果...';

                        if (event.status === 'complete' && event.result) {
                            renderTestCases(event.result);
                            resultsSection.classList.remove('hidden');
                            resultsSection.scrollIntoView({ behavior: 'smooth' });
                        }
                    } catch (e) {
                        console.error("Error parsing stream:", e);
                    }
                }
            }

        } catch (error) {
            alert('错误: ' + error.message);
        } finally {
            setLoading(false);
            // Hide progress bar after a delay
            setTimeout(() => {
                if (progressContainer) progressContainer.classList.add('hidden');
            }, 3000);
        }
    });

    function setLoading(isLoading) {
        generateBtn.disabled = isLoading;
        spinner.classList.toggle('hidden', !isLoading);
        generateBtn.querySelector('span').textContent = isLoading ? '正在生成中...' : '生成测试用例';
    }

    function renderTestCases(testCases) {
        testCaseBody.innerHTML = '';
        // Switch to card view for better image display
        const container = testCaseBody.parentNode;

        let cardContainer = document.getElementById('card-container');
        if (!cardContainer) {
            cardContainer = document.createElement('div');
            cardContainer.id = 'card-container';
            cardContainer.style.display = 'grid';
            cardContainer.style.gap = '20px';
            cardContainer.style.marginTop = '20px';
            resultsSection.appendChild(cardContainer);
        }
        cardContainer.innerHTML = '';

        const table = document.querySelector('table');
        if (table) table.style.display = 'none';

        testCases.forEach(tc => {
            const card = document.createElement('div');
            card.className = 'test-case-card';
            card.style.background = '#fff';
            card.style.padding = '20px';
            card.style.borderRadius = '8px';
            card.style.boxShadow = '0 2px 8px rgba(0,0,0,0.1)';

            let imageHtml = '';
            let imageContainerId = `img-container-${tc.id}`;

            if (tc.image_ref) {
                let imgSrc = tc.image_ref;
                if (!imgSrc.startsWith('/static') && !imgSrc.startsWith('http')) {
                    imgSrc = `/static/extracted_images/${tc.image_ref}`;
                }
                // Add box drawing onload
                imageHtml = `<div style="margin-top:15px; border-top:1px solid #eee; padding-top:10px; position: relative;">
                    <strong>界面操作指引:</strong><br>
                    <div id="${imageContainerId}" style="position: relative; display: inline-block; max-width: 100%;">
                        <img src="${imgSrc}" class="tc-ref-image" style="max-width:100%; max-height:400px; display:block; border-radius:4px; border:1px solid #ddd;" onload="drawBoxes(this, '${tc.id}')" onerror="this.style.display='none'">
                    </div>
                 </div>`;
            }

            // Store steps for deferred rendering
            window[`steps_${tc.id}`] = tc.steps;

            card.innerHTML = `
                <div style="display:flex; justify-content:space-between; margin-bottom:10px;">
                    <span style="font-weight:bold; color:#1a73e8;">${tc.id}</span>
                    <span style="font-weight:bold;">${tc.title}</span>
                </div>
                <div style="font-size:0.9em; color:#555;">
                    <p><strong>Pre-condition:</strong> ${tc.pre_condition}</p>
                    <p><strong>Steps:</strong></p>
                    <div style="padding-left:15px;">${formatSteps(tc.steps)}</div>
                    <div style="padding-left:15px;">${formatSteps(tc.steps)}</div>
                    ${imageHtml}
                    <p style="margin-top:10px;"><strong>Expected Result:</strong> ${tc.expected_result}</p>
                    ${renderResultImage(tc)}
                </div>
            `;
            cardContainer.appendChild(card);
        });
    }

    // Helper to draw boxes
    window.drawBoxes = function (imgElement, tcId) {
        const steps = window[`steps_${tcId}`];
        if (!steps || !Array.isArray(steps)) return;

        const container = imgElement.parentElement;

        // Wait for image to load to get dimensions
        const displayWidth = imgElement.width;
        const displayHeight = imgElement.height;

        const scaleX = displayWidth / 1000; // Model returns 0-1000
        const scaleY = displayHeight / 1000;

        steps.forEach((step, index) => {
            if (step.bounding_box && Array.isArray(step.bounding_box)) {
                // box: [xmin, ymin, xmax, ymax]
                const [xmin, ymin, xmax, ymax] = step.bounding_box;

                const box = document.createElement('div');
                box.style.position = 'absolute';
                box.style.border = '2px solid red';
                box.style.backgroundColor = 'rgba(255, 0, 0, 0.1)';
                box.style.left = `${xmin * scaleX}px`;
                box.style.top = `${ymin * scaleY}px`;
                box.style.width = `${(xmax - xmin) * scaleX}px`;
                box.style.height = `${(ymax - ymin) * scaleY}px`;
                box.style.pointerEvents = 'none';

                // Add Step Number Label
                const label = document.createElement('span');
                label.textContent = index + 1;
                label.style.position = 'absolute';
                label.style.top = '-20px';
                label.style.left = '0';
                label.style.backgroundColor = 'red';
                label.style.color = 'white';
                label.style.padding = '2px 6px';
                label.style.fontSize = '12px';
                label.style.borderRadius = '4px';

                box.appendChild(label);
                container.appendChild(box);
            }
        });
    };

    function renderResultImage(tc) {
        if (tc.expected_result_image_ref) {
            let imgSrc = tc.expected_result_image_ref;
            if (!imgSrc.startsWith('/static') && !imgSrc.startsWith('http')) {
                imgSrc = `/static/extracted_images/${tc.expected_result_image_ref}`;
            }
            return `<div style="margin-top:10px; border-top:1px dashed #eee; padding-top:10px;">
                <strong>Expected Result Reference:</strong><br>
                <img src="${imgSrc}" style="max-width:100%; max-height:250px; margin-top:5px; border-radius:4px; border:1px solid #ddd;" onerror="this.style.display='none'">
            </div>`;
        }
        return '';
    }

    function formatSteps(steps) {
        if (Array.isArray(steps)) {
            return `<ol style="margin:0; padding-left:20px;">${steps.map(s => {
                const text = typeof s === 'string' ? s : s.instruction;
                return `<li>${text}</li>`;
            }).join('')}</ol>`;
        }
        return steps.replace(/\n/g, '<br>');
    }
});
