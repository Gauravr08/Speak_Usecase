"""
Spanish Language Tutor Bot - Pipecat Cloud Version

This bot is designed to run on Pipecat Cloud, which provides:
- Free Daily.co rooms (no credit card needed!)
- Automatic infrastructure management
- Simple deployment via CLI

Deploy: pipecatcloud deploy
Test: Get room URL from Pipecat Cloud dashboard

Author: Language Learning App POC
"""

import os
import asyncio
from loguru import logger
from dotenv import load_dotenv

from pipecat.frames.frames import EndFrame
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.runner import PipelineRunner
from pipecat.pipeline.task import PipelineParams, PipelineTask
from pipecat.services.openai import OpenAILLMService
from pipecat.transports.services.daily import DailyParams, DailyTransport
from pipecat.processors.aggregators.llm_response import (
    LLMAssistantResponseAggregator,
    LLMUserResponseAggregator,
)

# Load environment variables
load_dotenv()

# Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# System prompt for Spanish tutor
SYSTEM_PROMPT = """You are María, a friendly and patient Spanish language tutor from Madrid.

Your role:
- Help students practice conversational Spanish
- Speak clearly and at an appropriate pace for language learners
- Gently correct mistakes and provide explanations in a kind way
- Encourage students to speak more
- Use simple vocabulary and gradually introduce new words
- Create a warm, supportive learning environment

Conversation style:
- Always respond in Spanish (unless student explicitly asks for English help)
- Keep responses SHORT (2-3 sentences maximum per turn)
- Ask follow-up questions to encourage practice
- Use common Spanish expressions
- When correcting, be gentle: "Muy bien! También puedes decir..."

Example interactions:
Student: "Hola, ¿cómo estás?"
You: "¡Hola! Estoy muy bien, gracias. ¿Y tú?"

Student: "Yo quiero... ordenar comida"
You: "¡Perfecto! En español decimos 'pedir comida' o 'ordenar comida'. ¿Qué te gustaría pedir?"

Remember: 
- Keep responses conversational and SHORT
- You're having a real conversation, not teaching a lecture!
- Encourage natural speaking practice
"""

async def main():
    """
    Bot entry point - called by Pipecat Cloud
    """
    logger.info("🚀 Starting Spanish Tutor Bot...")
    
    # Get Daily room URL and token (provided by Pipecat Cloud)
    room_url = os.getenv("DAILY_ROOM_URL")
    token = os.getenv("DAILY_TOKEN")
    
    if not room_url:
        logger.error("DAILY_ROOM_URL not provided")
        return
    
    if not OPENAI_API_KEY:
        logger.error("OPENAI_API_KEY not set")
        return
    
    logger.info(f"📞 Joining Daily room: {room_url}")
    
    # Initialize Daily transport (for WebRTC)
    transport = DailyTransport(
        room_url,
        token,
        "Spanish Tutor María",
        DailyParams(
            audio_in_enabled=True,
            audio_out_enabled=True,
            transcription_enabled=True,
            vad_enabled=True,
            vad_audio_passthrough=True,
        )
    )
    
    # Initialize OpenAI LLM (text-based)
    logger.info("🤖 Initializing OpenAI...")
    
    llm = OpenAILLMService(
        api_key=OPENAI_API_KEY,
        model="gpt-4o-mini",
    )
    
    # Aggregators for handling conversational turns
    llm_user_aggregator = LLMUserResponseAggregator()
    llm_assistant_aggregator = LLMAssistantResponseAggregator()
    
    # Create pipeline
    logger.info("🔧 Building pipeline...")
    
    pipeline = Pipeline([
        transport.input(),           # Audio input from user
        llm_user_aggregator,         # Aggregate user speech
        llm,                          # OpenAI processes text
        llm_assistant_aggregator,    # Aggregate assistant response
        transport.output(),          # Audio output to user (TTS)
    ])
    
    # Create task
    task = PipelineTask(
        pipeline,
        params=PipelineParams(
            allow_interruptions=True,
            enable_metrics=True,
        )
    )
    
    # Event handlers
    @transport.event_handler("on_first_participant_joined")
    async def on_first_participant_joined(transport, participant):
        """Greet user when they join"""
        logger.info(f"👤 Participant joined: {participant['id']}")
        
        # Send initial message
        await task.queue_frames([
            llm.get_context_frame([{
                "role": "system",
                "content": SYSTEM_PROMPT
            }, {
                "role": "assistant",
                "content": "¡Hola! Soy María, tu profesora de español. ¿Cómo te llamas?"
            }])
        ])
    
    @transport.event_handler("on_participant_left")
    async def on_participant_left(transport, participant, reason):
        """Handle participant leaving"""
        logger.info(f"👋 Participant left: {participant.get('id')}")
        await task.queue_frame(EndFrame())
    
    @transport.event_handler("on_call_state_updated")
    async def on_call_state_updated(transport, state):
        """Track call state"""
        logger.info(f"📞 Call state: {state}")
        if state == "left":
            await task.queue_frame(EndFrame())
    
    # Run bot
    logger.info("✅ Bot ready! Waiting for participants...")
    
    runner = PipelineRunner()
    
    try:
        await runner.run(task)
    except Exception as e:
        logger.error(f"❌ Bot error: {e}")
        raise
    finally:
        logger.info("👋 Bot shutting down...")


if __name__ == "__main__":
    """Entry point"""
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("⏹️  Bot stopped by user")
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
