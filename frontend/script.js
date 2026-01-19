// Configuration
const API_URL = localStorage.getItem('apiUrl') || 'http://localhost:5000';
let USER_ID = localStorage.getItem('userId') || 'user_' + Math.random().toString(36).substr(2, 9);
let AUTO_SEARCH = localStorage.getItem('autoSearch') !== 'false';
let CURRENT_DOCUMENTS = []; // Track uploaded documents for AI context

// ========== GUARDIAN MASCOT STATE SYSTEM ==========
let MASCOT_STATE = 'normal'; // Current mascot state
let MASCOT_STATE_TIMEOUT = null; // Timeout for auto-resetting state

const MASCOT_STATES = {
  normal: { color: '#00ff33', label: 'Normal' },
  alert: { color: '#ffff00', label: 'Alerta' },
  thinking: { color: '#3366ff', label: 'Pensando' },
  error: { color: '#ff0000', label: 'Error' },
  sleeping: { color: '#444444', label: 'Durmiendo' },
  celebrating: { color: '#00ff33', label: 'Celebrando' }
};

/**
 * Cambiar el estado de la mascota GUARDIÁN
 * @param {string} newState - Estado nuevo (normal, alert, thinking, error, sleeping, celebrating)
 * @param {number} duration - Duración en ms antes de volver a 'normal' (opcional)
 */
function setMascotState(newState, duration = 0) {
  if (!MASCOT_STATES[newState]) {
    console.warn(`Estado inválido: ${newState}`);
    return;
  }
  
  const mascot = document.getElementById('cameraMascot');
  if (!mascot) return;
  
  // Limpiar timeout anterior
  if (MASCOT_STATE_TIMEOUT) {
    clearTimeout(MASCOT_STATE_TIMEOUT);
    MASCOT_STATE_TIMEOUT = null;
  }
  
  // Cambiar estado
  MASCOT_STATE = newState;
  mascot.setAttribute('data-state', newState);
  
  // Si se especifica duración, volver a 'normal' después
  if (duration > 0) {
    MASCOT_STATE_TIMEOUT = setTimeout(() => {
      setMascotState('normal');
    }, duration);
  }
  
  console.log(`🎥 Mascota GUARDIÁN: ${MASCOT_STATES[newState].label}`);
}

/**
 * Hacer que la mascota pense (mientras se procesa información)
 */
function mascotThinking() {
  setMascotState('thinking');
}

/**
 * Mascota detectó alerta/notificación importante
 */
function mascotAlert() {
  setMascotState('alert', 3000); // Vuelve a normal en 3 segundos
}

/**
 * Mascota celebra (tarea completada, éxito)
 */
function mascotCelebrate() {
  setMascotState('celebrating', 2000); // Vuelve a normal en 2 segundos
}

/**
 * Error en la aplicación
 */
function mascotError() {
  setMascotState('error', 2500); // Vuelve a normal en 2.5 segundos
}

/**
 * Mascota duerme (modo inactivo)
 */
function mascotSleep() {
  setMascotState('sleeping');
}

/**
 * Volver a estado normal
 */
function mascotWakeUp() {
  setMascotState('normal');
}

/**
 * Mascota interactúa con el usuario (parpadeo, etc)
 */
function mascotGreet() {
  const mascot = document.getElementById('cameraMascot');
  if (!mascot) return;
  
  // Animación de "saludo" - pequeño bounce
  mascot.style.animation = 'none';
  setTimeout(() => {
    mascot.style.animation = '';
  }, 10);
  
  setMascotState('normal', 1500);
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadStats();
    loadSearchHistory();
    setupEventListeners();
    hideSecurityCamera(); // Hide security camera animation after 4 seconds
    
    // Inicializar mascota en estado normal
    setMascotState('normal');
    
    // Mascota saluda cuando el usuario interactúa
    document.getElementById('searchInput')?.addEventListener('focus', mascotGreet);
    
    // ========== MASCOT INTERACTION ==========
    const mascot = document.getElementById('cameraMascot');
    if (mascot) {
        // Interactividad del mouse
        mascot.addEventListener('mouseenter', () => {
            if (MASCOT_STATE === 'normal') {
                mascot.style.transform = 'scale(1.1)';
            }
        });
        
        mascot.addEventListener('mouseleave', () => {
            mascot.style.transform = 'scale(1)';
        });
        
        // Click para cambiar estado (demo/debugging)
        mascot.addEventListener('click', () => {
            const states = Object.keys(MASCOT_STATES);
            const currentIndex = states.indexOf(MASCOT_STATE);
            const nextState = states[(currentIndex + 1) % states.length];
            setMascotState(nextState, 3000);
        });
    }
});

// Hide Security Camera Welcome Animation
function hideSecurityCamera() {
    setTimeout(() => {
        const securityCamera = document.getElementById('securityCameraModal');
        if (securityCamera) {
            securityCamera.classList.add('hidden');
            // Completely remove it from DOM after fade out
            setTimeout(() => {
                // Make sure to remove the element completely
                if (securityCamera && securityCamera.parentNode) {
                    securityCamera.parentNode.removeChild(securityCamera);
                }
                const searchInput = document.getElementById('searchInput');
                if (searchInput) {
                    setTimeout(() => {
                        searchInput.focus();
                        searchInput.click(); // Ensure focus is working
                    }, 100);
                }
            }, 800);
        }
    }, 4000); // Show for 4 seconds
}

// Skip Security Camera and go directly to chat
function skipSecurityCamera() {
    const securityCamera = document.getElementById('securityCameraModal');
    if (securityCamera) {
        securityCamera.classList.add('hidden');
        setTimeout(() => {
            // Make sure to remove the element completely
            if (securityCamera && securityCamera.parentNode) {
                securityCamera.parentNode.removeChild(securityCamera);
            }
            const searchInput = document.getElementById('searchInput');
            if (searchInput) {
                setTimeout(() => {
                    searchInput.focus();
                    searchInput.click();
                }, 100);
            }
        }, 800);
    }
}

// Event Listeners
function setupEventListeners() {
    document.getElementById('newChatBtn').addEventListener('click', clearChat);
    document.getElementById('settingsBtn').addEventListener('click', openSettings);
    document.getElementById('searchForm').addEventListener('submit', handleSearch);
    document.getElementById('attachBtn').addEventListener('click', openFileDialog);
    document.getElementById('imageBtn').addEventListener('click', openImageDialog);
    document.getElementById('fileInput').addEventListener('change', handleFileSelect);
    document.getElementById('imageInput').addEventListener('change', handleImageSelect);
    
    // Close modal on outside click
    window.addEventListener('click', (e) => {
        const modal = document.getElementById('settingsModal');
        if (e.target === modal) closeSettings();
    });
}

// ==================== SEARCH FUNCTION ====================

async function handleSearch(event) {
    event.preventDefault();
    
    const input = document.getElementById('searchInput');
    const query = input.value.trim();
    
    if (!query) return;
    
    // Add user message to chat
    addMessage(query, 'user');
    input.value = '';
    
    // 🎥 Mascota empieza a pensar
    mascotThinking();
    
    // Show loading state
    showLoadingMessage();
    
    try {
        // First, try to get AI response via chat endpoint
        // This will use Gemini AI with document context if available
        const chatPayload = {
            question: query,
            user_id: USER_ID
        };
        
        // If there are uploaded documents, send them as context
        if (CURRENT_DOCUMENTS.length > 0) {
            chatPayload.document_ids = CURRENT_DOCUMENTS.map(doc => doc.id);
        }
        
        const chatResponse = await fetch(`${API_URL}/api/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(chatPayload)
        });
        
        // Get AI response via chat endpoint
        if (!chatResponse.ok) {
            throw new Error(`Backend error: ${chatResponse.status}`);
        }
        
        const chatData = await chatResponse.json();
        removeLastMessage();
        
        if (!chatData.success) {
            throw new Error(chatData.error || 'No response from AI');
        }
        
        // === DISPLAY CLEAN AI RESPONSE ONLY ===
        // Just the conversational response, no metadata, no scores
        // NOTE: Backend now returns 'answer' instead of 'response'
        let aiMessage = chatData.answer || chatData.response;  // Support both keys for compatibility
        addMessage(aiMessage, 'bot');
        
        // 🎥 Mascota celebra el éxito
        mascotCelebrate();
        
        // === SHOW DOCUMENTS SECTION AFTER RESPONSE ===
        // Only if there are documents available for download
        // Documents are shown SEPARATELY, not in the conversation
        if (chatData.documents && chatData.documents.length > 0) {
            // Give user time to read response, then show documents section
            setTimeout(() => {
                showDocumentsSection(chatData.documents);
            }, 800);
        }
        
    } catch (error) {
        console.error('Search error:', error);
        removeLastMessage();
        addMessage(` Error: ${error.message || 'Unknown error'}. Make sure the backend is running at ${API_URL}`, 'bot');
        
        // 🎥 Mascota muestra error
        mascotError();
    }
}

function displaySearchResults(data) {
    if (!data) {
        addMessage(' No data received from server', 'bot');
        return;
    }
    
    const query = data.query || '';
    const local_results = data.local_results || [];
    const google_results = data.google_results || [];
    const total_results = data.total_results || 0;
    
    let resultHTML = `<div class="results-container">`;
    
    // Only show local results if there are any
    if (local_results.length > 0) {
        resultHTML += `<div style="font-weight: 600; color: #10b981; margin-bottom: 10px;">📚 Local Documents (${local_results.length})</div>`;
        local_results.forEach(result => {
            try {
                const snippet = (result.snippet || result.content || '').toString();
                const safeTitle = escapeHtml(result.title || 'Untitled');
                const snippetText = escapeHtml(snippet.substring(0, 300)) + (snippet.length > 300 ? '...' : '');
                const sourceType = escapeHtml(result.source_type || 'document');
                const createdAt = result.created_at ? new Date(result.created_at).toLocaleDateString() : 'N/A';
                
                resultHTML += `
                    <div class="result-item">
                        <div class="result-title">${safeTitle}</div>
                        <div class="result-snippet">${snippetText}</div>
                        <div class="result-source"> ${sourceType} • ${createdAt}</div>
                        <div class="result-actions">
                            <button class="download-btn" onclick="downloadDocument(${result.id}, '${safeTitle}')">⬇️ Descargar</button>
                        </div>
                    </div>
                `;
            } catch (e) {
                console.error('Error rendering local result:', e, result);
            }
        });
    }
    
    // Only show Google results if no local results
    if (google_results.length > 0 && local_results.length === 0) {
        resultHTML += `<div style="font-weight: 600; color: #3b82f6; margin-top: 10px; margin-bottom: 10px;">🌐 Web Results (${google_results.length})</div>`;
        google_results.forEach(result => {
            try {
                const url = escapeHtml(result.url || result.link || '#');
                const title = escapeHtml(result.title || 'No title');
                const snippet = escapeHtml(result.snippet || 'No description');
                let hostname = 'web';
                
                if (url && url !== '#') {
                    try {
                        hostname = new URL(url).hostname;
                    } catch (e) {
                        hostname = 'web';
                    }
                }
                
                resultHTML += `
                    <div class="result-item">
                        <div class="result-title"><a href="${url}" target="_blank">${title}</a></div>
                        <div class="result-snippet">${snippet}</div>
                        <div class="result-source">🔗 ${hostname}</div>
                    </div>
                `;
            } catch (e) {
                console.error('Error rendering Google result:', e, result);
            }
        });
    }
    
    // No results
    if (total_results === 0) {
        resultHTML = `<div style="color: #6b7280; font-style: italic;">No results found for "${escapeHtml(query)}"</div>`;
    }
    
    resultHTML += `</div>`;
    
    addMessage(resultHTML, 'bot');
}

// ==================== CHAT UI FUNCTIONS ====================

function addMessage(content, type) {
    const chatMessages = document.getElementById('chatMessages');
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}-message`;
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    
    // Allow HTML in bot messages for formatted results
    if (type === 'bot') {
        contentDiv.innerHTML = content;
    } else {
        contentDiv.textContent = content;
    }
    
    messageDiv.appendChild(contentDiv);
    chatMessages.appendChild(messageDiv);
    
    // Auto-scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function showLoadingMessage() {
    const chatMessages = document.getElementById('chatMessages');
    
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message bot-message';
    messageDiv.id = 'loadingMessage';
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'loading';
    contentDiv.innerHTML = '<span></span><span></span><span></span>';
    
    messageDiv.appendChild(contentDiv);
    chatMessages.appendChild(messageDiv);
    
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function removeLastMessage() {
    const loadingMessage = document.getElementById('loadingMessage');
    if (loadingMessage) {
        loadingMessage.remove();
    }
}

function showDocumentsSection(documents) {
    // Display documents used as sources in a clean section
    if (!documents || documents.length === 0) return;
    
    let documentsHTML = `<div class="documents-section" style="margin-top: 20px; padding: 15px; background: #f0f9ff; border-left: 4px solid #3b82f6; border-radius: 6px;">`;
    
    // Header
    documentsHTML += `<div style="font-weight: 600; color: #1e40af; margin-bottom: 12px; font-size: 14px;">📄 Documentos disponibles</div>`;
    
    // Document items
    documents.forEach(doc => {
        const docTitle = escapeHtml(doc.title || 'Documento');
        const docId = doc.id;
        documentsHTML += `
            <div style="display: flex; align-items: center; justify-content: space-between; padding: 10px; background: white; border-radius: 4px; margin-bottom: 8px; border: 1px solid #e0e7ff;">
                <span style="color: #333; font-size: 14px;">${docTitle}</span>
                <button onclick="downloadDocument(${docId}, '${docTitle}');" style="background: #3b82f6; color: white; border: none; padding: 6px 12px; border-radius: 4px; cursor: pointer; font-size: 12px;">⬇️ Descargar</button>
            </div>
        `;
    });
    
    documentsHTML += `</div>`;
    
    // Add documents section as a separate message
    addMessage(documentsHTML, 'bot');
}

function clearChat() {
    CURRENT_DOCUMENTS = [];
    let welcomeMsg = '👋 Welcome! Ask me anything about your documents or search the web.';
    if (CURRENT_DOCUMENTS.length > 0) {
        welcomeMsg += `\n\n📄 Loaded documents: ${CURRENT_DOCUMENTS.length}`;
    }
    
    document.getElementById('chatMessages').innerHTML = `
        <div class="message bot-message">
            <div class="message-content">
                ${welcomeMsg}
            </div>
        </div>
    `;
}

// ==================== SETTINGS ====================

function openSettings() {
    document.getElementById('settingsModal').classList.add('active');
    document.getElementById('userIdInput').value = USER_ID;
    document.getElementById('apiUrlInput').value = API_URL;
    document.getElementById('autoSearchSwitch').checked = AUTO_SEARCH;
}

function closeSettings() {
    document.getElementById('settingsModal').classList.remove('active');
}

function saveSettings() {
    const userId = document.getElementById('userIdInput').value.trim();
    const apiUrl = document.getElementById('apiUrlInput').value.trim();
    const autoSearch = document.getElementById('autoSearchSwitch').checked;
    
    if (userId) {
        USER_ID = userId;
        localStorage.setItem('userId', userId);
    }
    
    if (apiUrl) {
        localStorage.setItem('apiUrl', apiUrl);
        location.reload(); // Reload to apply new API URL
    }
    
    localStorage.setItem('autoSearch', autoSearch);
    AUTO_SEARCH = autoSearch;
    
    closeSettings();
    addMessage('✅ Settings saved!', 'bot');
}

// ==================== HISTORY ====================

async function loadSearchHistory() {
    try {
        const response = await fetch(`${API_URL}/api/search-history/${USER_ID}`);
        if (!response.ok) return;
        
        const data = await response.json();
        const historyList = document.getElementById('historyList');
        
        if (data.history && data.history.length > 0) {
            historyList.innerHTML = data.history
                .slice(0, 10)
                .map(item => `
                    <div class="history-item" title="${escapeHtml(item.query)}" onclick="searchFromHistory('${escapeHtml(item.query).replace(/'/g, "\\'")}')">
                        ${escapeHtml(item.query)}
                    </div>
                `)
                .join('');
        } else {
            historyList.innerHTML = '<div style="color: rgba(255,255,255,0.5); font-size: 12px;">No history yet</div>';
        }
    } catch (error) {
        console.error('Error loading history:', error);
    }
}

function searchFromHistory(query) {
    document.getElementById('searchInput').value = query;
    document.getElementById('searchForm').dispatchEvent(new Event('submit'));
}

// ==================== STATS ====================

async function loadStats() {
    try {
        const response = await fetch(`${API_URL}/api/stats`);
        if (!response.ok) return;
        
        const data = await response.json();
        document.getElementById('docCount').textContent = data.total_documents;
    } catch (error) {
        console.error('Error loading stats:', error);
        document.getElementById('docCount').textContent = '?';
    }
}

// ==================== UTILITIES ====================

function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}

// Close modal with Escape key
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        closeSettings();
    }
});

// ==================== FILE UPLOAD FUNCTIONS ====================

function openFileDialog() {
    document.getElementById('fileInput').click();
}

async function handleFileSelect(event) {
    const files = Array.from(event.target.files);
    if (files.length === 0) return;
    
    const uploadSection = document.getElementById('fileUploadSection');
    const uploadProgress = document.getElementById('uploadProgress');
    
    uploadSection.style.display = 'block';
    uploadProgress.innerHTML = '';
    
    for (const file of files) {
        await uploadFile(file, uploadProgress);
    }
    
    // Clear the file input
    event.target.value = '';
    
    // Reload stats after all uploads
    setTimeout(loadStats, 1000);
}

async function uploadFile(file, container) {
    const fileId = 'file-' + Date.now() + '-' + Math.floor(Math.random() * 10000);
    const fileItem = document.createElement('div');
    fileItem.id = fileId;
    fileItem.className = 'file-upload-item uploading';
    
    const fileIcon = getFileIcon(file.type);
    fileItem.innerHTML = `
        <div class="file-icon">${fileIcon}</div>
        <div class="file-info">
            <div class="file-name">${file.name}</div>
            <div class="file-status">Subiendo...</div>
            <div class="file-progress">
                <div class="file-progress-bar" id="progress-bar-${fileId}"></div>
            </div>
        </div>
        <button type="button" class="file-remove-btn" onclick="removeFileUpload('${fileId}')">✕</button>
    `;
    
    container.appendChild(fileItem);
    
    try {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('source_type', 'user_upload');
        
        const response = await fetch(`${API_URL}/api/image/upload`, {
            method: 'POST',
            body: formData
        });
        
        const uploadData = await response.json();
        
        if (!response.ok) {
            const errorMsg = uploadData.error || `HTTP ${response.status}`;
            throw new Error(errorMsg);
        }
        
        // Now process the uploaded image
        if (!uploadData.file_path) {
            throw new Error('No file path returned from upload');
        }
        
        // Call process endpoint
        const processResponse = await fetch(`${API_URL}/api/image/process`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                filepath: uploadData.file_path
            })
        });
        
        console.log('Process response status:', processResponse.status);
        
        // Handle response
        let processData;
        try {
            processData = await processResponse.json();
        } catch (jsonError) {
            console.error('Failed to parse JSON response:', jsonError);
            console.error('Response text:', await processResponse.text());
            throw new Error(`Invalid response from server: ${processResponse.status}`);
        }
        
        if (!processResponse.ok) {
            throw new Error(processData.error || `Server error: ${processResponse.status}`);
        }
        
        // Update UI to success
        const item = document.getElementById(fileId);
        item.classList.remove('uploading');
        item.classList.add('success');
        item.querySelector('.file-status').textContent = `✓ Procesado - ${processData.text.substring(0, 30)}...`;
        item.querySelector(`#progress-bar-${fileId}`).style.width = '100%';
        
        // Store document info for AI context
        CURRENT_DOCUMENTS.push({
            title: file.name,
            content: processData.text,
            confidence: processData.confidence,
            filename: uploadData.filename
        });
        
        // Display extracted text in chat
        const extractedPreview = processData.text.substring(0, 200);
        addMessage(
            `📄 **Archivo procesado:** ${file.name}\n\n` +
            `✅ Confianza OCR: ${(processData.confidence * 100).toFixed(1)}%\n` +
            `📊 Palabras detectadas: ${processData.word_count}\n` +
            `📋 Tablas encontradas: ${processData.tables.length}\n\n` +
            `**Texto extraído (primeras 200 caracteres):**\n${extractedPreview}...\n\n` +
            `💡 Ahora puedes hacer preguntas sobre este archivo.`,
            'bot'
        );
        
    } catch (error) {
        console.error('Upload error:', error);
        const item = document.getElementById(fileId);
        if (item) {
            item.classList.remove('uploading');
            item.classList.add('error');
            item.querySelector('.file-status').textContent = `✗ Error: ${error.message}`;
        }
        
        addMessage(`❌ Error al procesar "${file.name}": ${error.message}`, 'bot');
    }
}

function removeFileUpload(fileId) {
    const item = document.getElementById(fileId);
    if (item) {
        item.remove();
    }
}

function downloadDocument(documentId, title) {
    const url = `${API_URL}/api/documents/${documentId}/download`;
    const link = document.createElement('a');
    link.href = url;
    link.download = title || 'document';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

function getFileIcon(fileType) {
    if (fileType.includes('pdf')) return '📕';
    if (fileType.includes('text') || fileType.includes('plain')) return '📄';
    if (fileType.includes('word') || fileType.includes('document') || fileType.includes('docx') || fileType.includes('doc')) return '📝';
    if (fileType.includes('sheet') || fileType.includes('csv') || fileType.includes('excel') || fileType.includes('xls')) return '📊';
    if (fileType.includes('presentation') || fileType.includes('ppt') || fileType.includes('powerpoint')) return '🎯';
    if (fileType.includes('json') || fileType.includes('xml') || fileType.includes('html')) return '🔧';
    if (fileType.includes('markdown') || fileType.includes('md')) return '📋';
    if (fileType.includes('log')) return '📜';
    return '📎';
}

// ==================== IMAGE UPLOAD FUNCTIONS ====================

function openImageDialog() {
    document.getElementById('imageInput').click();
}

async function handleImageSelect(event) {
    const files = Array.from(event.target.files);
    if (files.length === 0) return;
    

    // Permitir subir imágenes aunque no haya OCR
    const uploadSection = document.getElementById('fileUploadSection');
    const uploadProgress = document.getElementById('uploadProgress');
    uploadSection.style.display = 'block';
    uploadProgress.innerHTML = '';
    try {
        for (const file of files) {
            const formData = new FormData();
            formData.append('file', file);
            const response = await fetch(`${API_URL}/api/image/upload`, {
                method: 'POST',
                body: formData
            });
            const uploadData = await response.json();
            if (!response.ok) {
                const errorMsg = uploadData.error || `HTTP ${response.status}`;
                addMessage('❌ Error al subir imagen: ' + errorMsg, 'bot');
            } else {
                addMessage('✅ Imagen subida correctamente: ' + file.name + '\n' + uploadData.message, 'bot');
            }
        }
    } catch (error) {
        addMessage('❌ Error inesperado al subir imagen: ' + error.message, 'bot');
    }
    // Clear the file input
    event.target.value = '';
}

async function uploadAndProcessImages(files, container) {
    const results = [];
    
    for (const file of files) {
        try {
            // First upload the image
            const uploadFormData = new FormData();
            uploadFormData.append('file', file);
            
            const uploadResponse = await fetch(`${API_URL}/api/image/upload`, {
                method: 'POST',
                body: uploadFormData
            });
            
            if (!uploadResponse.ok) {
                throw new Error('Upload failed: ' + uploadResponse.statusText);
            }
            
            const uploadData = await uploadResponse.json();
            if (!uploadData.success || !uploadData.file_path) {
                throw new Error(uploadData.error || 'Upload failed');
            }
            
            // Now process the uploaded image
            const processResponse = await fetch(`${API_URL}/api/image/process`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    filepath: uploadData.file_path
                })
            });
            
            if (!processResponse.ok) {
                throw new Error('Processing failed: ' + processResponse.statusText);
            }
            
            const processData = await processResponse.json();
            
            if (processData.success) {
                results.push({
                    filename: file.name,
                    text: processData.text || '',
                    tables: processData.tables || [],
                    confidence: processData.confidence || 0
                });
                
                // Update UI
                const fileId = 'img-' + Date.now();
                const fileItem = document.createElement('div');
                fileItem.className = 'file-upload-item success';
                fileItem.innerHTML = `
                    <div class="file-icon">🖼️</div>
                    <div class="file-info">
                        <div class="file-name">${file.name}</div>
                        <div class="file-status">✓ Procesada (${Math.round(processData.confidence * 100)}%)</div>
                    </div>
                `;
                container.appendChild(fileItem);
            } else {
                throw new Error(processData.error || 'Processing failed');
            }
        } catch (error) {
            console.error('Error processing image:', file.name, error);
            
            const fileId = 'img-error-' + Date.now();
            const fileItem = document.createElement('div');
            fileItem.className = 'file-upload-item error';
            fileItem.innerHTML = `
                <div class="file-icon">🖼️</div>
                <div class="file-info">
                    <div class="file-name">${file.name}</div>
                    <div class="file-status">✗ Error: ${error.message}</div>
                </div>
            `;
            container.appendChild(fileItem);
        }
    }
    
    return results;
}

function showImageProcessingOptions(results) {
    let optionsHTML = '<div style="background: #fef3c7; padding: 15px; border-radius: 6px; border-left: 4px solid #f59e0b; margin-top: 15px;">';
    optionsHTML += '<div style="font-weight: 600; color: #b45309; margin-bottom: 12px;">📥 Descargar Resultados</div>';
    optionsHTML += '<div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px;">';
    
    optionsHTML += `
        <button onclick="downloadImageAsExcel()" style="background: #10b981; color: white; border: none; padding: 10px; border-radius: 4px; cursor: pointer; font-weight: 600;">📊 Excel</button>
        <button onclick="downloadImageAsWord()" style="background: #3b82f6; color: white; border: none; padding: 10px; border-radius: 4px; cursor: pointer; font-weight: 600;">📝 Word</button>
        <button onclick="downloadImageAsPDF()" style="background: #8b5cf6; color: white; border: none; padding: 10px; border-radius: 4px; cursor: pointer; font-weight: 600;">📄 PDF</button>
    `;
    
    optionsHTML += '</div></div>';
    
    addMessage(optionsHTML, 'bot');
}

async function downloadImageAsExcel() {
    try {
        const response = await fetch(`${API_URL}/api/image/generate-excel`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({})
        });
        
        if (!response.ok) throw new Error('Download failed');
        
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = 'imagenes_' + new Date().getTime() + '.xlsx';
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        window.URL.revokeObjectURL(url);
    } catch (error) {
        addMessage('❌ Error descargando Excel: ' + error.message, 'bot');
    }
}

async function downloadImageAsWord() {
    try {
        const response = await fetch(`${API_URL}/api/image/generate-word`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({})
        });
        
        if (!response.ok) throw new Error('Download failed');
        
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = 'imagenes_' + new Date().getTime() + '.docx';
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        window.URL.revokeObjectURL(url);
    } catch (error) {
        addMessage('❌ Error descargando Word: ' + error.message, 'bot');
    }
}

async function downloadImageAsPDF() {
    try {
        const response = await fetch(`${API_URL}/api/image/generate-pdf`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({})
        });
        
        if (!response.ok) throw new Error('Download failed');
        
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = 'imagenes_' + new Date().getTime() + '.pdf';
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        window.URL.revokeObjectURL(url);
    } catch (error) {
        addMessage('❌ Error descargando PDF: ' + error.message, 'bot');
    }
}
