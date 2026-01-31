import {
  WebSocketGateway,
  WebSocketServer,
  SubscribeMessage,
  OnGatewayConnection,
  OnGatewayDisconnect,
  MessageBody,
  ConnectedSocket,
} from '@nestjs/websockets';
import { Server, Socket } from 'socket.io';
import { UseGuards, Logger } from '@nestjs/common';
import { RealtimeService } from './realtime.service';
import { JwtAuthGuard } from '../auth/guards/jwt-auth.guard';

@WebSocketGateway({
  namespace: '/realtime',
  cors: {
    origin: process.env.FRONTEND_URL || 'http://localhost:3001',
    credentials: true,
  },
})
export class RealtimeGateway
  implements OnGatewayConnection, OnGatewayDisconnect
{
  @WebSocketServer()
  server: Server;

  private readonly logger = new Logger(RealtimeGateway.name);

  constructor(private readonly realtimeService: RealtimeService) {}

  async handleConnection(client: Socket) {
    this.logger.log(`Client connected: ${client.id}`);
    
    // Authenticate user from socket handshake
    try {
      const token = client.handshake.auth.token || client.handshake.headers.authorization?.split(' ')[1];
      
      if (!token) {
        this.logger.warn(`Client ${client.id} disconnected: No token provided`);
        client.disconnect();
        return;
      }

      // Store client info
      client.data.userId = await this.realtimeService.validateToken(token);
      this.logger.log(`Client ${client.id} authenticated as user ${client.data.userId}`);
    } catch (error) {
      this.logger.error(`Authentication failed for client ${client.id}: ${error.message}`);
      client.emit('error', { message: 'Authentication failed' });
      client.disconnect();
    }
  }

  handleDisconnect(client: Socket) {
    this.logger.log(`Client disconnected: ${client.id}`);
    
    // Cleanup any active sessions
    if (client.data.sessionId) {
      this.realtimeService.endConversation(client.data.sessionId);
    }
  }

  @SubscribeMessage('start-conversation')
  async handleStartConversation(
    @ConnectedSocket() client: Socket,
    @MessageBody() data: { sessionId: string; lessonId: string },
  ) {
    try {
      this.logger.log(`Starting conversation for session ${data.sessionId}`);
      
      const userId = client.data.userId;
      client.data.sessionId = data.sessionId;

      // Initialize OpenAI connection
      const config = await this.realtimeService.startConversation(
        userId,
        data.sessionId,
        data.lessonId,
      );

      client.emit('conversation-started', {
        sessionId: data.sessionId,
        config,
      });

      // Set up OpenAI event listeners
      this.realtimeService.setupEventHandlers(client, data.sessionId);

    } catch (error) {
      this.logger.error(`Error starting conversation: ${error.message}`);
      client.emit('error', {
        message: 'Failed to start conversation',
        error: error.message,
      });
    }
  }

  @SubscribeMessage('send-audio')
  async handleSendAudio(
    @ConnectedSocket() client: Socket,
    @MessageBody() data: { audio: string; sessionId: string },
  ) {
    try {
      const sessionId = client.data.sessionId || data.sessionId;
      
      if (!sessionId) {
        throw new Error('No active session');
      }

      // Forward audio to OpenAI
      await this.realtimeService.sendAudio(sessionId, data.audio);

    } catch (error) {
      this.logger.error(`Error sending audio: ${error.message}`);
      client.emit('error', {
        message: 'Failed to send audio',
        error: error.message,
      });
    }
  }

  @SubscribeMessage('send-text')
  async handleSendText(
    @ConnectedSocket() client: Socket,
    @MessageBody() data: { text: string; sessionId: string },
  ) {
    try {
      const sessionId = client.data.sessionId || data.sessionId;
      
      if (!sessionId) {
        throw new Error('No active session');
      }

      // Send text to OpenAI
      await this.realtimeService.sendText(sessionId, data.text);

    } catch (error) {
      this.logger.error(`Error sending text: ${error.message}`);
      client.emit('error', {
        message: 'Failed to send text',
        error: error.message,
      });
    }
  }

  @SubscribeMessage('interrupt-response')
  async handleInterruptResponse(
    @ConnectedSocket() client: Socket,
    @MessageBody() data: { sessionId: string },
  ) {
    try {
      const sessionId = client.data.sessionId || data.sessionId;
      
      if (!sessionId) {
        throw new Error('No active session');
      }

      // Interrupt current AI response
      await this.realtimeService.interrupt(sessionId);

    } catch (error) {
      this.logger.error(`Error interrupting: ${error.message}`);
      client.emit('error', {
        message: 'Failed to interrupt response',
        error: error.message,
      });
    }
  }

  @SubscribeMessage('end-conversation')
  async handleEndConversation(
    @ConnectedSocket() client: Socket,
    @MessageBody() data: { sessionId: string },
  ) {
    try {
      const sessionId = client.data.sessionId || data.sessionId;
      
      if (!sessionId) {
        throw new Error('No active session');
      }

      this.logger.log(`Ending conversation for session ${sessionId}`);

      // End OpenAI connection and get session summary
      const summary = await this.realtimeService.endConversation(sessionId);

      client.emit('conversation-ended', {
        sessionId,
        summary,
      });

      client.data.sessionId = null;

    } catch (error) {
      this.logger.error(`Error ending conversation: ${error.message}`);
      client.emit('error', {
        message: 'Failed to end conversation',
        error: error.message,
      });
    }
  }

  @SubscribeMessage('update-session-config')
  async handleUpdateConfig(
    @ConnectedSocket() client: Socket,
    @MessageBody() data: { sessionId: string; config: any },
  ) {
    try {
      const sessionId = client.data.sessionId || data.sessionId;
      
      if (!sessionId) {
        throw new Error('No active session');
      }

      // Update session configuration (e.g., voice, temperature)
      await this.realtimeService.updateSessionConfig(sessionId, data.config);

      client.emit('config-updated', {
        sessionId,
        config: data.config,
      });

    } catch (error) {
      this.logger.error(`Error updating config: ${error.message}`);
      client.emit('error', {
        message: 'Failed to update configuration',
        error: error.message,
      });
    }
  }
}
