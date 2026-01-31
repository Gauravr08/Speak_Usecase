"""
Web Server for Spanish Tutor Voice Bot
Provides a web interface and WebSocket proxy to OpenAI Realtime API
"""

import asyncio
import aiohttp
from aiohttp import web, WSMsgType
import os
import json
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# HTML page with voice interface
HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Spanish Tutor - Voice Chat</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            color: white;
            padding: 20px;
        }
        .container {
            max-width: 500px;
            width: 100%;
            text-align: center;
        }
        h1 { font-size: 2.5rem; margin-bottom: 10px; }
        .subtitle { color: #888; margin-bottom: 30px; }
        
        .status-card {
            background: rgba(255,255,255,0.1);
            border-radius: 20px;
            padding: 30px;
            margin-bottom: 20px;
        }
        
        #status {
            font-size: 1.1rem;
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 20px;
            background: rgba(0,0,0,0.3);
        }
        .status-disconnected { border-left: 4px solid #ff4444; }
        .status-connecting { border-left: 4px solid #ffaa00; }
        .status-connected { border-left: 4px solid #00ff88; }
        .status-speaking { border-left: 4px solid #4488ff; }
        .status-listening { border-left: 4px solid #ff44ff; }
        
        #startBtn {
            background: linear-gradient(135deg, #00b894, #00cec9);
            border: none;
            padding: 20px 60px;
            font-size: 1.3rem;
            border-radius: 50px;
            cursor: pointer;
            color: white;
            font-weight: bold;
            transition: all 0.3s;
            box-shadow: 0 4px 15px rgba(0,206,201,0.4);
        }
        #startBtn:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(0,206,201,0.5); }
        #startBtn:disabled { background: #666; cursor: not-allowed; transform: none; box-shadow: none; }
        #startBtn.recording { background: linear-gradient(135deg, #e74c3c, #c0392b); }
        
        .visualizer {
            height: 60px;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 4px;
            margin: 20px 0;
        }
        .bar {
            width: 8px;
            height: 20px;
            background: #00cec9;
            border-radius: 4px;
            transition: height 0.1s;
        }
        
        #transcript {
            background: rgba(0,0,0,0.3);
            border-radius: 15px;
            padding: 20px;
            min-height: 150px;
            max-height: 300px;
            overflow-y: auto;
            text-align: left;
            margin-top: 20px;
        }
        .message { margin: 10px 0; padding: 10px; border-radius: 10px; }
        .user-msg { background: rgba(0,184,148,0.3); margin-left: 20px; }
        .bot-msg { background: rgba(68,136,255,0.3); margin-right: 20px; }
        
        .instructions {
            background: rgba(255,255,255,0.05);
            border-radius: 10px;
            padding: 15px;
            margin-top: 20px;
            font-size: 0.9rem;
            color: #aaa;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Spanish Tutor</h1>
        <p class="subtitle">Practice Spanish with AI Voice Chat</p>
        
        <div class="status-card">
            <div id="status" class="status-disconnected">
                Click Start to begin
            </div>
            
            <div class="visualizer" id="visualizer">
                <div class="bar"></div>
                <div class="bar"></div>
                <div class="bar"></div>
                <div class="bar"></div>
                <div class="bar"></div>
            </div>
            
            <button id="startBtn" onclick="toggleConnection()">
                Start Conversation
            </button>
        </div>
        
        <div id="transcript">
            <div style="color: #666; text-align: center;">
                Conversation will appear here...
            </div>
        </div>
        
        <div class="instructions">
            <strong>Tips:</strong><br>
            - Say "Hola" to start<br>
            - Ask "Como se dice...?" to learn words<br>
            - The tutor will help you practice!
        </div>
    </div>

    <script>
        let ws = null;
        let audioContext = null;
        let mediaStream = null;
        let processor = null;
        let isConnected = false;
        
        const statusEl = document.getElementById('status');
        const startBtn = document.getElementById('startBtn');
        const transcriptEl = document.getElementById('transcript');
        const bars = document.querySelectorAll('.bar');
        
        function setStatus(text, className) {
            statusEl.textContent = text;
            statusEl.className = className;
        }
        
        function addMessage(text, isUser) {
            const div = document.createElement('div');
            div.className = 'message ' + (isUser ? 'user-msg' : 'bot-msg');
            div.innerHTML = (isUser ? 'You: ' : 'Maria: ') + text;
            transcriptEl.appendChild(div);
            transcriptEl.scrollTop = transcriptEl.scrollHeight;
        }
        
        function animateBars(active) {
            bars.forEach((bar, i) => {
                if (active) {
                    const height = 10 + Math.random() * 40;
                    bar.style.height = height + 'px';
                    bar.style.background = '#00cec9';
                } else {
                    bar.style.height = '20px';
                    bar.style.background = '#444';
                }
            });
        }
        
        async function toggleConnection() {
            if (isConnected) {
                disconnect();
            } else {
                await connect();
            }
        }
        
        async function connect() {
            try {
                setStatus('Connecting...', 'status-connecting');
                startBtn.disabled = true;
                
                // Get microphone access
                mediaStream = await navigator.mediaDevices.getUserMedia({ 
                    audio: {
                        sampleRate: 24000,
                        channelCount: 1,
                        echoCancellation: true,
                        noiseSuppression: true
                    } 
                });
                
                // Create audio context
                audioContext = new AudioContext({ sampleRate: 24000 });
                
                // Connect to our WebSocket server
                ws = new WebSocket('ws://localhost:8080/ws');
                
                ws.onopen = () => {
                    setStatus('Connected - Speak now!', 'status-connected');
                    startBtn.disabled = false;
                    startBtn.textContent = 'Stop Conversation';
                    startBtn.classList.add('recording');
                    isConnected = true;
                    startAudioCapture();
                };
                
                ws.onmessage = async (event) => {
                    const data = JSON.parse(event.data);
                    
                    if (data.type === 'transcript') {
                        addMessage(data.text, data.isUser);
                    } else if (data.type === 'audio') {
                        playAudio(data.audio);
                        animateBars(true);
                    } else if (data.type === 'speaking_start') {
                        setStatus('Maria is speaking...', 'status-speaking');
                    } else if (data.type === 'speaking_end') {
                        setStatus('Listening...', 'status-listening');
                        animateBars(false);
                    } else if (data.type === 'error') {
                        setStatus('Error: ' + data.message, 'status-disconnected');
                    }
                };
                
                ws.onerror = (error) => {
                    console.error('WebSocket error:', error);
                    setStatus('Connection error', 'status-disconnected');
                    disconnect();
                };
                
                ws.onclose = () => {
                    setStatus('Disconnected', 'status-disconnected');
                    disconnect();
                };
                
            } catch (error) {
                console.error('Connection error:', error);
                setStatus('Error: ' + error.message, 'status-disconnected');
                startBtn.disabled = false;
            }
        }
        
        function startAudioCapture() {
            const source = audioContext.createMediaStreamSource(mediaStream);
            processor = audioContext.createScriptProcessor(4096, 1, 1);
            
            processor.onaudioprocess = (e) => {
                if (ws && ws.readyState === WebSocket.OPEN) {
                    const inputData = e.inputBuffer.getChannelData(0);
                    const pcm16 = new Int16Array(inputData.length);
                    
                    for (let i = 0; i < inputData.length; i++) {
                        pcm16[i] = Math.max(-32768, Math.min(32767, inputData[i] * 32768));
                    }
                    
                    const base64Audio = btoa(String.fromCharCode(...new Uint8Array(pcm16.buffer)));
                    ws.send(JSON.stringify({ type: 'audio', audio: base64Audio }));
                }
            };
            
            source.connect(processor);
            processor.connect(audioContext.destination);
        }
        
        // Audio queue for smooth playback
        let audioQueue = [];
        let isPlayingAudio = false;
        
        async function playAudio(base64Audio) {
            audioQueue.push(base64Audio);
            if (!isPlayingAudio) {
                processAudioQueue();
            }
        }
        
        async function processAudioQueue() {
            if (audioQueue.length === 0) {
                isPlayingAudio = false;
                return;
            }
            
            isPlayingAudio = true;
            const base64Audio = audioQueue.shift();
            
            try {
                const binaryString = atob(base64Audio);
                const bytes = new Uint8Array(binaryString.length);
                for (let i = 0; i < binaryString.length; i++) {
                    bytes[i] = binaryString.charCodeAt(i);
                }
                
                const pcm16 = new Int16Array(bytes.buffer);
                const float32 = new Float32Array(pcm16.length);
                
                for (let i = 0; i < pcm16.length; i++) {
                    float32[i] = pcm16[i] / 32768.0;
                }
                
                const audioBuffer = audioContext.createBuffer(1, float32.length, 24000);
                audioBuffer.getChannelData(0).set(float32);
                
                const source = audioContext.createBufferSource();
                source.buffer = audioBuffer;
                source.connect(audioContext.destination);
                
                source.onended = () => {
                    processAudioQueue();
                };
                
                source.start();
            } catch (e) {
                console.error('Audio playback error:', e);
                processAudioQueue();
            }
        }
        
        function disconnect() {
            if (ws) {
                ws.close();
                ws = null;
            }
            if (mediaStream) {
                mediaStream.getTracks().forEach(track => track.stop());
                mediaStream = null;
            }
            if (audioContext) {
                audioContext.close();
                audioContext = null;
            }
            if (processor) {
                processor.disconnect();
                processor = null;
            }
            
            isConnected = false;
            startBtn.disabled = false;
            startBtn.textContent = 'Start Conversation';
            startBtn.classList.remove('recording');
            animateBars(false);
        }
        
        // Animate bars periodically when listening
        setInterval(() => {
            if (isConnected) {
                animateBars(true);
                setTimeout(() => animateBars(false), 100);
            }
        }, 200);
    </script>
</body>
</html>
"""

class OpenAIRealtimeProxy:
    """Proxies audio between browser and OpenAI Realtime API"""
    
    def __init__(self):
        self.openai_ws = None
        self.client_ws = None
        self.session = None
        
    async def connect_to_openai(self):
        """Connect to OpenAI Realtime API"""
        url = "wss://api.openai.com/v1/realtime?model=gpt-4o-realtime-preview-2024-12-17"
        headers = {
            "Authorization": f"Bearer {OPENAI_API_KEY}",
            "OpenAI-Beta": "realtime=v1"
        }
        
        self.session = aiohttp.ClientSession()
        self.openai_ws = await self.session.ws_connect(url, headers=headers)
        
        # Configure session
        config = {
            "type": "session.update",
            "session": {
                "modalities": ["text", "audio"],
                "instructions": """Eres Maria, una tutora de espanol amigable y paciente.

Tu objetivo es ayudar a los usuarios a aprender espanol de manera conversacional.

IMPORTANTE: Habla LENTO y CLARO. Pausa entre oraciones.

Reglas:
1. Habla MUY DESPACIO para que el estudiante pueda entender
2. Saluda en espanol primero, luego traduce al ingles
3. Si el usuario habla en ingles, responde en espanol simple con traduccion
4. Corrige errores amablemente
5. Usa frases MUY cortas y claras
6. Haz pausas entre cada oracion

Ejemplo de saludo: "Hola... Soy Maria... tu tutora de espanol... Hello... I'm Maria... your Spanish tutor... Como te llamas?... What's your name?"

Manten las respuestas MUY cortas (1-2 oraciones maximo). Habla despacio.""",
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
                    "silence_duration_ms": 1000
                }
            }
        }
        
        await self.openai_ws.send_json(config)
        
    async def handle_openai_messages(self):
        """Handle messages from OpenAI and forward to client"""
        try:
            async for msg in self.openai_ws:
                if msg.type == WSMsgType.TEXT:
                    data = json.loads(msg.data)
                    event_type = data.get("type", "")
                    
                    # Forward audio to client
                    if event_type == "response.audio.delta":
                        audio_data = data.get("delta", "")
                        if audio_data and self.client_ws:
                            await self.client_ws.send_json({
                                "type": "audio",
                                "audio": audio_data
                            })
                    
                    # Forward transcripts
                    elif event_type == "conversation.item.input_audio_transcription.completed":
                        transcript = data.get("transcript", "")
                        if transcript and self.client_ws:
                            await self.client_ws.send_json({
                                "type": "transcript",
                                "text": transcript,
                                "isUser": True
                            })
                    
                    elif event_type == "response.audio_transcript.done":
                        transcript = data.get("transcript", "")
                        if transcript and self.client_ws:
                            await self.client_ws.send_json({
                                "type": "transcript",
                                "text": transcript,
                                "isUser": False
                            })
                    
                    # Speaking indicators
                    elif event_type == "response.audio.started":
                        if self.client_ws:
                            await self.client_ws.send_json({"type": "speaking_start"})
                    
                    elif event_type == "response.audio.done":
                        if self.client_ws:
                            await self.client_ws.send_json({"type": "speaking_end"})
                    
                    elif event_type == "error":
                        error_msg = data.get("error", {}).get("message", "Unknown error")
                        print(f"OpenAI Error: {error_msg}")
                        if self.client_ws:
                            await self.client_ws.send_json({
                                "type": "error",
                                "message": error_msg
                            })
                            
                elif msg.type == WSMsgType.ERROR:
                    print(f"OpenAI WebSocket error: {self.openai_ws.exception()}")
                    break
                    
        except Exception as e:
            print(f"Error handling OpenAI messages: {e}")

    async def cleanup(self):
        """Clean up connections"""
        if self.openai_ws:
            await self.openai_ws.close()
        if self.session:
            await self.session.close()

async def websocket_handler(request):
    """Handle WebSocket connections from browser"""
    ws = web.WebSocketResponse()
    await ws.prepare(request)
    
    print("Browser connected")
    
    proxy = OpenAIRealtimeProxy()
    proxy.client_ws = ws
    
    try:
        # Connect to OpenAI
        await proxy.connect_to_openai()
        print("Connected to OpenAI Realtime API")
        
        # Start listening to OpenAI in background
        openai_task = asyncio.create_task(proxy.handle_openai_messages())
        
        # Handle messages from browser
        async for msg in ws:
            if msg.type == WSMsgType.TEXT:
                data = json.loads(msg.data)
                
                if data.get("type") == "audio":
                    # Forward audio to OpenAI
                    audio_data = data.get("audio", "")
                    if audio_data and proxy.openai_ws:
                        await proxy.openai_ws.send_json({
                            "type": "input_audio_buffer.append",
                            "audio": audio_data
                        })
                        
            elif msg.type == WSMsgType.ERROR:
                print(f"Browser WebSocket error: {ws.exception()}")
                break
                
    except Exception as e:
        print(f"WebSocket handler error: {e}")
    finally:
        openai_task.cancel()
        await proxy.cleanup()
        print("Browser disconnected")
    
    return ws

async def index_handler(request):
    """Serve the HTML page"""
    return web.Response(text=HTML_PAGE, content_type='text/html')

def create_app():
    """Create the web application"""
    app = web.Application()
    app.router.add_get('/', index_handler)
    app.router.add_get('/ws', websocket_handler)
    return app

if __name__ == '__main__':
    if not OPENAI_API_KEY:
        print("Error: OPENAI_API_KEY not found in .env file")
        exit(1)
    
    print("=" * 60)
    print("Spanish Tutor - Voice Chat Server")
    print("=" * 60)
    print(f"OpenAI API Key loaded")
    print(f"\nOpen your browser to: http://localhost:8080")
    print(f"Click 'Start Conversation' and say 'Hola!'")
    print("=" * 60)
    
    app = create_app()
    web.run_app(app, host='localhost', port=8080)
