"""
Local Spanish Tutor Bot - Windows Compatible
Uses WebSocket for audio streaming (no Daily.co SDK needed on Windows)
"""

import asyncio
import aiohttp
import os
import sys
import json
from dotenv import load_dotenv

load_dotenv()

# Check for required API keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    print("❌ Error: OPENAI_API_KEY not found in .env file")
    sys.exit(1)

print("✅ API key loaded successfully")

async def test_openai_realtime():
    """Test connection to OpenAI Realtime API"""
    print("\n🔌 Testing OpenAI Realtime API connection...")
    
    url = "wss://api.openai.com/v1/realtime?model=gpt-4o-realtime-preview-2024-12-17"
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "OpenAI-Beta": "realtime=v1"
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.ws_connect(url, headers=headers) as ws:
                print("✅ Connected to OpenAI Realtime API!")
                
                # Configure the session for Spanish tutoring
                config = {
                    "type": "session.update",
                    "session": {
                        "modalities": ["text", "audio"],
                        "instructions": """You are a friendly Spanish language tutor named María. 
                        Help users learn Spanish through conversation. 
                        Speak in both Spanish and English, adjusting based on the user's level.
                        Be encouraging and patient. Correct mistakes gently.
                        Start by greeting the user in Spanish and asking their name.""",
                        "voice": "alloy",
                        "input_audio_format": "pcm16",
                        "output_audio_format": "pcm16",
                        "turn_detection": {
                            "type": "server_vad",
                            "threshold": 0.5,
                            "prefix_padding_ms": 300,
                            "silence_duration_ms": 500
                        }
                    }
                }
                
                await ws.send_json(config)
                print("✅ Session configured for Spanish tutoring")
                
                # Wait for session confirmation
                async for msg in ws:
                    if msg.type == aiohttp.WSMsgType.TEXT:
                        data = json.loads(msg.data)
                        event_type = data.get("type", "")
                        
                        if event_type == "session.created":
                            print(f"✅ Session created: {data.get('session', {}).get('id', 'unknown')}")
                        elif event_type == "session.updated":
                            print("✅ Session updated successfully!")
                            print("\n🎉 OpenAI Realtime API is working!")
                            print("\n📝 Next step: Run the web server to test voice interaction")
                            break
                        elif event_type == "error":
                            print(f"❌ Error: {data.get('error', {}).get('message', 'Unknown error')}")
                            break
                    elif msg.type == aiohttp.WSMsgType.ERROR:
                        print(f"❌ WebSocket error: {ws.exception()}")
                        break
                        
    except aiohttp.ClientError as e:
        print(f"❌ Connection failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False
    
    return True

async def main():
    print("=" * 60)
    print("🇪🇸 Spanish Tutor - Local Test")
    print("=" * 60)
    
    success = await test_openai_realtime()
    
    if success:
        print("\n" + "=" * 60)
        print("✅ All systems ready!")
        print("=" * 60)
        print("\n📌 To test with voice, run:")
        print("   python web_server.py")
        print("\n   Then open: http://localhost:8080")
        print("   Click 'Start' and speak in Spanish or English")
    else:
        print("\n❌ Setup incomplete. Please check your API keys.")

if __name__ == "__main__":
    asyncio.run(main())
