"""
Simple Local Voice Bot - Spanish Tutor
Uses OpenAI Realtime API directly via WebSocket
NO Pipecat Cloud, NO Daily.co, NO credit card needed!

This is a simplified approach for immediate testing.

How it works:
1. Run this script: python simple-voice-bot.py
2. Open http://localhost:8080 in Chrome
3. Click "Start" and talk to María!

Requirements:
- OpenAI API key with Realtime API access
- Python 3.10+
- Chrome browser (best WebRTC support)
"""

import os
import asyncio
import json
from dotenv import load_dotenv
from loguru import logger

import websockets
from websockets.server import serve
from aiohttp import web, ClientSession

# Load environment
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_REALTIME_MODEL = "gpt-4o-mini-realtime-preview-2024-12-17"

# Spanish tutor prompt
SYSTEM_PROMPT = """You are María, a friendly Spanish language tutor from Madrid.

Your teaching style:
- Speak ONLY in Spanish (unless asked for English translation)
- Keep responses SHORT - 2-3 sentences maximum
- Be encouraging and patient
- Gently correct mistakes: "Muy bien! También puedes decir..."
- Ask follow-up questions to encourage conversation
- Use simple, clear Spanish appropriate for learners

Example conversation:
Student: "Hola, ¿cómo estás?"
You: "¡Hola! Estoy muy bien, gracias. ¿Y tú? ¿Cómo ha sido tu día?"

Student: "Yo quiero... ordenar comida"
You: "¡Perfecto! Quieres 'pedir comida'. ¿Qué te gustaría pedir?"

Remember: Short responses, natural conversation, lots of encouragement!
"""


class OpenAIRealtimeClient:
    """Manages connection to OpenAI Realtime API"""
    
    def __init__(self):
        self.ws = None
        self.client_ws = None  # WebSocket to browser
        
    async def connect(self):
        """Connect to OpenAI Realtime API"""
        url = f"wss://api.openai.com/v1/realtime?model={OPENAI_REALTIME_MODEL}"
        headers = {
            "Authorization": f"Bearer {OPENAI_API_KEY}",
            "OpenAI-Beta": "realtime=v1"
        }
        
        self.ws = await websockets.connect(url, extra_headers=headers)
        logger.info("✅ Connected to OpenAI Realtime API")
        
        # Configure session
        await self.ws.send(json.dumps({
            "type": "session.update",
            "session": {
                "modalities": ["text", "audio"],
                "instructions": SYSTEM_PROMPT,
                "voice": "alloy",
                "input_audio_format": "pcm16",
                "output_audio_format": "pcm16",
                "input_audio_transcription": {
                    "model": "whisper-1"
                },
                "turn_detection": {
                    "type": "server_vad",
                    "threshold": 0.5,
                    "prefix_padding_ms": 300,
                    "silence_duration_ms": 500
                }
            }
        }))
        
    async def send_audio(self, audio_data):
        """Send audio to OpenAI"""
        if self.ws:
            await self.ws.send(json.dumps({
                "type": "input_audio_buffer.append",
                "audio": audio_data  # Base64 encoded PCM16
            }))
            
    async def commit_audio(self):
        """Tell OpenAI we're done sending audio"""
        if self.ws:
            await self.ws.send(json.dumps({
                "type": "input_audio_buffer.commit"
            }))
            
    async def listen(self):
        """Listen for responses from OpenAI and forward to client"""
        try:
            async for message in self.ws:
                data = json.loads(message)
                event_type = data.get("type")
                
                # Log events
                logger.debug(f"OpenAI event: {event_type}")
                
                # Forward relevant events to client
                if event_type == "response.audio.delta":
                    # Audio response from AI
                    if self.client_ws:
                        await self.client_ws.send(json.dumps({
                            "type": "audio",
                            "data": data.get("delta")
                        }))
                        
                elif event_type == "conversation.item.input_audio_transcription.completed":
                    # User's speech transcribed
                    transcript = data.get("transcript", "")
                    logger.info(f"👤 User: {transcript}")
                    if self.client_ws:
                        await self.client_ws.send(json.dumps({
                            "type": "user_transcript",
                            "text": transcript
                        }))
                        
                elif event_type == "response.audio_transcript.delta":
                    # AI's speech transcribed
                    transcript = data.get("delta", "")
                    if transcript and self.client_ws:
                        await self.client_ws.send(json.dumps({
                            "type": "bot_transcript",
                            "text": transcript
                        }))
                        
                elif event_type == "response.audio_transcript.done":
                    # Complete AI response
                    transcript = data.get("transcript", "")
                    logger.info(f"🤖 María: {transcript}")
                    
                elif event_type == "error":
                    error = data.get("error", {})
                    logger.error(f"❌ OpenAI error: {error}")
                    if self.client_ws:
                        await self.client_ws.send(json.dumps({
                            "type": "error",
                            "message": error.get("message", "Unknown error")
                        }))
                        
        except Exception as e:
            logger.error(f"Error in listen loop: {e}")
            
    async def close(self):
        """Close connection"""
        if self.ws:
            await self.ws.close()


async def handle_client(websocket, path):
    """Handle WebSocket connection from browser"""
    client_id = id(websocket)
    logger.info(f"👤 Client {client_id} connected")
    
    openai_client = OpenAIRealtimeClient()
    openai_client.client_ws = websocket
    
    try:
        # Connect to OpenAI
        await openai_client.connect()
        
        # Start listening for OpenAI responses
        listen_task = asyncio.create_task(openai_client.listen())
        
        # Send ready message
        await websocket.send(json.dumps({
            "type": "ready",
            "message": "Connected! Start speaking in Spanish!"
        }))
        
        # Send initial greeting
        await openai_client.ws.send(json.dumps({
            "type": "response.create",
            "response": {
                "modalities": ["text", "audio"],
                "instructions": "Greet the student warmly in Spanish and ask their name."
            }
        }))
        
        # Handle messages from client
        async for message in websocket:
            data = json.loads(message)
            msg_type = data.get("type")
            
            if msg_type == "audio":
                # Audio from user
                audio_data = data.get("data")
                await openai_client.send_audio(audio_data)
                
            elif msg_type == "audio_end":
                # User stopped speaking
                await openai_client.commit_audio()
                
            elif msg_type == "stop":
                # User wants to end session
                break
                
    except websockets.exceptions.ConnectionClosed:
        logger.info(f"👋 Client {client_id} disconnected")
    except Exception as e:
        logger.error(f"❌ Error handling client {client_id}: {e}")
        import traceback
        traceback.print_exc()
    finally:
        listen_task.cancel()
        await openai_client.close()
        logger.info(f"🔚 Cleaned up client {client_id}")


async def start_websocket_server():
    """Start WebSocket server for browser clients"""
    logger.info("🚀 Starting WebSocket server on ws://localhost:8765")
    async with serve(handle_client, "localhost", 8765):
        await asyncio.Future()  # Run forever


async def start_http_server():
    """Start HTTP server for serving the web client"""
    app = web.Application()
    
    async def index(request):
        """Serve the HTML client"""
        html = open("simple-client.html", "r", encoding="utf-8").read()
        return web.Response(text=html, content_type="text/html")
    
    app.router.add_get("/", index)
    
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "localhost", 8080)
    await site.start()
    
    logger.info("🌐 HTTP server running on http://localhost:8080")
    logger.info("👉 Open http://localhost:8080 in Chrome to test!")


async def main():
    """Start both servers"""
    if not OPENAI_API_KEY:
        logger.error("❌ OPENAI_API_KEY not set in .env file")
        return
        
    logger.info("=" * 60)
    logger.info("🎤 Spanish Tutor Voice Bot - Local Server")
    logger.info("=" * 60)
    
    # Start both servers
    await asyncio.gather(
        start_http_server(),
        start_websocket_server()
    )


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("\n👋 Server stopped")
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
