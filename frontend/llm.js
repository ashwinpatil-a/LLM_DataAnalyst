let isLoading = false;
let currentFile = null;

// DOM Elements
const fileUploadArea = document.getElementById('fileUploadArea');
const fileInput = document.getElementById('fileInput');
const uploadIcon = document.getElementById('uploadIcon');
const uploadTitle = document.getElementById('uploadTitle');
const uploadProgress = document.getElementById('uploadProgress');
const chatHistory = document.getElementById('chatHistory');
const messageForm = document.getElementById('messageForm');
const messageInput = document.getElementById('messageInput');
const sendButton = document.getElementById('sendButton');

const homePage = document.getElementById('homePage');
const analyticsPage = document.getElementById('analyticsPage');
const analyticsPrompt = document.getElementById('analyticsPrompt');
const runAnalytics = document.getElementById('runAnalytics');
const analyticsOutput = document.getElementById('analyticsOutput');
const analyticsChatHistory = document.getElementById('analyticsChatHistory');
const analyticsForm = document.getElementById('analyticsForm');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initializeEventListeners();
    updateSendButtonState();
});

// Event Listeners
function initializeEventListeners() {
    fileUploadArea.addEventListener('click', () => fileInput.click());

    fileUploadArea.addEventListener('dragover', e => {
        e.preventDefault();
        fileUploadArea.classList.add('drag-over');
    });
    fileUploadArea.addEventListener('dragleave', e => {
        e.preventDefault();
        fileUploadArea.classList.remove('drag-over');
    });
    fileUploadArea.addEventListener('drop', e => {
        e.preventDefault();
        fileUploadArea.classList.remove('drag-over');
        if (e.dataTransfer.files.length > 0) prepareFile(e.dataTransfer.files[0]);
    });

    fileInput.addEventListener('change', () => {
        if (fileInput.files.length > 0) prepareFile(fileInput.files[0]);
    });

    messageForm.addEventListener('submit', handleMessageSubmit);
    messageInput.addEventListener('input', updateSendButtonState);

    analyticsForm.addEventListener('submit', handleAnalyticsSubmit);
}

// Prepare File
function prepareFile(file) {
    currentFile = file;
    uploadIcon.textContent = '⏳';
    uploadTitle.textContent = 'Uploading...';
    uploadProgress.style.display = 'block';
    fileUploadArea.classList.add('loading');

    setTimeout(() => {
        uploadIcon.textContent = '✅';
        uploadTitle.textContent = `File ready: ${file.name}`;
        uploadProgress.style.display = 'none';
        fileUploadArea.classList.remove('loading');

        addMessage(chatHistory, 'assistant', `Successfully uploaded "${file.name}". Now type a query and click "Send" to analyze.`);
    }, 1000);
}

// Handle Message on Home Page
function handleMessageSubmit(e) {
    e.preventDefault();
    const content = messageInput.value.trim();
    if (!content || isLoading || !currentFile) return;

    addMessage(chatHistory, 'user', content);
    messageInput.value = '';
    updateSendButtonState();

    isLoading = true;
    addMessage(chatHistory, 'assistant', `Processing "${content}"...`);

    setTimeout(() => {
        isLoading = false;
        updateSendButtonState();

        // Switch to Analytics Page
        homePage.style.display = 'none';
        analyticsPage.style.display = 'block';

        // Show result in analytics output
        analyticsOutput.innerHTML = `<h3>Results for: "${content}"</h3>
                                     <p>Demo insights / chart here...</p>`;

        // Add to analytics chat history
        addMessage(analyticsChatHistory, 'user', content);
        addMessage(analyticsChatHistory, 'assistant', `Demo insights generated for "${content}".`);
    }, 1000);
}

// Handle Analytics Queries on Analytics Page
function handleAnalyticsSubmit(e) {
    e.preventDefault();
    const content = analyticsPrompt.value.trim();
    if (!content) return;

    addMessage(analyticsChatHistory, 'user', content);
    analyticsPrompt.value = '';

    setTimeout(() => {
        analyticsOutput.innerHTML = `<h3>Results for: "${content}"</h3>
                                     <p>More demo insights...</p>`;
        addMessage(analyticsChatHistory, 'assistant', `Insights generated for "${content}".`);
    }, 1000);
}

// Utility Functions
function addMessage(container, type, content) {
    const msg = document.createElement('div');
    msg.className = `message ${type}`;
    msg.innerHTML = `<div class="message-avatar">${type==='user'?'👤':'🤖'}</div>
                     <div class="message-content">${content}</div>`;
    container.appendChild(msg);
    container.scrollTop = container.scrollHeight;
}

function updateSendButtonState() {
    sendButton.disabled = messageInput.value.trim() === '' || isLoading || !currentFile;
}

