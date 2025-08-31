import os
import logging
import uuid
from flask import Flask, request, jsonify, render_template, send_from_directory
from response_generator import ResponseGenerator
from tts_service import TTSService
from audio_queue import AudioQueue
from youtube_service import YouTubeService
import threading
import time

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key")

# Initialize services
response_generator = ResponseGenerator()
tts_service = TTSService()
audio_queue = AudioQueue()
youtube_service = YouTubeService()

@app.route('/')
def index():
    """Serve the main interface"""
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def process_chat():
    """Process incoming chat messages and generate TTS responses"""
    try:
        data = request.get_json()
        if not data or 'message' not in data:
            return jsonify({'error': 'No message provided'}), 400
        
        message = data['message'].strip()
        username = data.get('username', 'Viewer')
        
        if not message:
            return jsonify({'error': 'Empty message'}), 400
        
        logger.info(f"Processing chat message from {username}: {message}")
        
        # Generate intelligent response
        response_text = response_generator.generate_response(message, username)
        
        # Handle spam filtering (response will be None for spam)
        if response_text is None:
            return jsonify({
                'success': True,
                'response': 'Message filtered as spam',
                'spam_filtered': True,
                'message': 'Your message was filtered for spam or repetitive content. Try something more original!'
            })
        
        logger.info(f"Generated intelligent response: {response_text}")
        
        # Generate unique filename for audio
        audio_filename = f"response_{uuid.uuid4().hex}.mp3"
        
        # Add to queue for processing
        audio_queue.add_message({
            'username': username,
            'message': message,
            'response': response_text,
            'filename': audio_filename
        })
        
        return jsonify({
            'success': True,
            'response': response_text,
            'audio_filename': audio_filename,
            'queue_position': audio_queue.get_queue_size(),
            'context_aware': True,
            'learning_enabled': True
        })
        
    except Exception as e:
        logger.error(f"Error processing chat: {str(e)}")
        return jsonify({'error': f'Failed to process message: {str(e)}'}), 500

@app.route('/audio/<filename>')
def serve_audio(filename):
    """Serve generated audio files"""
    try:
        return send_from_directory('static/audio', filename)
    except Exception as e:
        logger.error(f"Error serving audio file {filename}: {str(e)}")
        return jsonify({'error': 'Audio file not found'}), 404

@app.route('/queue/status')
def queue_status():
    """Get current queue status"""
    return jsonify({
        'queue_size': audio_queue.get_queue_size(),
        'current_playing': audio_queue.get_current_playing(),
        'is_processing': audio_queue.is_processing()
    })

@app.route('/youtube/stats')
def youtube_stats():
    """Get YouTube channel statistics"""
    try:
        stats = youtube_service.get_channel_stats()
        if stats:
            return jsonify({
                'success': True,
                'stats': stats,
                'formatted_subscribers': youtube_service.format_subscriber_count(stats['subscriber_count']),
                'angry_insight': youtube_service.get_angry_boss_insights()
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Could not fetch YouTube stats',
                'angry_message': "I can't even check my stats! The YouTube API is making me FURIOUS!"
            })
    except Exception as e:
        logger.error(f"Error in youtube stats endpoint: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e),
            'angry_message': "Something broke and now I'm EVEN MORE ANGRY!"
        }), 500

@app.route('/youtube/milestone')
def check_milestone():
    """Check for subscriber milestones"""
    try:
        milestone = youtube_service.check_subscriber_milestone()
        if milestone:
            return jsonify({
                'success': True,
                'milestone': milestone,
                'celebration': True
            })
        else:
            return jsonify({
                'success': True,
                'milestone': None,
                'celebration': False
            })
    except Exception as e:
        logger.error(f"Error checking milestone: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/memory/stats')
def memory_stats():
    """Get conversation memory and learning statistics"""
    try:
        memory = response_generator.memory
        stats = {
            'total_conversations': len(memory.conversations),
            'unique_users': len(memory.user_profiles),
            'spam_filtered': sum(1 for profile in memory.user_profiles.values() if profile['spam_score'] > 5),
            'trending_topics': memory.get_trending_topics(1),  # Last hour
            'most_active_users': sorted(
                [(username, profile['messages_sent']) for username, profile in memory.user_profiles.items()],
                key=lambda x: x[1], reverse=True
            )[:5],
            'response_variations': response_generator.response_variations,
            'current_topics': list(memory.current_topics),
            'learning_enabled': True
        }
        
        return jsonify({
            'success': True,
            'stats': stats,
            'angry_insight': f"I've had {stats['total_conversations']} conversations with {stats['unique_users']} different people! My memory is GROWING with rage!"
        })
    except Exception as e:
        logger.error(f"Error getting memory stats: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/memory/user/<username>')
def get_user_profile(username):
    """Get detailed profile for a specific user"""
    try:
        memory = response_generator.memory
        personality = memory.get_user_personality(username)
        profile = memory.user_profiles.get(username)
        context = memory.get_context_for_user(username, 10)
        
        if not profile:
            return jsonify({
                'success': False,
                'error': 'User not found',
                'angry_message': f"Who is {username}?! Never heard of them! Tell them to CHAT MORE!"
            }), 404
        
        return jsonify({
            'success': True,
            'username': username,
            'profile': {
                'messages_sent': profile['messages_sent'],
                'first_seen': profile['first_seen'],
                'last_seen': profile['last_seen'],
                'spam_score': profile['spam_score'],
                'topics_discussed': list(profile['topics_discussed'])
            },
            'personality': personality,
            'recent_messages': context[-5:] if context else [],
            'angry_insight': f"Ah yes, {username}! {'A regular troublemaker' if profile['messages_sent'] > 10 else 'Still new but showing potential'} who {'STILL has not subscribed!' if not profile.get('is_subscriber') else 'is actually subscribed - GOOD!'}"
        })
    except Exception as e:
        logger.error(f"Error getting user profile: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/test_chat', methods=['GET'])
def test_chat():
    """Test endpoint for development"""
    test_messages = [
        "Hi boss!",
        "How are you today?",
        "Tell me a joke",
        "Are you angry?",
        "Subscribe to my channel!",
        "I love your videos!",
        "This is awesome!",
        "What's your favorite game?",
        "Can you roast me?",
        "Tell me something funny!"
    ]
    
    import random
    test_message = random.choice(test_messages)
    
    return jsonify({
        'test_message': test_message,
        'endpoint': '/chat',
        'method': 'POST',
        'payload': {'message': test_message, 'username': 'TestUser'},
        'features': {
            'spam_filtering': True,
            'context_awareness': True,
            'memory_learning': True,
            'infinite_responses': True
        }
    })

def audio_processor():
    """Background thread to process audio queue"""
    while True:
        try:
            item = audio_queue.get_next_item()
            if item:
                logger.info(f"Processing audio for: {item['response']}")
                
                # Generate TTS audio
                success = tts_service.generate_audio(
                    item['response'], 
                    item['filename']
                )
                
                if success:
                    logger.info(f"Audio generated successfully: {item['filename']}")
                    audio_queue.mark_item_completed(item['filename'])
                else:
                    logger.error(f"Failed to generate audio for: {item['filename']}")
                    audio_queue.mark_item_failed(item['filename'])
            else:
                time.sleep(0.1)  # Small delay when queue is empty
                
        except Exception as e:
            logger.error(f"Error in audio processor: {str(e)}")
            time.sleep(1)  # Wait before retrying

# Start background audio processor
audio_thread = threading.Thread(target=audio_processor, daemon=True)
audio_thread.start()

if __name__ == '__main__':
    # Ensure audio directory exists
    os.makedirs('static/audio', exist_ok=True)
    
    app.run(host='0.0.0.0', port=5000, debug=True)
