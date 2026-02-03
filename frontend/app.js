const API_URL = 'http://localhost:8000';

// State
let token = localStorage.getItem('token');
let currentUser = JSON.parse(localStorage.getItem('user'));
let currentDocument = null;
let isLogin = true;

// DOM Elements
const authContainer = document.getElementById('authContainer');
const appContainer = document.getElementById('appContainer');
const authForm = document.getElementById('authForm');
const authTitle = document.getElementById('authTitle');
const authSubmitBtn = document.getElementById('authSubmitBtn');
const authSwitchText = document.getElementById('authSwitchText');
const authSwitchLink = document.getElementById('authSwitchLink');
const usernameGroup = document.getElementById('usernameGroup');
const errorMessage = document.getElementById('errorMessage');

const pdfFileInput = document.getElementById('pdfFile');
const selectedFileName = document.getElementById('selectedFileName');
const uploadBtn = document.getElementById('uploadBtn');
const documentList = document.getElementById('documentList');
const chatContainer = document.getElementById('chatContainer');
const messageInput = document.getElementById('messageInput');
const sendBtn = document.getElementById('sendBtn');
const logoutBtn = document.getElementById('logoutBtn');

// Initialize
if (token && currentUser) {
    showApp();
    loadDocuments();
} else {
    showAuth();
}

// Auth Functions
authSwitchLink.addEventListener('click', (e) => {
    e.preventDefault();
    isLogin = !isLogin;
    
    if (isLogin) {
        authTitle.textContent = 'Login';
        authSubmitBtn.textContent = 'Login';
        authSwitchText.textContent = "Don't have an account?";
        authSwitchLink.textContent = 'Register';
        usernameGroup.style.display = 'none';
    } else {
        authTitle.textContent = 'Register';
        authSubmitBtn.textContent = 'Register';
        authSwitchText.textContent = 'Already have an account?';
        authSwitchLink.textContent = 'Login';
        usernameGroup.style.display = 'block';
    }
    
    hideError();
});

authForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    hideError();
    
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;
    const username = document.getElementById('username').value;
    
    try {
        const endpoint = isLogin ? '/auth/login' : '/auth/register';
        const body = isLogin 
            ? { email, password }
            : { email, password, username };
        
        const response = await fetch(`${API_URL}${endpoint}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(body),
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Authentication failed');
        }
        
        const data = await response.json();
        token = data.access_token;
        currentUser = data.user;
        
        localStorage.setItem('token', token);
        localStorage.setItem('user', JSON.stringify(currentUser));
        
        showApp();
        loadDocuments();
    } catch (error) {
        showError(error.message);
    }
});

logoutBtn.addEventListener('click', () => {
    token = null;
    currentUser = null;
    currentDocument = null;
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    showAuth();
});

// Document Functions
pdfFileInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (file) {
        selectedFileName.textContent = `Selected: ${file.name}`;
        selectedFileName.classList.remove('hidden');
        uploadBtn.disabled = false;
    } else {
        selectedFileName.classList.add('hidden');
        uploadBtn.disabled = true;
    }
});

uploadBtn.addEventListener('click', async () => {
    const file = pdfFileInput.files[0];
    if (!file) return;
    
    uploadBtn.disabled = true;
    uploadBtn.textContent = 'Uploading...';
    
    try {
        const formData = new FormData();
        formData.append('file', file);
        
        const response = await fetch(`${API_URL}/documents/upload`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
            },
            body: formData,
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Upload failed');
        }
        
        const document = await response.json();
        
        // Reset form
        pdfFileInput.value = '';
        selectedFileName.classList.add('hidden');
        uploadBtn.textContent = 'Upload & Process';
        
        // Reload documents
        await loadDocuments();
        
        // Select the newly uploaded document
        selectDocument(document);
    } catch (error) {
        alert(`Error: ${error.message}`);
        uploadBtn.disabled = false;
        uploadBtn.textContent = 'Upload & Process';
    }
});

async function loadDocuments() {
    try {
        const response = await fetch(`${API_URL}/documents`, {
            headers: {
                'Authorization': `Bearer ${token}`,
            },
        });
        
        if (!response.ok) throw new Error('Failed to load documents');
        
        const documents = await response.json();
        
        documentList.innerHTML = '';
        
        if (documents.length === 0) {
            documentList.innerHTML = '<div style="text-align: center; color: #666; padding: 20px;">No documents yet</div>';
            return;
        }
        
        documents.forEach(doc => {
            const docItem = document.createElement('div');
            docItem.className = 'document-item';
            docItem.innerHTML = `
                <span>${doc.filename}</span>
                <button class="delete-doc-btn" onclick="deleteDocument(${doc.id}, event)">🗑️</button>
            `;
            
            docItem.addEventListener('click', () => selectDocument(doc));
            
            if (currentDocument && currentDocument.id === doc.id) {
                docItem.classList.add('active');
            }
            
            documentList.appendChild(docItem);
        });
    } catch (error) {
        console.error('Error loading documents:', error);
    }
}

function selectDocument(doc) {
    currentDocument = doc;
    chatContainer.innerHTML = `
        <div class="no-document-message">
            <h2>📄 ${doc.filename}</h2>
            <p>Ask questions about this document</p>
        </div>
    `;
    messageInput.disabled = false;
    sendBtn.disabled = false;
    
    // Update active state
    document.querySelectorAll('.document-item').forEach(item => {
        item.classList.remove('active');
    });
    event.target.closest('.document-item')?.classList.add('active');
    
    // Load chat history
    loadChatHistory(doc.id);
}

async function deleteDocument(docId, event) {
    event.stopPropagation();
    
    if (!confirm('Are you sure you want to delete this document?')) {
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/documents/${docId}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${token}`,
            },
        });
        
        if (!response.ok) throw new Error('Failed to delete document');
        
        if (currentDocument && currentDocument.id === docId) {
            currentDocument = null;
            chatContainer.innerHTML = `
                <div class="no-document-message">
                    <h2>👋 Welcome!</h2>
                    <p>Upload a PDF document to start chatting</p>
                </div>
            `;
            messageInput.disabled = true;
            sendBtn.disabled = true;
        }
        
        await loadDocuments();
    } catch (error) {
        alert(`Error: ${error.message}`);
    }
}

async function loadChatHistory(docId) {
    try {
        const response = await fetch(`${API_URL}/chat/history/${docId}`, {
            headers: {
                'Authorization': `Bearer ${token}`,
            },
        });
        
        if (!response.ok) return;
        
        const history = await response.json();
        
        if (history.length > 0) {
            chatContainer.innerHTML = '';
            history.reverse().forEach(item => {
                addMessage(item.question, 'user', false);
                addMessage(item.answer, 'assistant', false);
            });
        }
    } catch (error) {
        console.error('Error loading chat history:', error);
    }
}

// Chat Functions
sendBtn.addEventListener('click', sendMessage);
messageInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

async function sendMessage() {
    const question = messageInput.value.trim();
    if (!question || !currentDocument) return;
    
    // Clear input
    messageInput.value = '';
    
    // Add user message
    addMessage(question, 'user');
    
    // Disable input while processing
    messageInput.disabled = true;
    sendBtn.disabled = true;
    
    // Add loading indicator
    const loadingDiv = addMessage('Thinking...', 'assistant');
    
    try {
        const response = await fetch(`${API_URL}/chat/stream`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                document_id: currentDocument.id,
                question: question,
            }),
        });
        
        if (!response.ok) {
            throw new Error('Failed to get response');
        }
        
        // Remove loading indicator
        loadingDiv.remove();
        
        // Create message div for streaming
        const messageDiv = addMessage('', 'assistant');
        const contentDiv = messageDiv.querySelector('.message-content');
        
        // Stream the response
        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let fullText = '';
        
        while (true) {
            const { done, value } = await reader.read();
            if (done) break;
            
            const chunk = decoder.decode(value);
            fullText += chunk;
            contentDiv.textContent = fullText;
            
            // Auto-scroll to bottom
            chatContainer.scrollTop = chatContainer.scrollHeight;
        }
        
    } catch (error) {
        loadingDiv.remove();
        addMessage(`Error: ${error.message}`, 'assistant');
    } finally {
        messageInput.disabled = false;
        sendBtn.disabled = false;
        messageInput.focus();
    }
}

function addMessage(text, sender, scroll = true) {
    if (chatContainer.querySelector('.no-document-message')) {
        chatContainer.innerHTML = '';
    }
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}`;
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    contentDiv.textContent = text;
    
    messageDiv.appendChild(contentDiv);
    chatContainer.appendChild(messageDiv);
    
    if (scroll) {
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }
    
    return messageDiv;
}

// UI Functions
function showAuth() {
    authContainer.classList.remove('hidden');
    appContainer.classList.add('hidden');
}

function showApp() {
    authContainer.classList.add('hidden');
    appContainer.classList.remove('hidden');
}

function showError(message) {
    errorMessage.textContent = message;
    errorMessage.classList.remove('hidden');
}

function hideError() {
    errorMessage.classList.add('hidden');
}

// Make deleteDocument available globally
window.deleteDocument = deleteDocument;
