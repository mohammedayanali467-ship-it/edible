// Frontend JavaScript for AI Product Discovery Chat

// Auto-detect API URL based on current host
const API_BASE_URL = (() => {
    const origin = window.location.origin;
    // If accessing via file:// or different port, use localhost:8000
    if (origin.includes('localhost') || origin.includes('127.0.0.1')) {
        // Check if we're on port 8000, if not, use explicit localhost:8000
        if (origin.includes(':8000')) {
            return origin;
        }
        return 'http://localhost:8000';
    }
    return origin;
})();

console.log('API Base URL:', API_BASE_URL);
const chatMessages = document.getElementById('chatMessages');
const chatInput = document.getElementById('chatInput');
const sendButton = document.getElementById('sendButton');
const loading = document.getElementById('loading');
const productResults = document.getElementById('productResults');

let conversationHistory = [];

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    console.log('Page loaded, initializing chat...');
    console.log('API Base URL:', API_BASE_URL);
    
    // Test API connection on load and update status
    updateConnectionStatus();
    
    function updateConnectionStatus() {
        const statusIndicator = document.getElementById('statusIndicator');
        const statusText = document.getElementById('statusText');
        
        if (!statusIndicator || !statusText) return;
        
        fetch(`${API_BASE_URL}/health`)
            .then(r => {
                if (r.ok) {
                    statusIndicator.style.color = '#4CAF50';
                    statusText.textContent = 'Connected';
                    console.log('Server health check: OK');
                } else {
                    throw new Error('Server returned error');
                }
            })
            .catch(err => {
                statusIndicator.style.color = '#f44336';
                statusText.textContent = 'Not connected - Make sure server is running on port 8000';
                console.error('Server not reachable:', err);
            });
    }
    
    chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    sendButton.addEventListener('click', sendMessage);
    
    console.log('Chat initialized successfully');
});

async function sendMessage() {
    const message = chatInput.value.trim();
    if (!message) return;

    // Add user message to UI
    addMessage('user', message);
    chatInput.value = '';
    sendButton.disabled = true;
    showLoading(true);

    // Add to conversation history
    conversationHistory.push({
        role: 'user',
        content: message
    });

    try {
        console.log('Sending request to:', `${API_BASE_URL}/api/chat`);
        const response = await fetch(`${API_BASE_URL}/api/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: message,
                conversation_history: conversationHistory
            })
        });

        console.log('Response status:', response.status);

        if (!response.ok) {
            const errorText = await response.text();
            console.error('Error response:', errorText);
            throw new Error(`HTTP error! status: ${response.status} - ${errorText}`);
        }

        const data = await response.json();
        console.log('Response data:', data);

        // Add bot response to conversation history
        conversationHistory.push({
            role: 'assistant',
            content: data.response
        });

        // Display bot response
        addMessage('bot', data.response);

        // Display products if any
        if (data.products && data.products.length > 0) {
            displayProducts(data.products);
        } else {
            hideProducts();
        }

    } catch (error) {
        console.error('Error:', error);
        let errorMessage = `I'm sorry, I encountered an error: ${error.message}. `;
        
        // Provide helpful error messages
        if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
            errorMessage += 'Please make sure the backend server is running on http://localhost:8000. ';
            errorMessage += 'You can start it by running: uvicorn main:app --reload --port 8000';
        } else if (error.message.includes('CORS')) {
            errorMessage += 'There is a CORS issue. Please access the page through http://localhost:8000 instead of file://';
        } else {
            errorMessage += 'Please check the browser console for more details.';
        }
        
        addMessage('bot', errorMessage);
    } finally {
        showLoading(false);
        sendButton.disabled = false;
        chatInput.focus();
    }
}

function addMessage(role, content) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}-message`;
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    
    // Format content (preserve line breaks and basic formatting)
    const formattedContent = formatMessage(content);
    contentDiv.innerHTML = formattedContent;
    
    messageDiv.appendChild(contentDiv);
    chatMessages.appendChild(messageDiv);
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function formatMessage(text) {
    // Convert markdown-like formatting to HTML
    let formatted = text
        .replace(/\n/g, '<br>')
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>');
    
    return formatted;
}

function displayProducts(products) {
    productResults.innerHTML = '<h3 style="margin-bottom: 10px; color: #333;">🎁 Recommended Products</h3>';
    
    const grid = document.createElement('div');
    grid.className = 'product-grid';
    
    products.forEach(product => {
        const card = createProductCard(product);
        grid.appendChild(card);
    });
    
    productResults.appendChild(grid);
    productResults.classList.add('show');
    
    // Scroll to products
    setTimeout(() => {
        productResults.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }, 100);
}

function createProductCard(product) {
    const card = document.createElement('div');
    card.className = 'product-card';
    
    const name = product.name || product.title || 'Unknown Product';
    const price = product.price || product.priceDisplay || 'Price not available';
    const description = product.description || product.shortDescription || '';
    const productId = product.id || product.sku || '';
    
    card.innerHTML = `
        <h4>${escapeHtml(name)}</h4>
        <div class="price">${escapeHtml(price)}</div>
        <div class="description">${escapeHtml(description.substring(0, 100))}${description.length > 100 ? '...' : ''}</div>
        <div class="product-id">ID: ${escapeHtml(productId)}</div>
    `;
    
    // Add click handler to ask about this product
    card.addEventListener('click', () => {
        chatInput.value = `Tell me more about ${name}`;
        chatInput.focus();
    });
    
    return card;
}

function hideProducts() {
    productResults.classList.remove('show');
    productResults.innerHTML = '';
}

function showLoading(show) {
    loading.style.display = show ? 'block' : 'none';
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

