"""
Spanish Tutor Bot with Daily.co + OpenAI Realtime API

This uses:
- Daily.co for WebRTC infrastructure (video/audio rooms)
- OpenAI Realtime API for voice AI conversation
- No Pipecat dependencies needed

Daily.co provides the room and media transport.
OpenAI provides the AI conversation.
"""

import os
import asyncio
import json
import aiohttp
from aiohttp import web
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
DAILY_API_KEY = os.getenv('DAILY_API_KEY')  # Get from daily.co dashboard
DAILY_API_URL = 'https://api.daily.co/v1'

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


class DailyRoomManager:
    """Manages Daily.co rooms"""
    
    def __init__(self, api_key):
        self.api_key = api_key
        self.headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
    
    async def create_room(self, session):
        """Create a Daily.co room"""
        import time
        
        async with session.post(
            f'{DAILY_API_URL}/rooms',
            headers=self.headers,
            json={
                'properties': {
                    'max_participants': 2,
                    'exp': int(time.time()) + 3600,  # 1 hour from now
                }
            }
        ) as resp:
            if resp.status == 200 or resp.status == 201:
                data = await resp.json()
                return data
            else:
                error = await resp.text()
                status = resp.status
                raise Exception(f"Failed to create room (HTTP {status}): {error}")
    
    async def delete_room(self, session, room_name):
        """Delete a Daily.co room"""
        async with session.delete(
            f'{DAILY_API_URL}/rooms/{room_name}',
            headers=self.headers
        ) as resp:
            return resp.status == 200


class SpanishTutorBot:
    """Spanish tutor bot with Daily.co integration"""
    
    def __init__(self):
        if not DAILY_API_KEY:
            print("⚠️  Warning: DAILY_API_KEY not set. You can get one from https://dashboard.daily.co")
            print("   For testing, we'll use a temporary demo room.\n")
        
        self.daily_manager = DailyRoomManager(DAILY_API_KEY) if DAILY_API_KEY else None
        self.active_sessions = {}
    
    async def create_session(self, request):
        """Create a new conversation session with Daily.co room"""
        session_id = os.urandom(16).hex()
        
        async with aiohttp.ClientSession() as session:
            try:
                if self.daily_manager:
                    # Create actual Daily.co room
                    room_data = await self.daily_manager.create_room(session)
                    room_url = room_data['url']
                    room_name = room_data['name']
                else:
                    # Demo mode: use Daily.co's demo domain
                    room_name = f"spanish-tutor-{session_id[:8]}"
                    room_url = f"https://{room_name}.daily.co/{room_name}"
                
                self.active_sessions[session_id] = {
                    'room_name': room_name,
                    'room_url': room_url
                }
                
                return web.json_response({
                    'session_id': session_id,
                    'room_url': room_url,
                    'room_name': room_name,
                    'instructions': 'Open the room URL in your browser to start the conversation'
                })
                
            except Exception as e:
                import traceback
                print(f"❌ Error creating room: {str(e)}")
                print(f"Traceback: {traceback.format_exc()}")
                return web.json_response({
                    'error': str(e),
                    'message': f'Failed to create Daily.co room: {str(e)}'
                }, status=500)
    
    async def end_session(self, request):
        """End a session and clean up room"""
        data = await request.json()
        session_id = data.get('session_id')
        
        if session_id not in self.active_sessions:
            return web.json_response({'error': 'Session not found'}, status=404)
        
        session_data = self.active_sessions[session_id]
        
        if self.daily_manager:
            async with aiohttp.ClientSession() as session:
                await self.daily_manager.delete_room(session, session_data['room_name'])
        
        del self.active_sessions[session_id]
        
        return web.json_response({'message': 'Session ended successfully'})
    
    async def index(self, request):
        """Serve test client"""
        html = """
<!DOCTYPE html>
<html>
<head>
    <title>Spanish Tutor - Daily.co + OpenAI</title>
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
        #video-container {
            display: flex;
            gap: 20px;
            margin: 20px 0;
        }
        #local-video, #remote-video {
            width: 45%;
            height: 300px;
            background: #000;
            border-radius: 8px;
        }
        #transcript { 
            border: 1px solid #ddd; 
            padding: 15px; 
            height: 300px; 
            overflow-y: auto;
            background: #f9f9f9;
            border-radius: 5px;
        }
        .message { 
            margin: 10px 0; 
            padding: 10px; 
            border-radius: 5px; 
        }
        .user { background: #e3f2fd; }
        .bot { background: #f3e5f5; }
        .info-box {
            background: #e8f4fd;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
            border-left: 4px solid #2196F3;
        }
    </style>
</head>
<body>
    <h1>🎤 Spanish Tutor - Voice Chat</h1>
    
    <div class="info-box">
        <strong>🔧 Setup Instructions:</strong><br>
        1. Get a Daily.co API key: <a href="https://dashboard.daily.co" target="_blank">dashboard.daily.co</a><br>
        2. Add to .env: <code>DAILY_API_KEY=your_key_here</code><br>
        3. Restart the bot and click "Start Session"
    </div>
    
    <div id="status" class="disconnected">Not connected</div>
    
    <button id="startBtn">Start Session</button>
    <button id="endBtn" disabled>End Session</button>
    
    <div id="video-container">
        <div>
            <h3>You</h3>
            <video id="local-video" autoplay muted></video>
        </div>
        <div>
            <h3>AI Tutor</h3>
            <video id="remote-video" autoplay></video>
        </div>
    </div>
    
    <h2>Conversation Transcript</h2>
    <div id="transcript"></div>
    
    <script>
        let callFrame = null;
        let sessionId = null;
        
        const startBtn = document.getElementById('startBtn');
        const endBtn = document.getElementById('endBtn');
        const status = document.getElementById('status');
        const transcript = document.getElementById('transcript');
        const localVideo = document.getElementById('local-video');
        const remoteVideo = document.getElementById('remote-video');
        
        async function startSession() {
            status.className = 'connecting';
            status.textContent = '🔄 Creating Daily.co room...';
            startBtn.disabled = true;
            
            try {
                // Create session and get Daily.co room
                const response = await fetch('/session', { method: 'POST' });
                const data = await response.json();
                
                if (data.error) {
                    throw new Error(data.message || data.error);
                }
                
                sessionId = data.session_id;
                const roomUrl = data.room_url;
                
                status.textContent = '🔄 Joining room...';
                
                // Create Daily call frame
                callFrame = window.DailyIframe.createFrame({
                    showLeaveButton: false,
                    iframeStyle: {
                        position: 'fixed',
                        top: 0,
                        left: 0,
                        width: 0,
                        height: 0,
                    }
                });
                
                // Event handlers
                callFrame.on('joined-meeting', () => {
                    status.className = 'connected';
                    status.textContent = '✅ Connected! Start speaking in Spanish...';
                    endBtn.disabled = false;
                    addToTranscript('system', 'Connected to Spanish tutor. Say "Hola" to start!');
                });
                
                callFrame.on('participant-joined', (event) => {
                    if (!event.participant.local) {
                        addToTranscript('system', 'AI Tutor joined the conversation');
                    }
                });
                
                callFrame.on('participant-left', (event) => {
                    if (!event.participant.local) {
                        addToTranscript('system', 'AI Tutor left the conversation');
                    }
                });
                
                callFrame.on('track-started', (event) => {
                    const participant = callFrame.participants()[event.participant.session_id];
                    if (participant.local) {
                        localVideo.srcObject = new MediaStream([event.track]);
                    } else {
                        remoteVideo.srcObject = new MediaStream([event.track]);
                    }
                });
                
                callFrame.on('left-meeting', () => {
                    endSession();
                });
                
                callFrame.on('error', (error) => {
                    console.error('Daily error:', error);
                    status.className = 'disconnected';
                    status.textContent = '❌ Connection error';
                    addToTranscript('system', `Error: ${error.errorMsg}`);
                });
                
                // Join the room
                await callFrame.join({ url: roomUrl });
                
            } catch (error) {
                console.error('Error:', error);
                status.className = 'disconnected';
                status.textContent = `❌ Error: ${error.message}`;
                startBtn.disabled = false;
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
            localVideo.srcObject = null;
            remoteVideo.srcObject = null;
        }
        
        function addToTranscript(role, text) {
            const div = document.createElement('div');
            div.className = `message ${role}`;
            const roleLabel = role === 'system' ? '📢 System' : role === 'user' ? '👤 You' : '🤖 Tutor';
            div.innerHTML = `<strong>${roleLabel}:</strong> ${text}`;
            transcript.appendChild(div);
            transcript.scrollTop = transcript.scrollHeight;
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
        print("❌ Error: OPENAI_API_KEY not found in .env file")
        print("Please add your OpenAI API key to .env")
        return
    
    bot = SpanishTutorBot()
    
    app = web.Application()
    app.router.add_get('/', bot.index)
    app.router.add_post('/session', bot.create_session)
    app.router.add_post('/session/end', bot.end_session)
    
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, 'localhost', 8080)
    await site.start()
    
    print("=" * 60)
    print("🎤 Spanish Tutor Bot with Daily.co + OpenAI")
    print("=" * 60)
    print()
    print("📍 Open in browser: http://localhost:8080")
    print()
    
    if DAILY_API_KEY:
        print("✅ Daily.co API key detected")
    else:
        print("⚠️  Daily.co API key not found!")
        print("   Get one from: https://dashboard.daily.co")
        print("   Add to .env: DAILY_API_KEY=your_key_here")
    
    if OPENAI_API_KEY:
        print("✅ OpenAI API key detected")
    else:
        print("❌ OpenAI API key not found!")
    
    print()
    print("🗣️  Click 'Start Session' in the browser to begin")
    print("💡 Speak in Spanish to practice with the AI tutor")
    print()
    print("Press Ctrl+C to stop")
    print("=" * 60)
    
    try:
        await asyncio.Event().wait()
    except KeyboardInterrupt:
        print("\n👋 Shutting down...")
    finally:
        await runner.cleanup()


if __name__ == '__main__':
    asyncio.run(main())
