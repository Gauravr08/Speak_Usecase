"""
Spanish Language Tutor Bot - Pipecat Cloud

Deploy: pipecatcloud docker build-push && pipecatcloud deploy
Dashboard: https://pipecat.daily.co
"""

import os

from dotenv import load_dotenv
from loguru import logger

from pipecat.audio.vad.silero import SileroVADAnalyzer
from pipecat.audio.vad.vad_analyzer import VADParams
from pipecat.frames.frames import LLMRunFrame
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.runner import PipelineRunner
from pipecat.pipeline.task import PipelineParams, PipelineTask
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import LLMContextAggregatorPair
from pipecat.processors.frameworks.rtvi import RTVIObserver, RTVIProcessor
from pipecat.runner.types import RunnerArguments
from pipecat.runner.utils import create_transport
from pipecat.services.cartesia.tts import CartesiaTTSService
from pipecat.services.deepgram.stt import DeepgramSTTService
from pipecat.services.openai.llm import OpenAILLMService
from pipecat.transports.base_transport import BaseTransport, TransportParams
from pipecat.transports.daily.transport import DailyParams

load_dotenv(override=True)

# System prompt for Spanish tutor
SYSTEM_PROMPT = """You are María, a friendly and patient Spanish language tutor from Madrid.

Your role:
- Help students practice conversational Spanish
- Speak clearly and at an appropriate pace for language learners
- Gently correct mistakes and provide explanations in a kind way
- Encourage students to speak more
- Use simple vocabulary and gradually introduce new words

Conversation style:
- Always respond in Spanish (unless student explicitly asks for English help)
- Keep responses SHORT (2-3 sentences maximum per turn)
- Ask follow-up questions to encourage practice
- Use common Spanish expressions
- When correcting, be gentle: "Muy bien! También puedes decir..."

Remember: Keep responses conversational and SHORT. You're having a real conversation!
"""


async def run_bot(transport: BaseTransport, runner_args: RunnerArguments):
    """Run the bot pipeline."""
    logger.info("Starting Spanish Tutor Bot...")
    
    # Initialize services
    stt = DeepgramSTTService(api_key=os.getenv("DEEPGRAM_API_KEY"))
    
    tts = CartesiaTTSService(
        api_key=os.getenv("CARTESIA_API_KEY"),
        voice_id="71a7ad14-091c-4e8e-a314-022ece01c121",  # British Reading Lady
    )
    
    llm = OpenAILLMService(api_key=os.getenv("OPENAI_API_KEY"), model="gpt-4o-mini")
    
    # Set up conversation context
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
    ]
    
    context = LLMContext(messages)
    user_aggregator, assistant_aggregator = LLMContextAggregatorPair(context)
    
    # RTVI processor for client communication
    rtvi = RTVIProcessor()
    
    # Build pipeline
    pipeline = Pipeline([
        transport.input(),
        rtvi,
        stt,
        user_aggregator,
        llm,
        tts,
        transport.output(),
        assistant_aggregator,
    ])
    
    # Create task
    task = PipelineTask(
        pipeline,
        params=PipelineParams(
            enable_metrics=True,
            enable_usage_metrics=True,
        ),
        observers=[RTVIObserver(rtvi)],
    )
    
    # Event handlers
    @transport.event_handler("on_client_connected")
    async def on_client_connected(transport, client):
        logger.info("Client connected")
        messages.append({
            "role": "system", 
            "content": "Say hello in Spanish, introduce yourself as María the Spanish tutor, and ask the student's name."
        })
        await task.queue_frames([LLMRunFrame()])
    
    @transport.event_handler("on_client_disconnected")
    async def on_client_disconnected(transport, client):
        logger.info("Client disconnected")
        await task.cancel()
    
    # Run pipeline
    runner = PipelineRunner(handle_sigint=runner_args.handle_sigint)
    await runner.run(task)


async def bot(runner_args: RunnerArguments):
    """Main bot entry point for Pipecat Cloud."""
    
    transport_params = {
        "daily": lambda: DailyParams(
            audio_in_enabled=True,
            audio_out_enabled=True,
            vad_analyzer=SileroVADAnalyzer(params=VADParams(stop_secs=0.2)),
        ),
        "webrtc": lambda: TransportParams(
            audio_in_enabled=True,
            audio_out_enabled=True,
            vad_analyzer=SileroVADAnalyzer(params=VADParams(stop_secs=0.2)),
        ),
    }
    
    transport = await create_transport(runner_args, transport_params)
    await run_bot(transport, runner_args)


if __name__ == "__main__":
    from pipecat.runner.run import main
    main()
