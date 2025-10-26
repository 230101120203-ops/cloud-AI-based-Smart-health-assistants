// Global variables
let chatHistory = [];

// DOM Content Loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

// Initialize the application
function initializeApp() {
    updateCurrentTime();
    setupEventListeners();
    checkSystemHealth();
    
    // Update time every minute
    setInterval(updateCurrentTime, 60000);
}

// Update current time in chat
function updateCurrentTime() {
    const now = new Date();
    const timeString = now.toLocaleTimeString('en-US', { 
        hour: '2-digit', 
        minute: '2-digit',
        hour12: true 
    });
    document.getElementById('currentTime').textContent = timeString;
}

// Setup event listeners
function setupEventListeners() {
    const messageInput = document.getElementById('messageInput');
    const sendButton = document.getElementById('sendButton');

    // Enter key to send message
    messageInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });

    // Input validation
    messageInput.addEventListener('input', function() {
        sendButton.disabled = this.value.trim() === '';
    });

    // Auto-focus input
    messageInput.focus();
}

// Send message function
async function sendMessage() {
    const messageInput = document.getElementById('messageInput');
    const userMessage = messageInput.value.trim();
    
    if (!userMessage) {
        showError('Please describe your symptoms');
        return;
    }

    // Add user message to chat
    addMessageToChat(userMessage, 'user');
    messageInput.value = '';

    // Show loading
    showLoading(true);

    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: userMessage
            })
        });

        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Network response was not ok');
        }

        handleBotResponse(data);
        
    } catch (error) {
        console.error('Error:', error);
        addMessageToChat('Sorry, I encountered an error. Please try again.', 'bot');
    } finally {
        showLoading(false);
    }
}

// Handle bot response
function handleBotResponse(data) {
    switch (data.type) {
        case 'greeting':
            addMessageToChat(data.message, 'bot');
            break;
            
        case 'thanks':
            addMessageToChat(data.message, 'bot');
            break;

        case 'goodbye':
            addMessageToChat(data.message, 'bot');
            break;
            
        case 'no_symptoms':
            let noSymptomsMessage = `<strong>${data.message}</strong>`;
            if (data.suggested_phrases) {
                noSymptomsMessage += `<div class="quick-tips">
                    <strong>💡 Try describing symptoms like:</strong>
                    <div class="tip-buttons">` +
                    data.suggested_phrases.map(phrase => 
                        `<button class="tip-btn" onclick="quickMessage('${phrase}')">${phrase}</button>`
                    ).join('') +
                    `</div></div>`;
            }
            addMessageToChat(noSymptomsMessage, 'bot');
            break;
            
        case 'diagnosis':
            displayDiagnosis(data);
            break;
            
        case 'fallback':
            let fallbackMessage = `<strong>${data.message}</strong>`;
            if (data.general_advice) {
                fallbackMessage += `<div class="general-advice">
                    <strong>General Advice:</strong>
                    <ul>` +
                    data.general_advice.map(advice => `<li>${advice}</li>`).join('') +
                    `</ul></div>`;
            }
            addMessageToChat(fallbackMessage, 'bot');
            break;
            
        case 'error':
            addMessageToChat(`<strong>Error:</strong> ${data.message}`, 'bot');
            break;
            
        default:
            addMessageToChat("I'm not sure how to respond to that. Please describe your symptoms clearly.", 'bot');
    }
}

// Display diagnosis results
function displayDiagnosis(data) {
    let diagnosisHTML = `
        <div class="diagnosis-result">
            <div class="diagnosis-header">
                <strong>${data.message}</strong>
            </div>
    `;

    if (data.symptoms_detected && data.symptoms_detected.length > 0) {
        diagnosisHTML += `
            <div class="detected-symptoms">
                <strong>🔍 Detected Symptoms:</strong> 
                <span class="symptoms-list">${data.symptoms_detected.map(s => s.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())).join(', ')}</span>
            </div>
        `;
    }

    if (data.predictions && data.predictions.length > 0) {
        diagnosisHTML += `<div class="predictions-container">`;
        
        data.predictions.forEach((prediction, index) => {
            const severityClass = `severity-${prediction.severity || 'medium'}`;
            
            diagnosisHTML += `
                <div class="prediction-card ${severityClass}">
                    <div class="prediction-header">
                        <span class="disease-name">${prediction.disease}</span>
                        <span class="probability-badge">${prediction.probability}%</span>
                    </div>
                    ${prediction.description ? `<div class="prediction-description">${prediction.description}</div>` : ''}
                    ${prediction.precautions && prediction.precautions.length > 0 ? `
                        <div class="precautions-list">
                            <h4><i class="fas fa-lightbulb"></i> Recommended Actions:</h4>
                            <ul>
                                ${prediction.precautions.map(precaution => `<li>${precaution}</li>`).join('')}
                            </ul>
                        </div>
                    ` : ''}
                </div>
            `;
        });
        
        diagnosisHTML += `</div>`;
    }

    diagnosisHTML += `
        <div class="disclaimer-box">
            <strong>⚠️ Important:</strong> ${data.disclaimer || 'This is an AI-assisted suggestion. Please consult a healthcare professional for proper diagnosis and treatment.'}
        </div>
    </div>`;

    addMessageToChat(diagnosisHTML, 'bot');
}

// Add message to chat
function addMessageToChat(message, sender) {
    const chatMessages = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}-message`;
    
    const avatarIcon = sender === 'user' ? 'fas fa-user' : 'fas fa-robot';
    const avatarClass = sender === 'user' ? 'user-avatar' : 'bot-avatar';
    
    const now = new Date();
    const timeString = now.toLocaleTimeString('en-US', { 
        hour: '2-digit', 
        minute: '2-digit',
        hour12: true 
    });

    messageDiv.innerHTML = `
        <div class="message-avatar ${avatarClass}">
            <i class="${avatarIcon}"></i>
        </div>
        <div class="message-content">
            <div class="message-text">${message}</div>
            <div class="message-time">${timeString}</div>
        </div>
    `;

    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    // Add to chat history
    chatHistory.push({
        sender: sender,
        message: message,
        timestamp: now
    });
}

// Quick message function
function quickMessage(message) {
    document.getElementById('messageInput').value = message;
    sendMessage();
}

// Clear chat
function clearChat() {
    const chatMessages = document.getElementById('chatMessages');
    const welcomeMessages = chatMessages.querySelectorAll('.bot-message');
    
    // Keep only the first two welcome messages
    const messagesToRemove = Array.from(chatMessages.children).slice(2);
    messagesToRemove.forEach(msg => msg.remove());
    
    chatHistory = chatHistory.slice(0, 2);
    
    // Clear input
    document.getElementById('messageInput').value = '';
    document.getElementById('messageInput').focus();
}

// Show loading indicator
function showLoading(show) {
    const loadingOverlay = document.getElementById('loadingOverlay');
    loadingOverlay.style.display = show ? 'flex' : 'none';
}

// Show error message
function showError(message) {
    const errorHTML = `
        <div class="error-message">
            <i class="fas fa-exclamation-triangle"></i>
            <strong>Error:</strong> ${message}
        </div>
    `;
    addMessageToChat(errorHTML, 'bot');
}

// Check system health
async function checkSystemHealth() {
    try {
        const response = await fetch('/api/health');
        const data = await response.json();
        
        if (data.status === 'healthy') {
            console.log('✅ System is healthy and ready');
            
            if (!data.model_loaded) {
                addMessageToChat('⚠️ System is running in limited mode. Some features may not be available.', 'bot');
            }
        }
    } catch (error) {
        console.error('Health check failed:', error);
        addMessageToChat('⚠️ Unable to connect to the health service. Please check your connection.', 'bot');
    }
}

// Text-to-speech function
function speakDescription() {
    if ('speechSynthesis' in window) {
        const lastBotMessage = chatHistory
            .filter(msg => msg.sender === 'bot')
            .pop();
            
        if (lastBotMessage) {
            // Extract text content from HTML
            const tempDiv = document.createElement('div');
            tempDiv.innerHTML = lastBotMessage.message;
            const textContent = tempDiv.textContent || tempDiv.innerText || '';
            
            // Stop any ongoing speech
            window.speechSynthesis.cancel();
            
            const speech = new SpeechSynthesisUtterance();
            speech.text = textContent;
            speech.rate = 0.8;
            speech.pitch = 1;
            speech.volume = 1;
            speech.lang = 'en-US';
            
            window.speechSynthesis.speak(speech);
        } else {
            showError('No message to read aloud');
        }
    } else {
        showError('Text-to-speech is not supported in your browser');
    }
}

// Stop speech function
function stopSpeech() {
    if ('speechSynthesis' in window) {
        window.speechSynthesis.cancel();
    }
}

// Export chat history
function exportChatHistory() {
    if (chatHistory.length <= 2) { // Only welcome messages
        showError('No conversation to export');
        return;
    }

    const chatText = chatHistory.map(entry => {
        const sender = entry.sender === 'user' ? 'You' : 'Health Assistant';
        // Extract text content from HTML messages
        const tempDiv = document.createElement('div');
        tempDiv.innerHTML = entry.message;
        const textContent = tempDiv.textContent || tempDiv.innerText || '';
        
        return `${sender} (${entry.timestamp.toLocaleString()}):\n${textContent}\n`;
    }).join('\n' + '='.repeat(50) + '\n\n');
    
    const blob = new Blob([chatText], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `health-chat-${new Date().toISOString().split('T')[0]}.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    
    // Show success message
    addMessageToChat('✅ Chat history exported successfully!', 'bot');
}

// Handle browser visibility change
document.addEventListener('visibilitychange', function() {
    if (!document.hidden) {
        document.getElementById('messageInput').focus();
    }
});

// Auto-scroll to bottom when new messages are added
function scrollToBottom() {
    const chatMessages = document.getElementById('chatMessages');
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Handle page resize
window.addEventListener('resize', function() {
    scrollToBottom();
});

// Enhanced error handling for fetch requests
function handleFetchError(error) {
    console.error('Fetch error:', error);
    if (error.name === 'TypeError') {
        showError('Network error. Please check your internet connection.');
    } else {
        showError('An unexpected error occurred. Please try again.');
    }
}

// Rate limiting helper
let lastMessageTime = 0;
const MESSAGE_DELAY = 1000; // 1 second between messages

function canSendMessage() {
    const now = Date.now();
    if (now - lastMessageTime < MESSAGE_DELAY) {
        showError('Please wait a moment before sending another message.');
        return false;
    }
    lastMessageTime = now;
    return true;
}

// Update sendMessage function with rate limiting
async function sendMessage() {
    if (!canSendMessage()) {
        return;
    }

    const messageInput = document.getElementById('messageInput');
    const userMessage = messageInput.value.trim();
    
    if (!userMessage) {
        showError('Please describe your symptoms');
        return;
    }

    // Add user message to chat
    addMessageToChat(userMessage, 'user');
    messageInput.value = '';

    // Show loading
    showLoading(true);

    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: userMessage
            })
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        handleBotResponse(data);
        
    } catch (error) {
        handleFetchError(error);
    } finally {
        showLoading(false);
    }
}