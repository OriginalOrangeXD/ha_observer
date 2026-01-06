/* HA Log Debugger - Main JavaScript */

// Utility function for API calls
async function apiCall(endpoint, method = 'GET', data = null) {
    const options = {
        method,
        headers: {
            'Content-Type': 'application/json'
        }
    };

    if (data && (method === 'POST' || method === 'PUT')) {
        options.body = JSON.stringify(data);
    }

    const response = await fetch(endpoint, options);
    return response.json();
}

// Auto-scroll log viewer to bottom
document.addEventListener('DOMContentLoaded', () => {
    const logViewer = document.querySelector('.log-viewer');
    if (logViewer) {
        logViewer.scrollTop = logViewer.scrollHeight;
    }
});

// Simple markdown-like formatting for analysis results
function formatAnalysis(text) {
    if (!text) return '';

    // Convert **bold** to <strong>
    text = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');

    // Convert *italic* to <em>
    text = text.replace(/\*(.*?)\*/g, '<em>$1</em>');

    // Convert `code` to <code>
    text = text.replace(/`(.*?)`/g, '<code>$1</code>');

    // Convert headers
    text = text.replace(/^### (.*$)/gm, '<h3>$1</h3>');
    text = text.replace(/^## (.*$)/gm, '<h2>$1</h2>');
    text = text.replace(/^# (.*$)/gm, '<h1>$1</h1>');

    // Convert line breaks
    text = text.replace(/\n/g, '<br>');

    // Convert bullet points
    text = text.replace(/<br>- /g, '<br>• ');

    return text;
}

// Apply formatting to analysis results
document.addEventListener('DOMContentLoaded', () => {
    const resultContent = document.querySelector('.result-content');
    if (resultContent) {
        const text = resultContent.textContent;
        resultContent.innerHTML = formatAnalysis(text);
    }
});

// Confirmation dialogs
function confirmAction(message) {
    return confirm(message);
}

// Show loading state on buttons
function setButtonLoading(button, loading, originalText = null) {
    if (loading) {
        button.dataset.originalText = button.textContent;
        button.textContent = 'Loading...';
        button.disabled = true;
    } else {
        button.textContent = originalText || button.dataset.originalText || 'Submit';
        button.disabled = false;
    }
}

// Toast notifications (simple implementation)
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    toast.style.cssText = `
        position: fixed;
        bottom: 20px;
        right: 20px;
        padding: 1rem 1.5rem;
        background: ${type === 'error' ? '#f44336' : type === 'success' ? '#4caf50' : '#2196f3'};
        color: white;
        border-radius: 4px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.2);
        z-index: 1000;
        animation: slideIn 0.3s ease;
    `;

    document.body.appendChild(toast);

    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

// Add animation styles
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
`;
document.head.appendChild(style);

// Periodic refresh for processing status
function startStatusPolling(requestId, ingressPath) {
    const interval = setInterval(async () => {
        try {
            const response = await fetch(`${ingressPath}api/request/${requestId}/status`);
            const data = await response.json();

            if (data.status !== 'processing') {
                clearInterval(interval);
                window.location.reload();
            }
        } catch (err) {
            console.error('Error polling status:', err);
        }
    }, 3000);

    // Stop polling after 5 minutes
    setTimeout(() => clearInterval(interval), 300000);
}
