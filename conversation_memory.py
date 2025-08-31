import os
import logging
import json
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta
import hashlib

logger = logging.getLogger(__name__)

class ConversationMemory:
    def __init__(self, max_memory_size=1000):
        """Initialize conversation memory system"""
        self.conversations = deque(maxlen=max_memory_size)
        self.user_profiles = defaultdict(lambda: {
            'messages_sent': 0,
            'first_seen': time.time(),
            'last_seen': time.time(),
            'topics_discussed': set(),
            'personality_traits': {},
            'favorite_responses': [],
            'spam_score': 0,
            'is_subscriber': False
        })
        
        # Spam detection
        self.recent_messages = deque(maxlen=100)
        self.message_hashes = defaultdict(list)
        self.spam_patterns = [
            'subscribe to my',
            'check out my',
            'follow me',
            'like and subscribe',
            'www.',
            'http',
            'bit.ly',
            'youtube.com/',
            'twitch.tv/',
            '💰', '🔥', '💎', '🚀'  # Common spam emojis
        ]
        
        # Context tracking
        self.current_topics = deque(maxlen=10)
        self.conversation_flow = []
        self.emotional_state = 'angry'  # Default boss state
        
        # Learning patterns
        self.response_effectiveness = {}
        self.user_reactions = defaultdict(list)
        
    def add_message(self, username, message, response=None, reaction_score=None):
        """Add a message to conversation memory"""
        timestamp = time.time()
        
        # Create message entry
        message_entry = {
            'username': username,
            'message': message,
            'response': response,
            'timestamp': timestamp,
            'reaction_score': reaction_score,
            'topics': self._extract_topics(message),
            'sentiment': self._analyze_sentiment(message),
            'message_hash': self._get_message_hash(message)
        }
        
        self.conversations.append(message_entry)
        self.recent_messages.append(message_entry)
        
        # Update user profile
        self._update_user_profile(username, message_entry)
        
        # Extract topics for context
        topics = self._extract_topics(message)
        for topic in topics:
            if topic not in self.current_topics:
                self.current_topics.append(topic)
        
        logger.info(f"Added message to memory: {username} - {message[:50]}...")
        
    def is_spam(self, username, message):
        """Detect if a message is spam"""
        # Check for spam patterns
        message_lower = message.lower()
        spam_indicators = 0
        
        # Pattern matching
        for pattern in self.spam_patterns:
            if pattern in message_lower:
                spam_indicators += 2
                
        # Repetitive messaging
        recent_user_messages = [
            m for m in self.recent_messages 
            if m['username'] == username and time.time() - m['timestamp'] < 60
        ]
        
        if len(recent_user_messages) > 5:  # More than 5 messages in 1 minute
            spam_indicators += 3
            
        # Check for duplicate or very similar messages
        message_hash = self._get_message_hash(message)
        recent_hashes = self.message_hashes[username]
        
        if message_hash in recent_hashes:
            spam_indicators += 4  # Exact duplicate
        
        # Similar message detection
        for existing_hash in recent_hashes:
            if self._similarity_score(message_hash, existing_hash) > 0.8:
                spam_indicators += 2
                
        # Update spam score
        self.user_profiles[username]['spam_score'] += spam_indicators
        
        # Clean old hashes
        cutoff_time = time.time() - 300  # 5 minutes
        self.message_hashes[username] = [
            h for h in recent_hashes if h['timestamp'] > cutoff_time
        ]
        
        # Add current hash
        self.message_hashes[username].append({
            'hash': message_hash,
            'timestamp': time.time()
        })
        
        is_spam = spam_indicators > 3
        
        if is_spam:
            logger.warning(f"Detected spam from {username}: {message} (score: {spam_indicators})")
            
        return is_spam
    
    def get_context_for_user(self, username, limit=5):
        """Get conversation context for a specific user"""
        user_messages = [
            conv for conv in list(self.conversations)[-50:]  # Last 50 messages
            if conv['username'] == username
        ]
        
        return user_messages[-limit:] if user_messages else []
    
    def get_conversation_context(self, limit=10):
        """Get recent conversation context"""
        return list(self.conversations)[-limit:]
    
    def get_user_personality(self, username):
        """Get personality insights for a user"""
        profile = self.user_profiles[username]
        
        # Analyze message patterns
        user_messages = [
            conv for conv in self.conversations
            if conv['username'] == username
        ]
        
        if not user_messages:
            return None
            
        # Calculate personality traits
        total_messages = len(user_messages)
        
        personality = {
            'engagement_level': min(total_messages / 10, 1.0),  # 0-1 scale
            'humor_appreciation': len([m for m in user_messages if 'lol' in m['message'].lower() or '😂' in m['message']]) / total_messages if total_messages > 0 else 0,
            'question_asker': len([m for m in user_messages if '?' in m['message']]) / total_messages if total_messages > 0 else 0,
            'subscriber_potential': 1.0 if 'subscribe' in ' '.join([m['message'].lower() for m in user_messages]) else 0.5,
            'topics_interested': list(profile['topics_discussed'])[:5],
            'spam_likelihood': min(profile['spam_score'] / 10, 1.0)
        }
        
        return personality
    
    def get_smart_context(self, username, message):
        """Get intelligent context for response generation"""
        user_context = self.get_context_for_user(username, 3)
        conversation_context = self.get_conversation_context(5)
        personality = self.get_user_personality(username)
        
        # Determine conversation state
        recent_topics = list(self.current_topics)[-3:]
        
        context = {
            'user_history': user_context,
            'recent_conversation': conversation_context,
            'personality': personality,
            'current_topics': recent_topics,
            'user_profile': self.user_profiles[username],
            'conversation_flow': self.conversation_flow[-3:],
            'emotional_state': self.emotional_state
        }
        
        return context
    
    def update_response_effectiveness(self, response, effectiveness_score):
        """Track how effective responses are"""
        response_hash = self._get_message_hash(response)
        
        if response_hash not in self.response_effectiveness:
            self.response_effectiveness[response_hash] = []
            
        self.response_effectiveness[response_hash].append({
            'score': effectiveness_score,
            'timestamp': time.time()
        })
        
    def get_trending_topics(self, hours=1):
        """Get trending topics from recent conversations"""
        cutoff_time = time.time() - (hours * 3600)
        recent_conversations = [
            conv for conv in self.conversations
            if conv['timestamp'] > cutoff_time
        ]
        
        topic_counts = defaultdict(int)
        for conv in recent_conversations:
            for topic in conv['topics']:
                topic_counts[topic] += 1
                
        # Return top 5 trending topics
        return sorted(topic_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    
    def _extract_topics(self, message):
        """Extract topics from a message"""
        message_lower = message.lower()
        topics = []
        
        # Gaming topics
        gaming_terms = ['game', 'gaming', 'play', 'stream', 'youtube', 'twitch', 'video', 'content']
        for term in gaming_terms:
            if term in message_lower:
                topics.append('gaming')
                break
                
        # Subscription topics
        if any(word in message_lower for word in ['subscribe', 'sub', 'follow', 'like']):
            topics.append('subscription')
            
        # Question topics
        if '?' in message:
            topics.append('question')
            
        # Greeting topics
        if any(word in message_lower for word in ['hi', 'hello', 'hey', 'sup', 'yo']):
            topics.append('greeting')
            
        # Emotional topics
        if any(word in message_lower for word in ['angry', 'mad', 'furious', 'rage']):
            topics.append('emotion')
            
        # Humor topics
        if any(word in message_lower for word in ['joke', 'funny', 'lol', 'haha', '😂', '🤣']):
            topics.append('humor')
            
        return topics or ['general']
    
    def _analyze_sentiment(self, message):
        """Simple sentiment analysis"""
        positive_words = ['good', 'great', 'awesome', 'love', 'like', 'amazing', 'cool', 'nice']
        negative_words = ['bad', 'hate', 'suck', 'boring', 'stupid', 'dumb', 'worst']
        
        message_lower = message.lower()
        
        positive_count = sum(1 for word in positive_words if word in message_lower)
        negative_count = sum(1 for word in negative_words if word in message_lower)
        
        if positive_count > negative_count:
            return 'positive'
        elif negative_count > positive_count:
            return 'negative'
        else:
            return 'neutral'
    
    def _get_message_hash(self, message):
        """Get hash for message similarity comparison"""
        # Normalize message for comparison
        normalized = message.lower().strip()
        # Remove common variations
        normalized = normalized.replace(' ', '').replace('.', '').replace('!', '').replace('?', '')
        return hashlib.md5(normalized.encode()).hexdigest()
    
    def _similarity_score(self, hash1, hash2):
        """Calculate similarity between two message hashes"""
        # Simple similarity based on hash similarity (for demo)
        # In production, you'd use more sophisticated NLP similarity
        return 1.0 if hash1 == hash2 else 0.0
    
    def _update_user_profile(self, username, message_entry):
        """Update user profile with new message data"""
        profile = self.user_profiles[username]
        
        profile['messages_sent'] += 1
        profile['last_seen'] = message_entry['timestamp']
        profile['topics_discussed'].update(message_entry['topics'])
        
        # Update personality traits based on message
        if message_entry['sentiment'] == 'positive':
            profile['personality_traits']['positivity'] = profile['personality_traits'].get('positivity', 0) + 1
        elif message_entry['sentiment'] == 'negative':
            profile['personality_traits']['negativity'] = profile['personality_traits'].get('negativity', 0) + 1
            
        if '?' in message_entry['message']:
            profile['personality_traits']['inquisitive'] = profile['personality_traits'].get('inquisitive', 0) + 1