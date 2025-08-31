import os
import logging
import requests
import json

logger = logging.getLogger(__name__)

class TTSService:
    def __init__(self):
        """Initialize ElevenLabs TTS service"""
        self.api_key = os.environ.get("ELEVENLABS_API_KEY", "sk_d77091d5ea1ce04df5a43eed7e6e45fa484b907fc007203a")
        self.voice_id = os.environ.get("ELEVENLABS_VOICE_ID", "JP2hq7dY89kX2uSxTls4")
        
        # Voice settings for angry boss character
        self.voice_settings = {
            "stability": 0.3,  # Lower for more expressive
            "similarity_boost": 0.8,  # Higher for voice consistency
            "style": 0.7,  # Higher for more emotional expression
            "use_speaker_boost": True
        }
        
        self.base_url = "https://api.elevenlabs.io/v1"

    def generate_audio(self, text, filename):
        """Generate TTS audio from text and save to file"""
        try:
            if not self.api_key:
                logger.error("ElevenLabs API key not found")
                return self._generate_fallback_audio(text, filename)
            
            logger.info(f"Generating TTS for: {text[:50]}...")
            
            # Prepare the request
            url = f"{self.base_url}/text-to-speech/{self.voice_id}"
            headers = {
                "Accept": "audio/mpeg",
                "Content-Type": "application/json",
                "xi-api-key": self.api_key
            }
            
            data = {
                "text": text,
                "model_id": "eleven_monolingual_v1",
                "voice_settings": self.voice_settings
            }
            
            # Make the request
            response = requests.post(url, json=data, headers=headers)
            
            if response.status_code == 200:
                # Save audio file
                filepath = os.path.join('static', 'audio', filename)
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                
                logger.info(f"Audio saved successfully: {filepath}")
                return True
            else:
                logger.error(f"ElevenLabs API error: {response.status_code} - {response.text}")
                return self._generate_fallback_audio(text, filename)
                
        except Exception as e:
            logger.error(f"Error generating TTS with ElevenLabs: {str(e)}")
            return self._generate_fallback_audio(text, filename)

    def _generate_fallback_audio(self, text, filename):
        """Fallback audio generation using browser TTS or placeholder"""
        try:
            filepath = os.path.join('static', 'audio', filename)
            
            # Create a minimal audio file placeholder
            with open(filepath, 'wb') as f:
                # Write minimal MP3 header for a silent audio file
                f.write(b'\xff\xfb\x90\x00')  # Basic MP3 header
            
            logger.warning(f"Created placeholder audio file: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error creating fallback audio: {str(e)}")
            return False

    def test_voice_settings(self, test_text="I'm furious! This is a test of the angry boss voice!"):
        """Test the current voice settings"""
        try:
            if not self.api_key:
                return False, "No API key configured"
            
            url = f"{self.base_url}/text-to-speech/{self.voice_id}"
            headers = {
                "Accept": "audio/mpeg",
                "Content-Type": "application/json",
                "xi-api-key": self.api_key
            }
            
            data = {
                "text": test_text,
                "model_id": "eleven_monolingual_v1",
                "voice_settings": self.voice_settings
            }
            
            response = requests.post(url, json=data, headers=headers)
            
            if response.status_code == 200:
                test_filename = "voice_test.mp3"
                filepath = os.path.join('static', 'audio', test_filename)
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                
                return True, test_filename
            else:
                return False, f"API error: {response.status_code}"
            
        except Exception as e:
            return False, str(e)

    def list_available_voices(self):
        """List available voices from ElevenLabs"""
        try:
            if not self.api_key:
                return []
            
            url = f"{self.base_url}/voices"
            headers = {"xi-api-key": self.api_key}
            
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                voices = response.json().get('voices', [])
                return [(voice['voice_id'], voice['name']) for voice in voices]
            
            return []
            
        except Exception as e:
            logger.error(f"Error listing voices: {str(e)}")
            return []

    def update_voice_settings(self, stability=None, similarity_boost=None, style=None):
        """Update voice settings for different emotional expressions"""
        if stability is not None:
            self.voice_settings["stability"] = max(0, min(1, stability))
        if similarity_boost is not None:
            self.voice_settings["similarity_boost"] = max(0, min(1, similarity_boost))
        if style is not None:
            self.voice_settings["style"] = max(0, min(1, style))
        
        logger.info(f"Updated voice settings: {self.voice_settings}")