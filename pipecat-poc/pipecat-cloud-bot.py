"""
Spanish Tutor Bot with Pipecat Cloud API
Uses Pipecat Cloud's HTTP API directly (no CLI needed!)

Pipecat Cloud = Daily.co + Bot Infrastructure
- Free 10,000 minutes/month
- No credit card required
- Designed for AI voice bots
"""

import os
import asyncio
import json
import aiohttp
from aiohttp import web
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
PIPECAT_API_KEY = os.getenv('PIPECAT_API_KEY')  # Get from pipecat.ai
PIPECAT_API_URL = 'https://api.pipecat.ai/v1'  # Pipecat Cloud API

# System prompt for Spanish tutor
SYSTEM_PROMPT = """You are a friendly Spanish language tutor. 
Your student is practicing conversational Spanish.

Guidelines:
- Speak primarily in Spanish
- Correct mistakes gently
- Provide encouragement
- Keep responses conversational and natural
- If the student struggles, provide English explanations
- Ask follow-up questions to keep the conversation flowing

Start by greeting the student in Spanish and asking how they want to practice today."""


class PipecatCloudManager:
    """Manages Pipecat Cloud sessions via HTTP API"""
    
    def __init__(self, api_key):
        self.api_key = api_key
        self.headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
    
    async def create_session(self, http_session):
        """Create a bot session with Daily.co room"""
        async with http_session.post(
            f'{PIPECAT_API_URL}/bots',
            headers=self.headers,
            json={
                'bot_profile': 'voice_2024_10',
                'max_duration': 3600,  # 1 hour
                'config': {
                    'tts': {
                        'voice': 'alloy'
                    },
                    'llm': {
                        'model': 'gpt-4o-realtime-preview-2024-12-17',
                        'messages': [
                            {
                                'role': 'system',
                                'content': SYSTEM_PROMPT
                            }
                        ]
                    }
                },
                'services': {
                    'llm': 'openai',
                    'tts': 'openai'
                }
            }
        ) as resp:
            if resp.status in [200, 201]:
                data = await resp.json()
                return data
            else:
                error_text = await resp.text()
                status = resp.status
                raise Exception(f"Pipecat API error (HTTP {status}): {error_text}")
    
    async def get_session(self, http_session, bot_id):
        """Get session status"""
        async with http_session.get(
            f'{PIPECAT_API_URL}/bots/{bot_id}',
            headers=self.headers
        ) as resp:
            if resp.status == 200:
                return await resp.json()
            else:
                return None
    
    async def end_session(self, http_session, bot_id):
        """End a bot session"""
        async with http_session.delete(
            f'{PIPECAT_API_URL}/bots/{bot_id}',
            headers=self.headers
        ) as resp:
            return resp.status in [200, 204]


class SpanishTutorBot:
    """Spanish tutor bot with Pipecat Cloud"""
    
    def __init__(self):
        if not PIPECAT_API_KEY:
            print("⚠️  Warning: PIPECAT_API_KEY not set")
            print("   Sign up at: https://pipecat.ai")
            print("   Get API key (no credit card needed!)")
            print()
        
        self.pipecat = PipecatCloudManager(PIPECAT_API_KEY) if PIPECAT_API_KEY else None
        self.active_sessions = {}
    
    async def create_session(self, request):
        """Create a new conversation session"""
        if not self.pipecat:
            return web.json_response({
                'error': 'PIPECAT_API_KEY not configured',
                'message': 'Please sign up at https://pipecat.ai and add your API key to .env'
            }, status=500)
        
        session_id = os.urandom(16).hex()
        
        async with aiohttp.ClientSession() as http_session:
            try:
                # Create bot session (includes Daily.co room)
                bot_data = await self.pipecat.create_session(http_session)
                
                bot_id = bot_data.get('bot_id')
                room_url = bot_data.get('room_url')
                
                self.active_sessions[session_id] = {
                    'bot_id': bot_id,
                    'room_url': room_url
                }
                
                print(f"✅ Session created: {session_id}")
                print(f"   Bot ID: {bot_id}")
                print(f"   Room: {room_url}")
                
                return web.json_response({
                    'session_id': session_id,
                    'room_url': room_url,
                    'bot_id': bot_id,
                    'instructions': 'Join the room and start speaking in Spanish!'
                })
                
            except Exception as e:
                import traceback
                print(f"❌ Error: {str(e)}")
                print(traceback.format_exc())
                return web.json_response({
                    'error': str(e),
                    'message': f'Failed to create session: {str(e)}'
                }, status=500)
    
    async def get_session_status(self, request):
        """Get session status"""
        session_id = request.match_info['session_id']
        
        if session_id not in self.active_sessions:
            return web.json_response({'error': 'Session not found'}, status=404)
        
        session_data = self.active_sessions[session_id]
        
        async with aiohttp.ClientSession() as http_session:
            status = await self.pipecat.get_session(http_session, session_data['bot_id'])
            return web.json_response(status or {'error': 'Status unavailable'})
    
    async def end_session(self, request):
        """End a session"""
        data = await request.json()
        session_id = data.get('session_id')
        
        if session_id not in self.active_sessions:
            return web.json_response({'error': 'Session not found'}, status=404)
        
        session_data = self.active_sessions[session_id]
        
        async with aiohttp.ClientSession() as http_session:
            success = await self.pipecat.end_session(http_session, session_data['bot_id'])
        
        if success:
            del self.active_sessions[session_id]
            print(f"👋 Session ended: {session_id}")
        
        return web.json_response({
            'message': 'Session ended successfully' if success else 'Failed to end session'
        })
    
    async def index(self, request):
        """Serve test client"""
        html = """
<!DOCTYPE html>
<html>
<head>
    <title>Spanish Tutor - Pipecat Cloud</title>
    <script src="https://unpkg.com/@daily-co/daily-js"></script>
    <style>
        body { 
            font-family: Arial, sans-serif; 
            max-width: 1000px; 
            margin: 50px auto; 
            padding: 20px; 
        }
        button { 
            padding: 15px 30px; 
            font-size: 18px; 
            margin: 10px; 
            cursor: pointer; 
            border-radius: 5px;
            border: none;
        }
        #startBtn { background: #4CAF50; color: white; }
        #endBtn { background: #f44336; color: white; }
        #status { 
            margin: 20px 0; 
            padding: 15px; 
            border-radius: 5px; 
            font-weight: bold;
        }
        .connected { background: #d4edda; color: #155724; }
        .disconnected { background: #f8d7da; color: #721c24; }
        .connecting { background: #fff3cd; color: #856404; }
        .info-box {
            background: #e8f4fd;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
            border-left: 4px solid #2196F3;
        }
        .success-box {
            background: #d4edda;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
            border-left: 4px solid #28a745;
        }
    </style>
</head>
<body>
    <h1>🎤 Spanish Tutor - Pipecat Cloud</h1>
    
    <div class="success-box">
        <strong>✅ Using Pipecat Cloud</strong><br>
        • No credit card required for free tier<br>
        • 10,000 minutes/month free<br>
        • Includes Daily.co WebRTC + AI bot infrastructure
    </div>
    
    <div class="info-box">
        <strong>🔧 Setup:</strong><br>
        1. Sign up at: <a href="https://pipecat.ai" target="_blank">pipecat.ai</a><br>
        2. Get your API key (no credit card needed!)<br>
        3. Add to .env: <code>PIPECAT_API_KEY=your_key</code><br>
        4. Restart bot and click "Start Session"
    </div>
    
    <div id="status" class="disconnected">Not connected</div>
    
    <button id="startBtn">Start Session</button>
    <button id="endBtn" disabled>End Session</button>
    
    <div id="roomInfo" style="display:none; margin: 20px 0; padding: 15px; background: #f0f0f0; border-radius: 5px;">
        <strong>Room URL:</strong><br>
        <a id="roomLink" href="#" target="_blank" style="word-break: break-all;"></a>
    </div>
    
    <script>
        let callFrame = null;
        let sessionId = null;
        
        const startBtn = document.getElementById('startBtn');
        const endBtn = document.getElementById('endBtn');
        const status = document.getElementById('status');
        const roomInfo = document.getElementById('roomInfo');
        const roomLink = document.getElementById('roomLink');
        
        async function startSession() {
            status.className = 'connecting';
            status.textContent = '🔄 Creating Pipecat session...';
            startBtn.disabled = true;
            
            try {
                const response = await fetch('/session', { method: 'POST' });
                const data = await response.json();
                
                if (data.error) {
                    throw new Error(data.message || data.error);
                }
                
                sessionId = data.session_id;
                const roomUrl = data.room_url;
                
                // Show room info
                roomLink.href = roomUrl;
                roomLink.textContent = roomUrl;
                roomInfo.style.display = 'block';
                
                status.textContent = '🔄 Joining room...';
                
                // Create Daily call frame
                callFrame = window.DailyIframe.createFrame(document.body, {
                    iframeStyle: {
                        position: 'fixed',
                        top: '50px',
                        right: '50px',
                        width: '400px',
                        height: '500px',
                        border: '2px solid #4CAF50',
                        borderRadius: '10px',
                        zIndex: 9999
                    }
                });
                
                callFrame.on('joined-meeting', () => {
                    status.className = 'connected';
                    status.textContent = '✅ Connected! Start speaking in Spanish...';
                    endBtn.disabled = false;
                });
                
                callFrame.on('left-meeting', () => {
                    endSession();
                });
                
                callFrame.on('error', (error) => {
                    console.error('Daily error:', error);
                    status.className = 'disconnected';
                    status.textContent = '❌ Connection error: ' + error.errorMsg;
                });
                
                await callFrame.join({ url: roomUrl });
                
            } catch (error) {
                console.error('Error:', error);
                status.className = 'disconnected';
                status.textContent = `❌ Error: ${error.message}`;
                startBtn.disabled = false;
                roomInfo.style.display = 'none';
            }
        }
        
        async function endSession() {
            if (callFrame) {
                await callFrame.leave();
                await callFrame.destroy();
                callFrame = null;
            }
            
            if (sessionId) {
                await fetch('/session/end', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ session_id: sessionId })
                });
                sessionId = null;
            }
            
            status.className = 'disconnected';
            status.textContent = 'Session ended';
            startBtn.disabled = false;
            endBtn.disabled = true;
            roomInfo.style.display = 'none';
        }
        
        startBtn.onclick = startSession;
        endBtn.onclick = endSession;
    </script>
</body>
</html>
        """
        return web.Response(text=html, content_type='text/html')


async def main():
    if not OPENAI_API_KEY:
        print("❌ Error: OPENAI_API_KEY not found in .env")
        return
    
    bot = SpanishTutorBot()
    
    app = web.Application()
    app.router.add_get('/', bot.index)
    app.router.add_post('/session', bot.create_session)
    app.router.add_get('/session/{session_id}', bot.get_session_status)
    app.router.add_post('/session/end', bot.end_session)
    
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, 'localhost', 8080)
    await site.start()
    
    print("=" * 70)
    print("🎤 Spanish Tutor Bot - Pipecat Cloud Edition")
    print("=" * 70)
    print()
    print("📍 Open: http://localhost:8080")
    print()
    
    if PIPECAT_API_KEY:
        print("✅ Pipecat Cloud API key detected")
    else:
        print("⚠️  Pipecat Cloud API key NOT found!")
        print("   Sign up: https://pipecat.ai (no credit card!)")
        print("   Add to .env: PIPECAT_API_KEY=your_key")
    
    print()
    print("💡 Pipecat Cloud includes Daily.co + bot infrastructure")
    print("🆓 10,000 free minutes/month (no credit card required)")
    print()
    print("Press Ctrl+C to stop")
    print("=" * 70)
    
    try:
        await asyncio.Event().wait()
    except KeyboardInterrupt:
        print("\n👋 Shutting down...")
    finally:
        await runner.cleanup()


if __name__ == '__main__':
    asyncio.run(main())
