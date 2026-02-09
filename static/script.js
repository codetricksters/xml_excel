// File Management
let selectedFiles = [];

// DOM Elements
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const uploadForm = document.getElementById('uploadForm');
const fileList = document.getElementById('fileList');
const submitBtn = document.getElementById('submitBtn');
const errorContainer = document.getElementById('errorContainer');
const warningContainer = document.getElementById('warningContainer');
const successContainer = document.getElementById('successContainer');

// Event Listeners
uploadArea.addEventListener('click', () => fileInput.click());

uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.classList.add('drag-over');
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.classList.remove('drag-over');
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.classList.remove('drag-over');
    handleFiles(e.dataTransfer.files);
});

fileInput.addEventListener('change', (e) => {
    handleFiles(e.target.files);
});

uploadForm.addEventListener('submit', (e) => {
    e.preventDefault();
    submitFiles();
});

/**
 * Handle file selection and validation
 */
function handleFiles(files) {
    const MAX_FILES = 5000;
    const MAX_SIZE = 10 * 1024 * 1024; // 10MB
    
    clearError();
    clearWarning();
    
    // Add new files to selection
    for (let file of files) {
        // Validate file type
        if (!file.name.endsWith('.xml')) {
            showError(`"${file.name}" is not an XML file`);
            continue;
        }
        
        // Validate file size
        if (file.size > MAX_SIZE) {
            showError(`"${file.name}" exceeds 10MB limit (${formatBytes(file.size)})`);
            continue;
        }
        
        // Check for duplicates
        if (selectedFiles.some(f => f.name === file.name && f.size === file.size)) {
            showWarning(`"${file.name}" is already selected`);
            continue;
        }
        
        selectedFiles.push(file);
    }
    
    // Validate total files
    if (selectedFiles.length > MAX_FILES) {
        showError(`Too many files. Maximum ${MAX_FILES} files allowed.`);
        selectedFiles = selectedFiles.slice(0, MAX_FILES);
    }
    
    // Update UI
    updateFileList();
    
    if (selectedFiles.length > 0) {
        uploadArea.style.display = 'none';
        uploadForm.style.display = 'block';
    }
    
    // Reset file input so same file can be selected again
    fileInput.value = '';
}

/**
 * Update the file list display
 */
function updateFileList() {
    fileList.innerHTML = '';
    
    selectedFiles.forEach((file, index) => {
        const li = document.createElement('li');
        li.innerHTML = `
            <span class="file-name">${file.name}</span>
            <span class="file-size">${formatBytes(file.size)}</span>
            <button type="button" class="remove-btn" onclick="removeFile(${index})">✕</button>
        `;
        fileList.appendChild(li);
    });
}

/**
 * Remove a file from selection
 */
function removeFile(index) {
    selectedFiles.splice(index, 1);
    updateFileList();
    
    if (selectedFiles.length === 0) {
        uploadArea.style.display = 'block';
        uploadForm.style.display = 'none';
    }
}

/**
 * Clear all selected files
 */
function clearFiles() {
    selectedFiles = [];
    fileInput.value = '';
    updateFileList();
    uploadArea.style.display = 'block';
    uploadForm.style.display = 'none';
    clearError();
    clearWarning();
}

/**
 * Submit files for processing
 */
async function submitFiles() {
    if (selectedFiles.length === 0) {
        showError('No files selected');
        return;
    }
    
    // Create FormData
    const formData = new FormData();
    selectedFiles.forEach(file => {
        formData.append('files', file);
    });
    
    // Disable submit button and show loading
    submitBtn.disabled = true;
    const spinner = submitBtn.querySelector('.loading-spinner');
    const buttonText = submitBtn.querySelector('.button-text');
    spinner.style.display = 'inline-block';
    buttonText.textContent = 'Processing...';
    
    try {
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });
        
        // Check if response is Excel file (successful download)
        const contentType = response.headers.get('content-type');
        
        if (response.ok && contentType && contentType.includes('spreadsheetml')) {
            // Success - file download
            const blob = await response.blob();
            const downloadUrl = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = downloadUrl;
            a.download = `output_${new Date().toISOString().slice(0, 10)}.xlsx`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(downloadUrl);
            document.body.removeChild(a);
            
            // Show success message
            showSuccess('Excel file generated and downloaded successfully!');
            clearFiles();
            
        } else if (response.ok) {
            // JSON response with metadata
            const data = await response.json();
            if (data.success) {
                showSuccessWithMetadata(data);
            } else {
                showError(data.error || 'Unknown error occurred');
            }
        } else {
            // Error response
            const data = await response.json();
            showError(data.error || `Error: ${response.status} ${response.statusText}`);
        }
    } catch (error) {
        showError(`Network error: ${error.message}`);
    } finally {
        // Re-enable submit button
        submitBtn.disabled = false;
        spinner.style.display = 'none';
        buttonText.textContent = 'Convert to Excel';
    }
}

/**
 * Show success message with metadata
 */
function showSuccessWithMetadata(data) {
    clearError();
    clearWarning();
    successContainer.style.display = 'block';
    
    let message = `Successfully processed ${data.metadata.total_files} file(s) with ${data.metadata.total_rows} total rows.`;
    document.getElementById('successMessage').textContent = message;
    
    // Show metadata
    const metadataContainer = document.getElementById('metadataContainer');
    let metadataHtml = `<div class="metadata-item"><strong>Groups Created:</strong> ${data.metadata.groups_count}</div>`;
    
    Object.entries(data.metadata.group_info).forEach(([groupId, info]) => {
        metadataHtml += `
            <div class="metadata-item">
                <strong>Group ${parseInt(groupId) + 1}:</strong> 
                ${info.files.join(', ')} 
                (${info.row_count} rows, ${info.field_count} fields)
            </div>
        `;
    });
    
    if (data.warnings) {
        metadataHtml += '<div class="metadata-item" style="background: #fff3e0; color: #ff9800;">';
        metadataHtml += '<strong>⚠ Warnings:</strong><br>';
        Object.entries(data.warnings).forEach(([file, warning]) => {
            metadataHtml += `${file}: ${warning}<br>`;
        });
        metadataHtml += '</div>';
    }
    
    metadataContainer.innerHTML = metadataHtml;
    
    // Scroll to success message
    successContainer.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

/**
 * Show success message
 */
function showSuccess(message) {
    clearError();
    clearWarning();
    successContainer.style.display = 'block';
    document.getElementById('successMessage').textContent = message;
    
    // Scroll to success message
    successContainer.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

/**
 * Show error message
 */
function showError(message) {
    clearWarning();
    errorContainer.style.display = 'block';
    document.getElementById('errorMessage').textContent = message;
}

/**
 * Show warning message
 */
function showWarning(message) {
    warningContainer.style.display = 'block';
    let current = document.getElementById('warningMessage').textContent;
    if (current) {
        current += '\n' + message;
    } else {
        current = message;
    }
    document.getElementById('warningMessage').textContent = current;
}

/**
 * Clear error message
 */
function clearError() {
    errorContainer.style.display = 'none';
    document.getElementById('errorMessage').textContent = '';
}

/**
 * Clear warning message
 */
function clearWarning() {
    warningContainer.style.display = 'none';
    document.getElementById('warningMessage').textContent = '';
}

/**
 * Format bytes to human readable format
 */
function formatBytes(bytes, decimals = 1) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(decimals)) + ' ' + sizes[i];
}
