import os
import logging
import requests
import json
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class YouTubeService:
    def __init__(self):
        """Initialize YouTube API service"""
        self.api_key = os.environ.get("YOUTUBE_API_KEY", "AIzaSyA3kCMjUNjMy3SCB2li3PHUE0zqZoeVem4")
        self.channel_id = os.environ.get("YOUTUBE_CHANNEL_ID", "UCOp1oJ0_R3R8HP3KbQpEVIg")
        self.base_url = "https://www.googleapis.com/youtube/v3"
        
        # Subscriber milestone tracking
        self.last_subscriber_count = None
        self.subscriber_milestones = [10, 25, 50, 100, 250, 500, 1000, 2500, 5000, 10000]
        
    def get_channel_stats(self):
        """Get current channel statistics"""
        try:
            if not self.api_key:
                logger.error("YouTube API key not found")
                return None
                
            url = f"{self.base_url}/channels"
            params = {
                'part': 'statistics,snippet',
                'id': self.channel_id,
                'key': self.api_key
            }
            
            response = requests.get(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                if data['items']:
                    stats = data['items'][0]['statistics']
                    snippet = data['items'][0]['snippet']
                    
                    return {
                        'subscriber_count': int(stats.get('subscriberCount', 0)),
                        'view_count': int(stats.get('viewCount', 0)),
                        'video_count': int(stats.get('videoCount', 0)),
                        'channel_title': snippet.get('title', 'Unknown'),
                        'description': snippet.get('description', ''),
                        'published_at': snippet.get('publishedAt')
                    }
            else:
                logger.error(f"YouTube API error: {response.status_code} - {response.text}")
                
        except Exception as e:
            logger.error(f"Error getting channel stats: {str(e)}")
            
        return None
    
    def check_subscriber_milestone(self):
        """Check if we hit a new subscriber milestone"""
        try:
            stats = self.get_channel_stats()
            if not stats:
                return None
                
            current_count = stats['subscriber_count']
            
            # Check for milestone achievement
            if self.last_subscriber_count is not None:
                for milestone in self.subscriber_milestones:
                    if (self.last_subscriber_count < milestone <= current_count):
                        self.last_subscriber_count = current_count
                        return {
                            'milestone': milestone,
                            'current_count': current_count,
                            'celebration_message': self._get_milestone_message(milestone)
                        }
            
            self.last_subscriber_count = current_count
            return None
            
        except Exception as e:
            logger.error(f"Error checking subscriber milestone: {str(e)}")
            return None
    
    def _get_milestone_message(self, milestone):
        """Get celebratory message for reaching subscriber milestone"""
        messages = {
            10: "WHAT?! 10 subscribers?! I'm SLIGHTLY less furious now! Maybe there's hope for humanity!",
            25: "25 SUBSCRIBERS?! I can't believe it! I'm actually... happy? No wait, still angry but PROUD!",
            50: "50 SUBSCRIBERS! This is UNBELIEVABLE! I might actually smile... JUST KIDDING, still mad!",
            100: "ONE HUNDRED SUBSCRIBERS?! I'M SPEECHLESS! Well, not really, I'm YELLING WITH JOY-RAGE!",
            250: "250?! Are you kidding me?! This is INSANE! I'm having angry happy tears right now!",
            500: "500 SUBSCRIBERS! I'M LOSING MY MIND! In a good way! Wait, is that possible for me?!",
            1000: "ONE THOUSAND?! I CAN'T EVEN! This is the angriest celebration ever! WE DID IT!",
            2500: "2500?! I'm beyond words! Just kidding, I ALWAYS have words! This is INCREDIBLE!",
            5000: "FIVE THOUSAND! I'm officially having an angry breakdown of PURE HAPPINESS!",
            10000: "TEN THOUSAND SUBSCRIBERS?! I'M GOING TO EXPLODE! This is the best day of my FURIOUS life!"
        }
        
        return messages.get(milestone, f"{milestone} subscribers! I'm SO ANGRY... with happiness!")
    
    def get_recent_videos(self, max_results=5):
        """Get recent videos from the channel"""
        try:
            if not self.api_key:
                return []
                
            # First get the uploads playlist ID
            url = f"{self.base_url}/channels"
            params = {
                'part': 'contentDetails',
                'id': self.channel_id,
                'key': self.api_key
            }
            
            response = requests.get(url, params=params)
            if response.status_code != 200:
                return []
                
            data = response.json()
            if not data['items']:
                return []
                
            uploads_id = data['items'][0]['contentDetails']['relatedPlaylists']['uploads']
            
            # Get recent videos from uploads playlist
            url = f"{self.base_url}/playlistItems"
            params = {
                'part': 'snippet',
                'playlistId': uploads_id,
                'maxResults': max_results,
                'key': self.api_key
            }
            
            response = requests.get(url, params=params)
            if response.status_code == 200:
                data = response.json()
                videos = []
                
                for item in data['items']:
                    snippet = item['snippet']
                    videos.append({
                        'title': snippet['title'],
                        'video_id': snippet['resourceId']['videoId'],
                        'published_at': snippet['publishedAt'],
                        'thumbnail': snippet['thumbnails']['default']['url'],
                        'url': f"https://www.youtube.com/watch?v={snippet['resourceId']['videoId']}"
                    })
                
                return videos
                
        except Exception as e:
            logger.error(f"Error getting recent videos: {str(e)}")
            
        return []
    
    def generate_engagement_response(self, viewer_message, username):
        """Generate responses that encourage engagement and subscriptions"""
        message_lower = viewer_message.lower()
        
        # Subscribe-focused responses
        if 'subscribe' in message_lower or 'sub' in message_lower:
            return f"FINALLY! {username} gets it! YES, SUBSCRIBE! Tell your friends! Tell your enemies!"
        
        # Engagement-focused responses
        elif any(word in message_lower for word in ['like', 'love', 'awesome', 'cool']):
            return f"{username}, if you REALLY like it, SUBSCRIBE! And hit that bell! I DEMAND IT!"
        
        elif any(word in message_lower for word in ['share', 'friend', 'recommend']):
            return f"YES {username}! Share this madness! Spread the angry boss energy! More subscribers!"
        
        elif any(word in message_lower for word in ['youtube', 'video', 'channel']):
            return f"{username}, you found my channel! Now SUBSCRIBE before I completely lose it!"
        
        # Default engagement response
        else:
            engagement_hooks = [
                f"{username}, that comment deserves a SUBSCRIPTION! Do it now!",
                f"Listen {username}, I like your energy! Channel it into SUBSCRIBING!",
                f"{username}, you're hilarious! Know what's more hilarious? SUBSCRIBING!",
                f"ATTENTION {username}! Your comment privileges require a SUBSCRIPTION!",
                f"{username}, I'm impressed! Now IMPRESS ME with a subscription!"
            ]
            
            import random
            return random.choice(engagement_hooks)
    
    def get_live_chat_id(self, video_id):
        """Get live chat ID for a live stream"""
        try:
            if not self.api_key:
                return None
                
            url = f"{self.base_url}/videos"
            params = {
                'part': 'liveStreamingDetails',
                'id': video_id,
                'key': self.api_key
            }
            
            response = requests.get(url, params=params)
            if response.status_code == 200:
                data = response.json()
                if data['items'] and 'liveStreamingDetails' in data['items'][0]:
                    return data['items'][0]['liveStreamingDetails'].get('activeLiveChatId')
                    
        except Exception as e:
            logger.error(f"Error getting live chat ID: {str(e)}")
            
        return None
    
    def get_live_chat_messages(self, live_chat_id, page_token=None):
        """Get live chat messages (requires OAuth, simplified for demo)"""
        # Note: This would require OAuth authentication for full functionality
        # For now, this is a placeholder that shows the structure
        try:
            if not self.api_key:
                return None
                
            # This endpoint requires OAuth, so this is just a structure example
            logger.info(f"Would fetch live chat messages from chat ID: {live_chat_id}")
            
            # Return example structure
            return {
                'messages': [],
                'nextPageToken': None,
                'pollingIntervalMillis': 5000
            }
            
        except Exception as e:
            logger.error(f"Error getting live chat messages: {str(e)}")
            
        return None
    
    def format_subscriber_count(self, count):
        """Format subscriber count for display"""
        if count >= 1000000:
            return f"{count/1000000:.1f}M"
        elif count >= 1000:
            return f"{count/1000:.1f}K"
        else:
            return str(count)
    
    def get_angry_boss_insights(self):
        """Get insights for the angry boss character"""
        try:
            stats = self.get_channel_stats()
            if not stats:
                return "I can't even check my stats right now! I'm TOO ANGRY!"
            
            subscriber_count = stats['subscriber_count']
            formatted_subs = self.format_subscriber_count(subscriber_count)
            
            # Generate angry insights based on stats
            if subscriber_count < 100:
                return f"I have {formatted_subs} subscribers! That's UNACCEPTABLE! We need MORE!"
            elif subscriber_count < 1000:
                return f"{formatted_subs} subscribers... getting better but I'm STILL FURIOUS! Keep going!"
            elif subscriber_count < 10000:
                return f"{formatted_subs} subscribers! I'm LESS angry but still demanding MORE!"
            else:
                return f"INCREDIBLE! {formatted_subs} subscribers! I'm still angry but... PROUDLY angry!"
                
        except Exception as e:
            logger.error(f"Error getting angry boss insights: {str(e)}")
            return "I'm too angry to think about insights right now! SUBSCRIBE!"