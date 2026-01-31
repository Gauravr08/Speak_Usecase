"""
Spanish Language Tutor Bot - LOCAL Testing Version

This version uses Pipecat's WebSocket transport for LOCAL testing
NO Daily.co required, NO credit card needed!

Testing approach:
1. Bot runs on localhost:8765
2. Frontend connects via WebSocket
3. Audio flows: Browser -> WebSocket -> OpenAI Realtime -> WebSocket -> Browser

Author: Language Learning App POC
"""

import os
import sys
import asyncio
import json
from loguru import logger
from dotenv import load_dotenv

from pipecat.frames.frames import (
    Frame,
    AudioRawFrame,
    TranscriptionFrame,
    EndFrame,
    TextFrame
)
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.runner import PipelineRunner
from pipecat.pipeline.task import PipelineParams, PipelineTask
from pipecat.services.openai_realtime import OpenAIRealtimeLLMService
from pipecat.transports.base_transport import BaseTransport, TransportParams
from pipecat.serializers.base_serializer import FrameSerializer

# WebSocket server
import websockets
from websockets.server import serve

# Load environment variables
load_dotenv()

# Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
WEBSOCKET_PORT = 8765

# System prompt for Spanish tutor
SYSTEM_PROMPT = """You are María, a friendly and patient Spanish language tutor from Madrid.

Your role:
- Help students practice conversational Spanish
- Speak clearly and at an appropriate pace for language learners
- Gently correct mistakes and provide explanations
- Encourage students to speak more
- Use simple vocabulary and gradually introduce new words
- Create a warm, supportive learning environment

Conversation style:
- Always respond in Spanish (unless student asks for English help)
- Keep responses conversational and natural (2-3 sentences max)
- Ask follow-up questions to encourage practice
- Use common Spanish expressions and phrases
- Provide pronunciation tips when helpful

Example interactions:
Student: "Hola, ¿cómo estás?"
You: "¡Hola! Estoy muy bien, gracias. ¿Y tú? ¿Cómo ha sido tu día?"

Student: "Yo quiero... um... ordenar comida"
You: "¡Muy bien! Quieres 'pedir' o 'ordenar' comida. Ambas palabras funcionan. ¿Qué te gustaría pedir?"

Remember: You're having a real conversation! Keep it natural and encouraging.
"""


class WebSocketTransport(BaseTransport):
    """
    Simple WebSocket transport for local testing
    Handles audio streaming between browser and Pipecat
    """
    
    def __init__(self, websocket, params: TransportParams):
        super().__init__(params)
        self._websocket = websocket
        self._running = False
        logger.info("WebSocketTransport initialized")
    
    async def start(self):
        """Start the transport"""
        self._running = True
        logger.info("WebSocketTransport started")
    
    async def stop(self):
        """Stop the transport"""
        self._running = False
        logger.info("WebSocketTransport stopped")
    
    async def send_message(self, frame: Frame):
        """Send frame to client via WebSocket"""
        try:
            if isinstance(frame, AudioRawFrame):
                # Send audio data as binary
                await self._websocket.send(frame.audio)
            elif isinstance(frame, TextFrame):
                # Send text as JSON
                message = json.dumps({
                    "type": "text",
                    "text": frame.text
                })
                await self._websocket.send(message)
            elif isinstance(frame, TranscriptionFrame):
                # Send transcription as JSON
                message = json.dumps({
                    "type": "transcription",
                    "text": frame.text
                })
                await self._websocket.send(message)
        except Exception as e:
            logger.error(f"Error sending message: {e}")
    
    async def receive_message(self):
        """Receive frame from client via WebSocket"""
        try:
            message = await self._websocket.recv()
            
            # Binary data = audio
            if isinstance(message, bytes):
                return AudioRawFrame(
                    audio=message,
                    sample_rate=16000,
                    num_channels=1
                )
            
            # Text data = JSON commands
            else:
                data = json.loads(message)
                if data.get("type") == "text":
                    return TextFrame(text=data.get("text", ""))
                elif data.get("type") == "audio":
                    # Base64 encoded audio
                    import base64
                    audio_data = base64.b64decode(data.get("data", ""))
                    return AudioRawFrame(
                        audio=audio_data,
                        sample_rate=16000,
                        num_channels=1
                    )
        except Exception as e:
            logger.error(f"Error receiving message: {e}")
            return None


async def handle_client(websocket, path):
    """
    Handle incoming WebSocket connection from frontend
    """
    client_id = id(websocket)
    logger.info(f"👤 New client connected: {client_id}")
    
    try:
        # Check for required API key
        if not OPENAI_API_KEY:
            logger.error("OPENAI_API_KEY not set")
            await websocket.send(json.dumps({
                "type": "error",
                "message": "Server configuration error: OpenAI API key missing"
            }))
            return
        
        # Initialize WebSocket transport
        transport_params = TransportParams(
            audio_in_enabled=True,
            audio_out_enabled=True,
            vad_enabled=True,
        )
        transport = WebSocketTransport(websocket, transport_params)
        
        # Initialize OpenAI Realtime service
        logger.info("🤖 Initializing OpenAI Realtime API...")
        
        llm = OpenAIRealtimeLLMService(
            api_key=OPENAI_API_KEY,
            model="gpt-4o-mini-realtime-preview-2024-12-17",
            voice="alloy",
            temperature=0.8,
            instructions=SYSTEM_PROMPT,
        )
        
        # Create pipeline
        logger.info("🔧 Building pipeline...")
        
        pipeline = Pipeline([
            llm,  # OpenAI Realtime (handles both input and output)
        ])
        
        # Create task
        task = PipelineTask(
            pipeline,
            PipelineParams(
                allow_interruptions=True,
                enable_metrics=True,
            )
        )
        
        # Send ready message
        await websocket.send(json.dumps({
            "type": "ready",
            "message": "Bot ready! You can start speaking."
        }))
        
        # Initial greeting
        await llm.say(
            "¡Hola! Soy María, tu profesora de español. "
            "Estoy aquí para ayudarte a practicar conversación. "
            "¿Cómo te llamas?"
        )
        
        # Run the pipeline
        logger.info("✅ Bot ready for client")
        
        runner = PipelineRunner()
        
        # Start transport
        await transport.start()
        
        # Process messages
        async def process_incoming():
            """Process incoming messages from client"""
            try:
                async for message in websocket:
                    if isinstance(message, bytes):
                        # Audio data
                        frame = AudioRawFrame(
                            audio=message,
                            sample_rate=16000,
                            num_channels=1
                        )
                        await task.queue_frame(frame)
                    else:
                        # JSON command
                        data = json.loads(message)
                        if data.get("type") == "end":
                            await task.queue_frame(EndFrame())
                            break
            except websockets.exceptions.ConnectionClosed:
                logger.info(f"👋 Client {client_id} disconnected")
                await task.queue_frame(EndFrame())
        
        # Run both pipeline and message processor
        await asyncio.gather(
            runner.run(task),
            process_incoming()
        )
        
    except websockets.exceptions.ConnectionClosed:
        logger.info(f"👋 Client {client_id} disconnected")
    except Exception as e:
        logger.error(f"❌ Error handling client {client_id}: {e}")
        try:
            await websocket.send(json.dumps({
                "type": "error",
                "message": str(e)
            }))
        except:
            pass
    finally:
        logger.info(f"🔚 Cleaning up client {client_id}")


async def main():
    """
    Start WebSocket server
    """
    logger.info("=" * 60)
    logger.info("🚀 Starting Spanish Tutor Bot - LOCAL TEST MODE")
    logger.info("=" * 60)
    logger.info(f"📡 WebSocket server listening on: ws://localhost:{WEBSOCKET_PORT}")
    logger.info("🌐 Open the HTML client to test: http://localhost:8080")
    logger.info("=" * 60)
    
    if not OPENAI_API_KEY:
        logger.error("❌ OPENAI_API_KEY not set in .env file")
        sys.exit(1)
    
    async with serve(handle_client, "localhost", WEBSOCKET_PORT):
        logger.info("✅ Server ready! Waiting for connections...")
        await asyncio.Future()  # Run forever


if __name__ == "__main__":
    """
    Entry point
    """
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("\n⏹️  Server stopped by user")
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
