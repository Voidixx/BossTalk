# Angry Boss TTS - YouTube Shorts Live Stream

## Overview

An interactive AI-powered TTS (Text-to-Speech) application designed for YouTube Shorts live streaming. The system features an "Angry Boss" character that responds to chat messages with witty, sarcastic responses using OpenAI's GPT model and ElevenLabs TTS service. The application provides real-time audio generation, queue management, and an engaging web interface with character animations.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Backend Architecture
- **Framework**: Flask web application with threaded request handling
- **Response Generation**: OpenAI GPT-5 integration with custom "Angry Boss" personality prompts
- **TTS Service**: ElevenLabs API for high-quality voice synthesis with customizable voice settings
- **Audio Queue System**: Thread-safe deque-based queue for sequential audio processing and playback
- **Session Management**: Flask sessions with configurable secret keys

### Frontend Architecture
- **UI Framework**: Bootstrap with dark theme for responsive design
- **JavaScript Architecture**: Class-based ES6 structure with modular functionality
- **Real-time Updates**: AJAX-based communication with status polling
- **Character Animation**: CSS-based boss character with speaking animations
- **Audio Management**: HTML5 audio elements with queue-based playback control

### Queue Management System
- **Threading**: Separate thread management for audio generation and playback
- **Status Tracking**: Comprehensive item lifecycle management (queued → processing → completed/failed)
- **Concurrency Control**: Thread locks for safe queue operations
- **Error Handling**: Graceful fallback mechanisms for failed TTS generation

### API Structure
- **POST /chat**: Primary endpoint for message processing and TTS generation
- **GET /**: Serves the main web interface
- **Static Routes**: Audio file serving and asset management
- **RESTful Design**: JSON-based request/response patterns

## External Dependencies

### AI Services
- **OpenAI API**: GPT-5 model for intelligent response generation with custom personality prompts
- **ElevenLabs API**: Professional TTS service with voice customization and emotional expression controls

### Frontend Libraries
- **Bootstrap 5**: UI framework with Replit dark theme integration
- **Font Awesome**: Icon library for enhanced visual elements

### Python Libraries
- **Flask**: Web framework for HTTP request handling
- **OpenAI**: Official client library for GPT model integration
- **ElevenLabs**: TTS service integration with voice cloning capabilities
- **Threading**: Built-in Python module for concurrent audio processing

### Environment Configuration
- Required API keys: `OPENAI_API_KEY`, `ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID`
- Configurable session secrets and voice parameters
- Static file serving for generated audio content