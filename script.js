document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const fileInfo = document.getElementById('file-info');
    const filenameDisplay = document.getElementById('filename-display');
    const removeFileBtn = document.getElementById('remove-file');
    const generateBtn = document.getElementById('generate-btn');
    const recordCountSelect = document.getElementById('record-count');
    const progressContainer = document.getElementById('progress-container');
    const progressFill = document.getElementById('progress-fill');
    const progressStatus = document.getElementById('progress-status');
    const resultSection = document.getElementById('result-section');
    const downloadLink = document.getElementById('download-link');
    const btnSpinner = document.getElementById('btn-spinner');
    const btnText = generateBtn.querySelector('.btn-text');

    let selectedFile = null;

    // Drag and Drop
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

    dropZone.addEventListener('drop', (e) => {
        const files = e.dataTransfer.files;
        if (files.length) handleFileSelect(files[0]);
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length) handleFileSelect(e.target.files[0]);
    });

    function handleFileSelect(file) {
        if (!file.name.endsWith('.xlsx') && !file.name.endsWith('.xls')) {
            showToast('Please upload an Excel file (.xlsx or .xls)');
            return;
        }
        selectedFile = file;
        filenameDisplay.textContent = file.name;
        fileInfo.style.display = 'flex';
        dropZone.style.display = 'none';
        generateBtn.disabled = false;
        resultSection.style.display = 'none';
        progressContainer.style.display = 'none';
    }

    removeFileBtn.addEventListener('click', () => {
        selectedFile = null;
        fileInput.value = '';
        fileInfo.style.display = 'none';
        dropZone.style.display = 'block';
        generateBtn.disabled = true;
    });

    // Generation Process
    generateBtn.addEventListener('click', async () => {
        if (!selectedFile) return;

        try {
            setLoading(true);
            showProgress(10, 'Uploading schema...');

            // 1. Upload File
            const formData = new FormData();
            formData.append('file', selectedFile);

            const uploadRes = await fetch('/upload', {
                method: 'POST',
                body: formData
            });

            if (!uploadRes.ok) throw new Error('Upload failed');
            const uploadData = await uploadRes.json();

            showProgress(40, 'Parsing schema and initializing generators...');

            // 2. Generate Data
            const genFormData = new FormData();
            genFormData.append('filename', uploadData.filename);
            genFormData.append('num_records', recordCountSelect.value);

            showProgress(60, `Generating ${recordCountSelect.value} records with AI enrichment...`);

            const genRes = await fetch('/generate', {
                method: 'POST',
                body: genFormData
            });

            if (!genRes.ok) {
                const err = await genRes.json();
                throw new Error(err.detail || 'Generation failed');
            }
            
            const genData = await genRes.json();

            showProgress(100, 'Finalizing Excel output...');

            // 3. Success
            setTimeout(() => {
                setLoading(false);
                progressContainer.style.display = 'none';
                resultSection.style.display = 'block';
                downloadLink.href = `/download/${genData.output_file}`;
                showToast('Generation complete!');
            }, 800);

        } catch (error) {
            console.error(error);
            setLoading(false);
            showToast(error.message);
            progressStatus.textContent = 'Error: ' + error.message;
            progressFill.style.backgroundColor = '#e53e3e';
        }
    });

    function setLoading(isLoading) {
        generateBtn.disabled = isLoading;
        btnSpinner.style.display = isLoading ? 'block' : 'none';
        btnText.style.opacity = isLoading ? '0.5' : '1';
        if (isLoading) {
            progressContainer.style.display = 'block';
            resultSection.style.display = 'none';
        }
    }

    function showProgress(percent, status) {
        progressFill.style.width = percent + '%';
        progressStatus.textContent = status;
        progressFill.style.backgroundColor = 'var(--accent)';
    }

    function showToast(message) {
        const toast = document.getElementById('toast');
        toast.textContent = message;
        toast.classList.add('show');
        setTimeout(() => toast.classList.remove('show'), 3000);
    }
});
