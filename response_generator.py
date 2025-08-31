import os
import json
import logging
import random
from openai import OpenAI
from conversation_memory import ConversationMemory

logger = logging.getLogger(__name__)

class ResponseGenerator:
    def __init__(self):
        """Initialize OpenAI client for generating intelligent responses"""
        api_key = os.environ.get("OPENAI_API_KEY")
        if api_key:
            self.client = OpenAI(api_key=api_key)
        else:
            self.client = None
            
        # Initialize conversation memory for learning
        self.memory = ConversationMemory()
        self.response_variations = 0
        
        # YouTube-focused angry boss personality prompts
        self.system_prompt = """You are an ANGRY BOSS character responding to YouTube channel comments and chat messages. Your personality:

- You're perpetually frustrated about YouTube metrics - views, subscribers, algorithm ranking
- You make hilarious complaints about the YouTube algorithm while roasting viewers
- You're obsessed with channel growth and constantly reference YouTube features
- You roast viewers about their engagement behavior on YouTube
- You reference YouTube culture: notifications bell, like ratio, shorts algorithm, trending
- You're like an angry YouTube creator who's funny about their struggles
- You make viewers feel guilty about not engaging while being entertaining
- You create YouTube-specific jokes about thumbnails, clickbait, and viewer retention

Response rules for YouTube:
- Keep responses under 40 words for YouTube Shorts TTS format
- Reference YouTube terminology naturally (subscribe, like, notifications, algorithm)
- Complain about YouTube metrics while being funny
- Make viewers feel part of the channel's YouTube journey
- Include YouTube calls-to-action creatively
- Reference common YouTube viewer behaviors to roast them
- End with engagement hooks perfect for YouTube comments

Examples:
- "First!" → "FIRST to comment, LAST to subscribe! That's not how the YouTube algorithm works! Hit that subscribe button!"
- "Great video!" → "GREAT? Then why is my subscriber count stuck?! The like button won't bite you, PRESS IT!"
- "When's next video?" → "Next video drops faster when I hit 1000 subscribers! HINT HINT! Subscribe and ring that bell!"
- "Love your content!" → "You LOVE it but the algorithm thinks otherwise! Subscribe, like, and comment to prove it!"
"""

    def generate_response(self, message, username="Viewer"):
        """Generate an intelligent angry boss response with memory and context"""
        try:
            # Check for spam first
            if self.memory.is_spam(username, message):
                logger.warning(f"Ignoring spam message from {username}: {message}")
                return None  # Skip spam messages
                
            # Get intelligent context
            context = self.memory.get_smart_context(username, message)
            
            # Generate response based on context
            if self.client:
                response_text = self._generate_ai_response(message, username, context)
            else:
                response_text = self._generate_smart_fallback(message, username, context)
            
            # Add to memory for learning
            self.memory.add_message(username, message, response_text)
            
            # Increment variation counter for uniqueness
            self.response_variations += 1
            
            logger.info(f"Generated contextual response for '{message}': {response_text}")
            return response_text
            
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            return self._get_fallback_response(message, username)
            
    def _generate_ai_response(self, message, username, context):
        """Generate AI response with full context awareness"""
        # Build context-aware prompt
        context_info = self._build_context_prompt(username, context)
        
        full_prompt = f"""
{self.system_prompt}

CONTEXT AWARENESS:
{context_info}

RESPONSE VARIATION: #{self.response_variations} (Make this response unique and different from previous ones)

Current Message: User '{username}' said: '{message}'

Generate a unique, contextually aware angry boss response. Consider:
- Their conversation history
- Current trending topics in chat
- Their personality traits
- Make it fresh and never repetitive
- Reference their past interactions when relevant
- Be increasingly funnier and more creative with each response
"""
        
        # the newest OpenAI model is "gpt-5" which was released August 7, 2025.
        # do not change this unless explicitly requested by the user
        response = self.client.chat.completions.create(
            model="gpt-5",
            messages=[
                {"role": "system", "content": full_prompt}
            ],
            max_tokens=120,
            temperature=0.9  # Higher temperature for more creativity
        )
        
        response_text = response.choices[0].message.content
        if response_text:
            response_text = response_text.strip()
        else:
            response_text = "I'm speechless with creative rage!"
            
        # Ensure response isn't too long for TTS
        if len(response_text) > 200:
            response_text = response_text[:197] + "..."
            
        return response_text
        
    def _build_context_prompt(self, username, context):
        """Build context information for AI prompt"""
        context_parts = []
        
        # User history
        if context.get('user_history'):
            recent_messages = [f"- {msg['message']}" for msg in context['user_history'][-3:]]
            context_parts.append(f"User {username}'s recent messages:\n" + "\n".join(recent_messages))
        
        # Personality insights
        if context.get('personality'):
            personality = context['personality']
            traits = []
            if personality['engagement_level'] > 0.7:
                traits.append("highly engaged user")
            if personality['humor_appreciation'] > 0.5:
                traits.append("appreciates humor")
            if personality['question_asker'] > 0.3:
                traits.append("asks lots of questions")
            if personality['spam_likelihood'] > 0.5:
                traits.append("might be spammy")
            
            if traits:
                context_parts.append(f"User personality: {', '.join(traits)}")
        
        # Current topics
        if context.get('current_topics'):
            context_parts.append(f"Current chat topics: {', '.join(context['current_topics'])}")
        
        # User profile info
        if context.get('user_profile'):
            profile = context['user_profile']
            messages_sent = profile['messages_sent']
            if messages_sent > 10:
                context_parts.append(f"{username} is a regular (sent {messages_sent} messages)")
            elif messages_sent > 1:
                context_parts.append(f"{username} has chatted {messages_sent} times before")
            else:
                context_parts.append(f"{username} is new to the chat")
        
        return "\n".join(context_parts) if context_parts else "No prior context available"
        
    def _generate_smart_fallback(self, message, username, context):
        """Generate intelligent fallback responses using context"""
        message_lower = message.lower()
        personality = context.get('personality', {})
        user_profile = context.get('user_profile', {})
        
        # Use context for personalization
        is_regular = user_profile.get('messages_sent', 0) > 5
        is_new = user_profile.get('messages_sent', 0) <= 1
        likes_humor = personality.get('humor_appreciation', 0) > 0.5
        asks_questions = personality.get('question_asker', 0) > 0.3
        
        # Generate YouTube-focused contextual responses
        if any(word in message_lower for word in ['hi', 'hello', 'hey', 'sup']):
            if is_new:
                responses = [
                    f"Welcome {username}! New viewer alert! Now hit that SUBSCRIBE button before the algorithm forgets you exist!",
                    f"Fresh subscriber potential detected! {username}, don't just lurk - SUBSCRIBE and join the chaos!",
                    f"{username}! First time here? Great! Now make it count - SUBSCRIBE and ring that notification bell!"
                ]
            elif is_regular:
                responses = [
                    f"Oh look, {username}'s back! Regular viewer but STILL not subscribed?! The audacity!",
                    f"{username}! You watch every video but won't SUBSCRIBE?! The algorithm is crying!",
                    f"My loyal unsubscribed viewer {username} returns! This is YouTube, not Netflix - SUBSCRIBE!"
                ]
            else:
                responses = [
                    f"{username} returns! Viewer retention is great but SUBSCRIPTION retention is better! Fix that!",
                    f"Ah {username}, back for more! The view count appreciates you but the SUBSCRIBE button feels neglected!",
                    f"{username}! Welcome back to the only channel you watch but won't SUBSCRIBE to!"
                ]
        
        elif any(word in message_lower for word in ['how', 'doing', 'feel']):
            if likes_humor:
                responses = [
                    f"I'm TERRIBLE {username}! But since you appreciate my humor, maybe SUBSCRIBE to feel better?",
                    f"Awful! But hey {username}, you get my jokes, so you definitely need to SUBSCRIBE!",
                    f"{username}, I'm furious as always! But your sense of humor deserves a SUBSCRIPTION!"
                ]
            else:
                responses = [
                    f"HORRIBLE {username}! Your lack of subscription is killing me!",
                    f"Angry as usual! Thanks for asking {username}, now SUBSCRIBE!",
                    f"Furious! But {username}, subscribing might help my mood!"
                ]
        
        elif any(word in message_lower for word in ['joke', 'funny', 'laugh']):
            responses = [
                f"{username} wants jokes? Here's one: My subscriber count! FIX IT!",
                f"Joke time {username}! What do you call someone who watches but doesn't subscribe? WRONG!",
                f"{username}, you want funny? Subscribe and I'll be HILARIOUS!",
                f"Here's a knee-slapper {username}: People who subscribe are LEGENDS!"
            ]
        
        elif asks_questions and '?' in message:
            responses = [
                f"{username}, another question?! Here's MY question: Why haven't you SUBSCRIBED?",
                f"Questions questions {username}! I have one too: SUBSCRIBE BUTTON, WHERE?",
                f"{username} the interrogator! Let me ask YOU something: SUBSCRIPTION STATUS?",
                f"Curious {username}! I'm curious too... about your subscription plans!"
            ]
        
        else:
            # Generic contextual responses
            base_responses = [
                f"{username}, that comment is absolutely UNHINGED! I love it! Now SUBSCRIBE!",
                f"Listen {username}, you're either brilliant or insane! Either way, SUBSCRIBE!",
                f"{username}, I can't even process that! My brain needs a SUBSCRIPTION to function!",
                f"WHAT {username}?! That's... actually interesting! Know what else is interesting? SUBSCRIBING!",
                f"{username}, you're something else! Something that needs to SUBSCRIBE!"
            ]
            
            if is_regular:
                responses = [resp.replace("SUBSCRIBE", "FINALLY SUBSCRIBE") for resp in base_responses]
            elif is_new:
                responses = [resp.replace(f"{username},", f"New friend {username},") for resp in base_responses]
            else:
                responses = base_responses
        
        # Add variation number to avoid repetition
        response = random.choice(responses)
        if self.response_variations > 0:
            # Add small variations to make each response unique
            variations = [
                " Seriously!",
                " I mean it!",
                " Right NOW!",
                " Don't make me angrier!",
                " This is important!",
                " Trust me on this!",
                " You know I'm right!",
                " It's that simple!"
            ]
            response += random.choice(variations)
        
        return response
            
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
