class AngryBossTTS {
    constructor() {
        // Core elements
        this.messageInput = document.getElementById('messageInput');
        this.usernameInput = document.getElementById('usernameInput');
        this.sendBtn = document.getElementById('sendBtn');
        this.audioPlayer = document.getElementById('audioPlayer');
        this.bossCharacter = document.getElementById('bossCharacter');
        this.queueCount = document.getElementById('queueCount');
        
        // State management
        this.isProcessing = false;
        this.audioQueue = [];
        this.currentlyPlaying = null;

        this.bindEvents();
        this.startQueueUpdates();
        
        console.log('Angry Boss TTS application initialized');
    }

    bindEvents() {
        // Send button click
        this.sendBtn.addEventListener('click', () => this.sendMessage());
        
        // Enter key in message input
        this.messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.sendMessage();
            }
        });
        
        // Audio player events
        this.audioPlayer.addEventListener('ended', () => {
            this.onAudioEnded();
        });
        
        this.audioPlayer.addEventListener('error', () => {
            console.error('Audio playback error');
            this.onAudioEnded();
        });
    }

    async sendMessage() {
        const message = this.messageInput.value.trim();
        const username = this.usernameInput.value.trim() || 'Viewer';

        if (!message || this.isProcessing) return;

        this.isProcessing = true;
        this.sendBtn.disabled = true;
        this.sendBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';

        try {
            const response = await fetch('/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ message, username })
            });

            const data = await response.json();
            
            if (data.success) {
                if (data.spam_filtered) {
                    console.log('Message filtered as spam');
                } else {
                    this.addToAudioQueue(data.audio_filename, data.response);
                }
                this.messageInput.value = '';
            } else {
                console.error('Error:', data.error);
            }

        } catch (error) {
            console.error('Network error:', error);
        } finally {
            this.isProcessing = false;
            this.sendBtn.disabled = false;
            this.sendBtn.innerHTML = '<i class="fas fa-paper-plane"></i>';
        }
    }

    addToAudioQueue(filename, response) {
        const audioItem = {
            filename,
            response,
            url: `/static/audio/${filename}`
        };
        
        this.audioQueue.push(audioItem);
        this.updateQueueDisplay();
        this.processAudioQueue();
    }

    async processAudioQueue() {
        if (this.currentlyPlaying || this.audioQueue.length === 0) return;

        const audioItem = this.audioQueue.shift();
        this.currentlyPlaying = audioItem;
        
        this.updateQueueDisplay();
        this.startSpeaking();

        try {
            // Wait for audio file to be ready
            await this.waitForAudioFile(audioItem.url);
            
            this.audioPlayer.src = audioItem.url;
            await this.audioPlayer.play();
        } catch (error) {
            console.error('Error playing audio:', error);
            this.onAudioEnded();
        }
    }

    async waitForAudioFile(url, maxAttempts = 20) {
        for (let i = 0; i < maxAttempts; i++) {
            try {
                const response = await fetch(url, { method: 'HEAD' });
                if (response.ok) return;
            } catch (error) {
                // File not ready yet
            }
            await new Promise(resolve => setTimeout(resolve, 500));
        }
        throw new Error('Audio file not available');
    }

    onAudioEnded() {
        this.currentlyPlaying = null;
        this.stopSpeaking();
        this.updateQueueDisplay();
        
        // Process next item in queue
        setTimeout(() => this.processAudioQueue(), 500);
    }

    startSpeaking() {
        this.bossCharacter.classList.add('speaking');
    }

    stopSpeaking() {
        this.bossCharacter.classList.remove('speaking');
    }

    updateQueueDisplay() {
        this.queueCount.textContent = this.audioQueue.length;
    }

    startQueueUpdates() {
        setInterval(() => {
            this.updateQueueFromServer();
        }, 2000);
    }

    async updateQueueFromServer() {
        try {
            const response = await fetch('/queue/status');
            const data = await response.json();
            
            if (data.success) {
                // Update queue count if different from local count
                if (data.queue_size !== this.audioQueue.length && !this.currentlyPlaying) {
                    this.queueCount.textContent = data.queue_size;
                }
            }
        } catch (error) {
            // Silent fail for status updates
        }
    }
}

// Initialize the application when page loads
document.addEventListener('DOMContentLoaded', () => {
    new AngryBossTTS();
});