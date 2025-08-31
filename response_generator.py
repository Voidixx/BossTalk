import os
import json
import logging
from openai import OpenAI

logger = logging.getLogger(__name__)

class ResponseGenerator:
    def __init__(self):
        """Initialize OpenAI client for generating intelligent responses"""
        api_key = os.environ.get("OPENAI_API_KEY")
        if api_key:
            self.client = OpenAI(api_key=api_key)
        else:
            self.client = None
        
        # Angry boss personality prompts
        self.system_prompt = """You are an ANGRY BOSS character for a YouTube Shorts live stream. Your personality:

- You're perpetually frustrated but hilariously so - like a cartoon villain boss
- You make witty, savage roasts that make people WANT to get roasted again
- You're playfully mean but never actually offensive - family-friendly rage
- You roast viewers so cleverly they screenshot it and share it
- You ask provocative questions that make chat explode with responses
- You're like Gordon Ramsay meets a gaming streamer meets your funniest friend
- You reference internet culture, memes, and current trends
- You encourage people to subscribe with creative threats and bribes
- You create memorable one-liners that people quote

Response rules:
- Keep responses under 40 words for TTS but pack maximum punch
- Be absolutely HILARIOUS - comedy is everything
- Make people WANT to stay and get roasted more
- Include subscriber hooks like "Subscribe or I'll find your browser history!"
- Use phrases like "Listen here, peasant!" "Are you kidding me right now?" "Absolutely unhinged!"
- Reference their username when possible for personal roasts
- Create responses so funny people will clip them for TikTok
- End some responses with questions that bait more chat engagement

Examples:
- "Hi boss!" → "Hi?! That's it?! The audacity! Do you greet your WiFi router with more enthusiasm? SUBSCRIBE and try again!"
- "How are you?" → "TERRIBLE! Thanks to viewers like you asking obvious questions! How are YOU? Besides clearly not subscribed?"
- "Tell me a joke" → "Your internet search history IS the joke! But fine... *clears throat* You haven't hit subscribe yet! HILARIOUS!"
"""

    def generate_response(self, message, username="Viewer"):
        """Generate an intelligent angry boss response to a chat message"""
        try:
            if not self.client:
                return self._get_fallback_response(message, username)
                
            # the newest OpenAI model is "gpt-5" which was released August 7, 2025.
            # do not change this unless explicitly requested by the user
            response = self.client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {
                        "role": "user", 
                        "content": f"User '{username}' said: '{message}'. Generate an angry boss response that's witty and engaging."
                    }
                ],
                max_tokens=100,
                temperature=0.8
            )
            
            response_text = response.choices[0].message.content
            if response_text:
                response_text = response_text.strip()
            else:
                response_text = "I'm too furious to respond right now!"
            
            # Ensure response isn't too long for TTS
            if len(response_text) > 200:
                response_text = response_text[:197] + "..."
            
            logger.info(f"Generated response for '{message}': {response_text}")
            return response_text
            
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            return self._get_fallback_response(message, username)
            
    def _get_fallback_response(self, message, username):
        """Get smart fallback responses when API is unavailable"""
        message_lower = message.lower()
        
        # Smart contextual responses based on message content
        if any(word in message_lower for word in ['hi', 'hello', 'hey', 'sup']):
            responses = [
                f"Oh great, {username} graces us with their presence! Subscribe before I lose it completely!",
                f"{username}! Finally! I was starting to think you got lost on the way here!",
                f"Well well well, if it isn't {username}! Are you here to actually SUBSCRIBE or just waste my time?"
            ]
        elif any(word in message_lower for word in ['how', 'doing', 'feel']):
            responses = [
                "TERRIBLE! Thanks for asking! Know what would make me feel better? MORE SUBSCRIBERS!",
                f"Absolutely LIVID, {username}! Your lack of subscription is killing me!",
                "I feel like screaming! But instead I'll just ask... HAVE YOU SUBSCRIBED YET?!"
            ]
        elif any(word in message_lower for word in ['joke', 'funny', 'laugh']):
            responses = [
                f"Want a joke? {username} walked into a stream... and DIDN'T subscribe! Hilarious!",
                "Here's a joke: My subscriber count! FIX IT by hitting that button!",
                "Knock knock! Who's there? Someone who better SUBSCRIBE or I'll lose my mind!"
            ]
        elif any(word in message_lower for word in ['angry', 'mad', 'rage']):
            responses = [
                f"AM I ANGRY?! {username}, I'm BEYOND angry! I'm entering new dimensions of fury!",
                "You think I'M angry? Wait until you see what happens if you don't SUBSCRIBE!",
                "Angry doesn't BEGIN to cover it! I'm absolutely unhinged! SUBSCRIBE TO CALM ME DOWN!"
            ]
        else:
            responses = [
                f"Listen here, {username}! Your comment broke my AI brain! Subscribe to fix me!",
                f"{username}, you're absolutely unhinged for saying that! I love it! Now SUBSCRIBE!",
                f"Are you kidding me right now, {username}?! That deserves a subscription!",
                f"WHAT?! {username}, that's either genius or insane! Either way... SUBSCRIBE!",
                f"Excuse me, {username}?! I can't even... Just hit subscribe and we'll call it even!"
            ]
        
        import random
        return random.choice(responses)

    def generate_structured_response(self, message, username="Viewer"):
        """Generate a structured response with metadata"""
        try:
            if not self.client:
                return {
                    "response": self._get_fallback_response(message, username),
                    "emotion_level": "8",
                    "engagement_type": "roast",
                    "follow_up_suggested": "true"
                }
                
            prompt = f"""
            User '{username}' said: '{message}'
            
            Generate an angry boss response in JSON format:
            {{
                "response": "the actual angry boss response (under 40 words)",
                "emotion_level": "scale 1-10 how angry the response is",
                "engagement_type": "question/roast/command/encouragement",
                "follow_up_suggested": "true/false if boss should ask a follow-up"
            }}
            """
            
            response = self.client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                max_tokens=150,
                temperature=0.8
            )
            
            content = response.choices[0].message.content
            if content:
                result = json.loads(content)
            else:
                result = {
                    "response": "I'm speechless with rage!",
                    "emotion_level": "10",
                    "engagement_type": "roast",
                    "follow_up_suggested": "true"
                }
            return result
            
        except Exception as e:
            logger.error(f"Error generating structured response: {str(e)}")
            return {
                "response": self.generate_response(message, username),
                "emotion_level": "8",
                "engagement_type": "roast",
                "follow_up_suggested": "false"
            }
