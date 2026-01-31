"""
Simple Voice Chat Bot - Direct OpenAI Integration
No Pipecat dependencies required!

This uses OpenAI's Realtime API directly with WebSockets.
Much simpler and works reliably on Windows.
"""

import os
import asyncio
import json
import base64
from aiohttp import web, ClientSession
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
OPENAI_WS_URL = 'wss://api.openai.com/v1/realtime'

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

class SpanishTutorBot:
    def __init__(self):
        self.sessions = {}
        
    async def create_session(self, request):
        """Create a new conversation session"""
        session_id = os.urandom(16).hex()
        
        return web.json_response({
            'session_id': session_id,
            'ws_url': f'ws://localhost:8080/ws/{session_id}',
            'instructions': 'Connect to the WebSocket URL with audio streaming'
        })
    
    async def websocket_handler(self, request):
        """Handle WebSocket connection for audio streaming"""
        session_id = request.match_info['session_id']
        ws = web.WebSocketResponse()
        await ws.prepare(request)
        
        print(f"✅ Client connected: {session_id}")
        
        # Connect to OpenAI Realtime API
        async with ClientSession() as session:
            headers = {
                'Authorization': f'Bearer {OPENAI_API_KEY}',
                'OpenAI-Beta': 'realtime=v1'
            }
            
            async with session.ws_connect(
                f'{OPENAI_WS_URL}?model=gpt-4o-realtime-preview-2024-12-17',
                headers=headers
            ) as openai_ws:
                
                # Configure session
                await openai_ws.send_json({
                    'type': 'session.update',
                    'session': {
                        'modalities': ['text', 'audio'],
                        'instructions': SYSTEM_PROMPT,
                        'voice': 'alloy',
                        'input_audio_format': 'pcm16',
                        'output_audio_format': 'pcm16',
                        'turn_detection': {
                            'type': 'server_vad',
                            'threshold': 0.5,
                            'prefix_padding_ms': 300,
                            'silence_duration_ms': 500
                        }
                    }
                })
                
                print(f"🤖 OpenAI session configured for {session_id}")
                
                # Relay messages between client and OpenAI
                async def client_to_openai():
                    async for msg in ws:
                        if msg.type == web.WSMsgType.TEXT:
                            data = json.loads(msg.data)
                            await openai_ws.send_json(data)
                        elif msg.type == web.WSMsgType.BINARY:
                            # Audio data
                            audio_base64 = base64.b64encode(msg.data).decode()
                            await openai_ws.send_json({
                                'type': 'input_audio_buffer.append',
                                'audio': audio_base64
                            })
                        elif msg.type == web.WSMsgType.ERROR:
                            print(f'❌ Client error: {ws.exception()}')
                            break
                
                async def openai_to_client():
                    async for msg in openai_ws:
                        if msg.type == web.WSMsgType.TEXT:
                            data = json.loads(msg.data)
                            await ws.send_json(data)
                        elif msg.type == web.WSMsgType.BINARY:
                            await ws.send_bytes(msg.data)
                        elif msg.type == web.WSMsgType.ERROR:
                            print(f'❌ OpenAI error: {openai_ws.exception()}')
                            break
                
                # Run both directions concurrently
                await asyncio.gather(
                    client_to_openai(),
                    openai_to_client()
                )
        
        print(f"👋 Client disconnected: {session_id}")
        return ws
    
    async def index(self, request):
        """Serve test client"""
        html = """
<!DOCTYPE html>
<html>
<head>
    <title>Spanish Tutor - Voice Chat</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }
        button { padding: 15px 30px; font-size: 18px; margin: 10px; cursor: pointer; }
        #status { margin: 20px 0; padding: 15px; border-radius: 5px; }
        .connected { background: #d4edda; color: #155724; }
        .disconnected { background: #f8d7da; color: #721c24; }
        .connecting { background: #fff3cd; color: #856404; }
        #transcript { border: 1px solid #ddd; padding: 15px; height: 300px; overflow-y: auto; }
        .message { margin: 10px 0; padding: 8px; border-radius: 5px; }
        .user { background: #e3f2fd; }
        .bot { background: #f3e5f5; }
    </style>
</head>
<body>
    <h1>🎤 Spanish Tutor - Voice Chat</h1>
    <div id="status" class="disconnected">Not connected</div>
    
    <button id="startBtn">Start Conversation</button>
    <button id="stopBtn" disabled>Stop</button>
    
    <h2>Transcript</h2>
    <div id="transcript"></div>
    
    <script>
        let ws = null;
        let audioContext = null;
        let mediaStream = null;
        let processor = null;
        
        const startBtn = document.getElementById('startBtn');
        const stopBtn = document.getElementById('stopBtn');
        const status = document.getElementById('status');
        const transcript = document.getElementById('transcript');
        
        async function startConversation() {
            status.className = 'connecting';
            status.textContent = 'Connecting...';
            
            // Create session
            const response = await fetch('/session', { method: 'POST' });
            const session = await response.json();
            
            // Connect WebSocket
            ws = new WebSocket(session.ws_url);
            
            ws.onopen = async () => {
                status.className = 'connected';
                status.textContent = '✅ Connected - Start speaking in Spanish!';
                startBtn.disabled = true;
                stopBtn.disabled = false;
                
                // Start audio capture
                await startAudioCapture();
            };
            
            ws.onmessage = (event) => {
                const data = JSON.parse(event.data);
                
                if (data.type === 'conversation.item.created') {
                    const role = data.item.role;
                    const content = data.item.content?.[0]?.transcript || '';
                    if (content) {
                        addToTranscript(role, content);
                    }
                }
                
                if (data.type === 'response.audio.delta') {
                    // Play audio response
                    playAudio(data.delta);
                }
            };
            
            ws.onerror = (error) => {
                console.error('WebSocket error:', error);
                status.className = 'disconnected';
                status.textContent = '❌ Connection error';
            };
            
            ws.onclose = () => {
                stopConversation();
            };
        }
        
        async function startAudioCapture() {
            audioContext = new AudioContext({ sampleRate: 24000 });
            mediaStream = await navigator.mediaDevices.getUserMedia({ audio: true });
            
            const source = audioContext.createMediaStreamSource(mediaStream);
            processor = audioContext.createScriptProcessor(4096, 1, 1);
            
            processor.onaudioprocess = (e) => {
                if (ws && ws.readyState === WebSocket.OPEN) {
                    const inputData = e.inputBuffer.getChannelData(0);
                    const pcm16 = floatTo16BitPCM(inputData);
                    ws.send(pcm16);
                }
            };
            
            source.connect(processor);
            processor.connect(audioContext.destination);
        }
        
        function floatTo16BitPCM(float32Array) {
            const buffer = new ArrayBuffer(float32Array.length * 2);
            const view = new DataView(buffer);
            for (let i = 0; i < float32Array.length; i++) {
                let s = Math.max(-1, Math.min(1, float32Array[i]));
                view.setInt16(i * 2, s < 0 ? s * 0x8000 : s * 0x7FFF, true);
            }
            return buffer;
        }
        
        function playAudio(base64Audio) {
            const binaryString = atob(base64Audio);
            const bytes = new Uint8Array(binaryString.length);
            for (let i = 0; i < binaryString.length; i++) {
                bytes[i] = binaryString.charCodeAt(i);
            }
            
            audioContext.decodeAudioData(bytes.buffer, (buffer) => {
                const source = audioContext.createBufferSource();
                source.buffer = buffer;
                source.connect(audioContext.destination);
                source.start();
            });
        }
        
        function stopConversation() {
            if (processor) {
                processor.disconnect();
                processor = null;
            }
            if (mediaStream) {
                mediaStream.getTracks().forEach(track => track.stop());
                mediaStream = null;
            }
            if (audioContext) {
                audioContext.close();
                audioContext = null;
            }
            if (ws) {
                ws.close();
                ws = null;
            }
            
            status.className = 'disconnected';
            status.textContent = 'Disconnected';
            startBtn.disabled = false;
            stopBtn.disabled = true;
        }
        
        function addToTranscript(role, text) {
            const div = document.createElement('div');
            div.className = `message ${role}`;
            div.innerHTML = `<strong>${role}:</strong> ${text}`;
            transcript.appendChild(div);
            transcript.scrollTop = transcript.scrollHeight;
        }
        
        startBtn.onclick = startConversation;
        stopBtn.onclick = stopConversation;
    </script>
</body>
</html>
        """
        return web.Response(text=html, content_type='text/html')

async def main():
    bot = SpanishTutorBot()
    
    app = web.Application()
    app.router.add_get('/', bot.index)
    app.router.add_post('/session', bot.create_session)
    app.router.add_get('/ws/{session_id}', bot.websocket_handler)
    
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, 'localhost', 8080)
    await site.start()
    
    print("🎤 Spanish Tutor Bot running!")
    print("📍 Open: http://localhost:8080")
    print("🗣️ Click 'Start Conversation' and speak in Spanish!")
    print("")
    print("Press Ctrl+C to stop")
    
    try:
        await asyncio.Event().wait()
    except KeyboardInterrupt:
        print("\n👋 Shutting down...")
    finally:
        await runner.cleanup()

if __name__ == '__main__':
    if not OPENAI_API_KEY:
        print("❌ Error: OPENAI_API_KEY not found in .env file")
        print("Please add your OpenAI API key to .env")
        exit(1)
    
    asyncio.run(main())
