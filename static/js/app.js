class AngryBossTTS {
    constructor() {
        this.audioQueue = [];
        this.isPlaying = false;
        this.isMuted = false;
        this.currentAudio = null;
        
        this.initializeElements();
        this.bindEvents();
        this.startStatusUpdates();
        this.refreshYouTubeStats();
        this.refreshMemoryStats();
    }

    initializeElements() {
        // Form elements
        this.chatForm = document.getElementById('chatForm');
        this.messageInput = document.getElementById('messageInput');
        this.usernameInput = document.getElementById('username');
        this.sendButton = document.getElementById('sendButton');
        
        // Display elements
        this.statusDisplay = document.getElementById('statusDisplay');
        this.queueSize = document.getElementById('queueSize');
        this.processingStatus = document.getElementById('processingStatus');
        this.recentMessages = document.getElementById('recentMessages');
        this.speakingIndicator = document.getElementById('speakingIndicator');
        this.bossMouth = document.getElementById('bossMouth');
        
        // Control elements
        this.muteButton = document.getElementById('muteButton');
        this.clearQueueButton = document.getElementById('clearQueueButton');
        this.refreshStatsButton = document.getElementById('refreshStatsButton');
        
        // YouTube elements
        this.subscriberCount = document.getElementById('subscriberCount');
        this.videoCount = document.getElementById('videoCount');
        this.angryInsight = document.getElementById('angryInsight');
        
        // Memory elements
        this.totalConversations = document.getElementById('totalConversations');
        this.uniqueUsers = document.getElementById('uniqueUsers');
        this.responseVariations = document.getElementById('responseVariations');
        this.spamFiltered = document.getElementById('spamFiltered');
        this.memoryInsight = document.getElementById('memoryInsight');
        
        // Audio element
        this.ttsAudio = document.getElementById('ttsAudio');
        
        // Quick message buttons
        this.quickMessageButtons = document.querySelectorAll('.quick-message');
        
        // Initially hide speaking indicator
        this.speakingIndicator.style.display = 'none';
    }

    bindEvents() {
        // Chat form submission
        this.chatForm.addEventListener('submit', (e) => {
            e.preventDefault();
            this.sendMessage();
        });

        // Quick message buttons
        this.quickMessageButtons.forEach(button => {
            button.addEventListener('click', () => {
                const message = button.getAttribute('data-message');
                this.messageInput.value = message;
                this.sendMessage();
            });
        });

        // Control buttons
        this.muteButton.addEventListener('click', () => {
            this.toggleMute();
        });

        this.clearQueueButton.addEventListener('click', () => {
            this.clearQueue();
        });

        this.refreshStatsButton.addEventListener('click', () => {
            this.refreshYouTubeStats();
        });

        // Audio events
        this.ttsAudio.addEventListener('loadstart', () => {
            this.showSpeaking(true);
        });

        this.ttsAudio.addEventListener('ended', () => {
            this.showSpeaking(false);
            this.playNextAudio();
        });

        this.ttsAudio.addEventListener('error', () => {
            console.error('Audio playback error');
            this.showSpeaking(false);
            this.playNextAudio();
        });

        // Enter key support
        this.messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.sendMessage();
            }
        });
    }

    async sendMessage() {
        const message = this.messageInput.value.trim();
        const username = this.usernameInput.value.trim() || 'Viewer';

        if (!message) {
            this.updateStatus('Please enter a message', 'error');
            return;
        }

        this.sendButton.disabled = true;
        this.sendButton.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
        
        try {
            this.updateStatus('Sending message to angry boss...', 'info');

            const response = await fetch('/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    message: message,
                    username: username
                })
            });

            const data = await response.json();

            if (data.success) {
                if (data.spam_filtered) {
                    this.updateStatus(`Message filtered: ${data.message}`, 'warning');
                } else {
                    this.updateStatus(`Boss responded! Queue position: ${data.queue_position}`, 'success');
                    this.addToAudioQueue(data.audio_filename, data.response);
                    this.addRecentMessage(username, message, data.response);
                    
                    // Show learning indicators
                    if (data.context_aware) {
                        this.updateStatus('✨ Context-aware response generated', 'info');
                    }
                }
                this.messageInput.value = '';
                
                // Refresh memory stats after processing
                setTimeout(() => this.refreshMemoryStats(), 1000);
            } else {
                this.updateStatus(`Error: ${data.error}`, 'error');
            }

        } catch (error) {
            console.error('Error sending message:', error);
            this.updateStatus('Failed to send message. Please try again.', 'error');
        } finally {
            this.sendButton.disabled = false;
            this.sendButton.innerHTML = '<i class="fas fa-paper-plane"></i>';
        }
    }

    addToAudioQueue(filename, responseText) {
        this.audioQueue.push({
            filename: filename,
            response: responseText,
            timestamp: Date.now()
        });

        // Start playing if not already playing
        if (!this.isPlaying) {
            this.playNextAudio();
        }
    }

    async playNextAudio() {
        if (this.audioQueue.length === 0) {
            this.isPlaying = false;
            return;
        }

        if (this.isMuted) {
            // Skip to next if muted
            this.audioQueue.shift();
            setTimeout(() => this.playNextAudio(), 500);
            return;
        }

        this.isPlaying = true;
        const audioItem = this.audioQueue.shift();
        
        try {
            // Wait a moment for file to be ready
            await this.waitForAudioFile(audioItem.filename);
            
            this.currentAudio = audioItem;
            this.ttsAudio.src = `/audio/${audioItem.filename}`;
            
            // Try to play audio
            const playPromise = this.ttsAudio.play();
            
            if (playPromise !== undefined) {
                playPromise.then(() => {
                    this.updateStatus(`Playing: "${audioItem.response.substring(0, 50)}..."`, 'info');
                }).catch(error => {
                    console.error('Playback failed:', error);
                    this.showSpeaking(false);
                    this.playNextAudio();
                });
            }

        } catch (error) {
            console.error('Error playing audio:', error);
            this.showSpeaking(false);
            this.playNextAudio();
        }
    }

    async waitForAudioFile(filename, maxWait = 10000) {
        const startTime = Date.now();
        
        while (Date.now() - startTime < maxWait) {
            try {
                const response = await fetch(`/audio/${filename}`, { method: 'HEAD' });
                if (response.ok) {
                    return true;
                }
            } catch (error) {
                // File not ready yet
            }
            
            await new Promise(resolve => setTimeout(resolve, 500));
        }
        
        throw new Error('Audio file not ready in time');
    }

    showSpeaking(isSpeaking) {
        if (isSpeaking) {
            this.speakingIndicator.style.display = 'block';
            this.bossMouth.classList.add('speaking');
            this.animateMouth();
        } else {
            this.speakingIndicator.style.display = 'none';
            this.bossMouth.classList.remove('speaking');
            this.stopMouthAnimation();
        }
    }

    animateMouth() {
        // Simple mouth animation during speech
        let isOpen = false;
        this.mouthInterval = setInterval(() => {
            if (this.bossMouth.classList.contains('speaking')) {
                this.bossMouth.style.transform = isOpen ? 'scaleY(0.5)' : 'scaleY(1.2)';
                isOpen = !isOpen;
            }
        }, 200);
    }

    stopMouthAnimation() {
        if (this.mouthInterval) {
            clearInterval(this.mouthInterval);
            this.bossMouth.style.transform = 'scaleY(1)';
        }
    }

    toggleMute() {
        this.isMuted = !this.isMuted;
        
        if (this.isMuted) {
            this.muteButton.innerHTML = '<i class="fas fa-volume-up me-2"></i>Unmute Audio';
            this.muteButton.classList.remove('btn-outline-warning');
            this.muteButton.classList.add('btn-warning');
            this.ttsAudio.pause();
            this.showSpeaking(false);
        } else {
            this.muteButton.innerHTML = '<i class="fas fa-volume-mute me-2"></i>Mute Audio';
            this.muteButton.classList.remove('btn-warning');
            this.muteButton.classList.add('btn-outline-warning');
        }
        
        this.updateStatus(`Audio ${this.isMuted ? 'muted' : 'unmuted'}`, 'info');
    }

    clearQueue() {
        this.audioQueue = [];
        this.ttsAudio.pause();
        this.showSpeaking(false);
        this.isPlaying = false;
        this.updateStatus('Audio queue cleared', 'info');
    }

    addRecentMessage(username, message, response) {
        const messageElement = document.createElement('div');
        messageElement.className = 'message-item mb-2 p-2 border-start border-2 border-primary';
        messageElement.innerHTML = `
            <div class="fw-bold text-primary">${this.escapeHtml(username)}:</div>
            <div class="small text-muted mb-1">${this.escapeHtml(message)}</div>
            <div class="small text-warning">Boss: ${this.escapeHtml(response)}</div>
        `;

        if (this.recentMessages.querySelector('.text-muted')) {
            this.recentMessages.innerHTML = '';
        }

        this.recentMessages.insertBefore(messageElement, this.recentMessages.firstChild);

        // Keep only last 5 messages
        while (this.recentMessages.children.length > 5) {
            this.recentMessages.removeChild(this.recentMessages.lastChild);
        }
    }

    updateStatus(message, type = 'info') {
        const now = new Date().toLocaleTimeString();
        const typeClass = {
            'info': 'text-info',
            'success': 'text-success',
            'error': 'text-danger',
            'warning': 'text-warning'
        };

        this.statusDisplay.innerHTML = `
            <span class="${typeClass[type] || 'text-info'}">[${now}]</span> ${this.escapeHtml(message)}
        `;
    }

    async startStatusUpdates() {
        // Update queue status every 2 seconds
        setInterval(async () => {
            try {
                const response = await fetch('/queue/status');
                const data = await response.json();
                
                this.queueSize.textContent = data.queue_size + this.audioQueue.length;
                this.processingStatus.textContent = data.is_processing ? 'Yes' : 'No';
                this.processingStatus.className = data.is_processing ? 'badge bg-warning' : 'badge bg-success';
                
            } catch (error) {
                console.error('Error updating status:', error);
            }
        }, 2000);
    }

    async refreshYouTubeStats() {
        try {
            this.refreshStatsButton.disabled = true;
            this.refreshStatsButton.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Loading...';
            
            const response = await fetch('/youtube/stats');
            const data = await response.json();
            
            if (data.success) {
                this.subscriberCount.textContent = data.formatted_subscribers;
                this.videoCount.textContent = data.stats.video_count;
                this.angryInsight.textContent = data.angry_insight;
                
                this.updateStatus('YouTube stats refreshed successfully!', 'success');
                
                // Check for milestones
                this.checkMilestone();
            } else {
                this.subscriberCount.textContent = 'Error';
                this.videoCount.textContent = 'Error';
                this.angryInsight.textContent = data.angry_message || 'Failed to get angry insights!';
                this.updateStatus('Failed to refresh YouTube stats', 'error');
            }
            
        } catch (error) {
            console.error('Error refreshing YouTube stats:', error);
            this.subscriberCount.textContent = 'Error';
            this.videoCount.textContent = 'Error';
            this.angryInsight.textContent = "I'm too angry to check stats right now!";
            this.updateStatus('Error connecting to YouTube API', 'error');
        } finally {
            this.refreshStatsButton.disabled = false;
            this.refreshStatsButton.innerHTML = '<i class="fab fa-youtube me-2"></i>Refresh Stats';
        }
    }

    async checkMilestone() {
        try {
            const response = await fetch('/youtube/milestone');
            const data = await response.json();
            
            if (data.success && data.celebration && data.milestone) {
                // Celebrate milestone achievement!
                this.celebrateMilestone(data.milestone);
            }
            
        } catch (error) {
            console.error('Error checking milestone:', error);
        }
    }

    celebrateMilestone(milestone) {
        // Add confetti effect or special animation
        this.updateStatus(`🎉 MILESTONE REACHED: ${milestone.milestone} SUBSCRIBERS! 🎉`, 'success');
        
        // Auto-generate celebratory TTS
        const celebrationMessage = {
            message: `Milestone celebration: ${milestone.milestone} subscribers!`,
            username: 'System'
        };
        
        // Send celebration message through chat
        fetch('/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(celebrationMessage)
        });
        
        // Visual celebration
        document.body.style.animation = 'celebration-flash 3s ease-in-out';
        setTimeout(() => {
            document.body.style.animation = '';
        }, 3000);
    }

    async refreshMemoryStats() {
        try {
            const response = await fetch('/memory/stats');
            const data = await response.json();
            
            if (data.success) {
                const stats = data.stats;
                this.totalConversations.textContent = stats.total_conversations;
                this.uniqueUsers.textContent = stats.unique_users;
                this.responseVariations.textContent = stats.response_variations;
                this.spamFiltered.textContent = stats.spam_filtered;
                this.memoryInsight.textContent = data.angry_insight;
            } else {
                this.memoryInsight.textContent = "Memory is too angry to load stats!";
            }
            
        } catch (error) {
            console.error('Error refreshing memory stats:', error);
            this.memoryInsight.textContent = "Memory system crashed from rage!";
        }
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

// Initialize the application when page loads
document.addEventListener('DOMContentLoaded', () => {
    const app = new AngryBossTTS();
    
    // Make app globally available for debugging
    window.angryBossApp = app;
    
    console.log('Angry Boss TTS application initialized');
});
