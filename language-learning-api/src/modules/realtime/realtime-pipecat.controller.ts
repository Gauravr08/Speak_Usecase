import {
  Controller,
  Post,
  Delete,
  Get,
  Body,
  Param,
  UseGuards,
  Request,
  HttpCode,
  HttpStatus,
  NotFoundException,
  BadRequestException,
} from '@nestjs/common';
import {
  ApiTags,
  ApiOperation,
  ApiResponse,
  ApiBearerAuth,
  ApiParam,
  ApiBody,
} from '@nestjs/swagger';
import { PipecatService } from './pipecat.service';
import { JwtAuthGuard } from '../auth/guards/jwt-auth.guard';
import { SessionsService } from '../sessions/sessions.service';
import { LessonsService } from '../lessons/lessons.service';

/**
 * Realtime Voice Controller (Pipecat Integration)
 * 
 * Manages voice conversation sessions using Pipecat Cloud + Daily.co
 */
@ApiTags('Realtime Voice')
@ApiBearerAuth('JWT-auth')
@UseGuards(JwtAuthGuard)
@Controller('realtime')
export class RealtimeController {
  constructor(
    private readonly pipecatService: PipecatService,
    private readonly sessionsService: SessionsService,
    private readonly lessonsService: LessonsService,
  ) {}

  /**
   * Start a new voice conversation session
   */
  @Post('start')
  @HttpCode(HttpStatus.CREATED)
  @ApiOperation({
    summary: 'Start voice conversation',
    description: 'Start a new voice conversation session with AI tutor using Pipecat + Daily.co',
  })
  @ApiBody({
    schema: {
      type: 'object',
      required: ['lessonId'],
      properties: {
        lessonId: {
          type: 'string',
          description: 'Lesson ID to practice',
          example: '507f1f77bcf86cd799439011',
        },
        language: {
          type: 'string',
          description: 'Language to practice',
          example: 'es',
          enum: ['es', 'fr', 'de', 'it', 'pt', 'ja', 'ko', 'zh'],
        },
        level: {
          type: 'string',
          description: 'Difficulty level',
          example: 'intermediate',
          enum: ['beginner', 'intermediate', 'advanced'],
        },
      },
    },
  })
  @ApiResponse({
    status: 201,
    description: 'Voice session started successfully',
    schema: {
      type: 'object',
      properties: {
        sessionId: {
          type: 'string',
          description: 'Database session ID',
          example: '507f1f77bcf86cd799439013',
        },
        pipecatSessionId: {
          type: 'string',
          description: 'Pipecat session ID',
          example: 'pipecat-session-abc123',
        },
        roomUrl: {
          type: 'string',
          description: 'Daily.co room URL to join',
          example: 'https://pipecat.daily.co/room-xyz',
        },
        token: {
          type: 'string',
          description: 'Optional room access token',
          example: 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...',
        },
        lesson: {
          type: 'object',
          properties: {
            title: { type: 'string', example: 'Restaurant Conversation' },
            language: { type: 'string', example: 'Spanish' },
            level: { type: 'string', example: 'Intermediate' },
          },
        },
      },
    },
  })
  @ApiResponse({ status: 400, description: 'Invalid lesson ID or configuration' })
  @ApiResponse({ status: 401, description: 'Unauthorized' })
  @ApiResponse({ status: 404, description: 'Lesson not found' })
  async startSession(
    @Request() req,
    @Body() body: { lessonId: string; language?: string; level?: string },
  ) {
    const { lessonId, language, level } = body;

    // Validate lesson exists
    const lesson = await this.lessonsService.findOne(lessonId);
    if (!lesson) {
      throw new NotFoundException(`Lesson with ID ${lessonId} not found`);
    }

    try {
      // Start Pipecat voice session
      const pipecatSession = await this.pipecatService.startSession(
        lessonId,
        req.user.userId,
        {
          language: language || lesson.language,
          level: level || lesson.level,
          systemPrompt: typeof lesson.aiPrompt === 'string' 
            ? lesson.aiPrompt 
            : JSON.stringify(lesson.aiPrompt), // Convert object to string if needed
        },
      );

      // Create session record in database
      const session = await this.sessionsService.create({
        userId: req.user.userId,
        lessonId: lessonId,
        pipecatSessionId: pipecatSession.sessionId,
        dailyRoomUrl: pipecatSession.roomUrl,
        status: 'active',
      });

      return {
        sessionId: session._id.toString(),
        pipecatSessionId: pipecatSession.sessionId,
        roomUrl: pipecatSession.roomUrl,
        token: pipecatSession.token,
        lesson: {
          id: lesson._id.toString(),
          title: lesson.title,
          language: lesson.language,
          level: lesson.level,
          category: lesson.category,
        },
      };
    } catch (error) {
      throw new BadRequestException(
        `Failed to start voice session: ${error.message}`,
      );
    }
  }

  /**
   * Stop an active voice session
   */
  @Delete(':sessionId')
  @HttpCode(HttpStatus.OK)
  @ApiOperation({
    summary: 'Stop voice conversation',
    description: 'Stop an active voice conversation session and save transcript',
  })
  @ApiParam({
    name: 'sessionId',
    description: 'Database session ID',
    example: '507f1f77bcf86cd799439013',
  })
  @ApiResponse({
    status: 200,
    description: 'Session stopped successfully',
    schema: {
      type: 'object',
      properties: {
        message: { type: 'string', example: 'Session stopped successfully' },
        sessionId: { type: 'string', example: '507f1f77bcf86cd799439013' },
        duration: { type: 'number', example: 300, description: 'Duration in seconds' },
        messageCount: { type: 'number', example: 25 },
      },
    },
  })
  @ApiResponse({ status: 404, description: 'Session not found' })
  @ApiResponse({ status: 401, description: 'Unauthorized' })
  async stopSession(@Request() req, @Param('sessionId') sessionId: string) {
    // Get session from database
    const session = await this.sessionsService.findOne(sessionId, req.user.userId);
    if (!session) {
      throw new NotFoundException(`Session with ID ${sessionId} not found`);
    }

    try {
      // Stop Pipecat session
      if (session.pipecatSessionId) {
        await this.pipecatService.stopSession(session.pipecatSessionId);

        // Fetch transcript from Pipecat
        const transcript = await this.pipecatService.getSessionTranscript(
          session.pipecatSessionId,
        );

        // Update session with transcript and completion status
        await this.sessionsService.update(sessionId, {
          status: 'completed',
          endTime: new Date(),
          transcript: transcript.map((entry) => ({
            timestamp: entry.timestamp,
            speaker: entry.speaker,
            message: entry.text,
            language: entry.language,
          })),
        });
      }

      // Calculate stats
      const duration = session.endTime
        ? Math.floor(
            (session.endTime.getTime() - session.startTime.getTime()) / 1000,
          )
        : 0;

      return {
        message: 'Session stopped successfully',
        sessionId: session._id.toString(),
        duration,
        messageCount: session.transcript?.length || 0,
      };
    } catch (error) {
      throw new BadRequestException(
        `Failed to stop session: ${error.message}`,
      );
    }
  }

  /**
   * Get session status
   */
  @Get(':sessionId/status')
  @ApiOperation({
    summary: 'Get session status',
    description: 'Get current status of a voice conversation session',
  })
  @ApiParam({
    name: 'sessionId',
    description: 'Database session ID',
    example: '507f1f77bcf86cd799439013',
  })
  @ApiResponse({
    status: 200,
    description: 'Session status retrieved successfully',
    schema: {
      type: 'object',
      properties: {
        sessionId: { type: 'string', example: '507f1f77bcf86cd799439013' },
        status: {
          type: 'string',
          example: 'active',
          enum: ['active', 'completed', 'error'],
        },
        roomUrl: { type: 'string', example: 'https://pipecat.daily.co/room-xyz' },
        duration: { type: 'number', example: 120, description: 'Duration in seconds' },
        participantCount: { type: 'number', example: 2 },
        lesson: {
          type: 'object',
          properties: {
            title: { type: 'string', example: 'Restaurant Conversation' },
            language: { type: 'string', example: 'Spanish' },
          },
        },
      },
    },
  })
  @ApiResponse({ status: 404, description: 'Session not found' })
  @ApiResponse({ status: 401, description: 'Unauthorized' })
  async getSessionStatus(
    @Request() req,
    @Param('sessionId') sessionId: string,
  ) {
    // Get session from database
    const session = await this.sessionsService.findOne(sessionId, req.user.userId);
    if (!session) {
      throw new NotFoundException(`Session with ID ${sessionId} not found`);
    }

    // Get live status from Pipecat if session is active
    let pipecatStatus: { 
      status: 'active' | 'completed' | 'error'; 
      duration?: number; 
      participantCount?: number;
    } | null = null;
    
    if (session.pipecatSessionId && session.status === SessionStatus.IN_PROGRESS) {
      try {
        pipecatStatus = await this.pipecatService.getSessionStatus(
          session.pipecatSessionId,
        );
      } catch (error) {
        // Session might have ended, update local status
        await this.sessionsService.update(sessionId, {
          status: 'completed',
          endTime: new Date(),
        });
      }
    }

    // Calculate duration
    const endTime = session.endTime || new Date();
    const duration = Math.floor(
      (endTime.getTime() - session.startTime.getTime()) / 1000,
    );

    return {
      sessionId: session._id.toString(),
      status: pipecatStatus?.status || session.status,
      roomUrl: session.dailyRoomUrl,
      duration,
      participantCount: pipecatStatus?.participantCount || 1,
      lesson: session.lessonId && typeof session.lessonId === 'object' && '_id' in session.lessonId
        ? {
            id: (session.lessonId as any)._id?.toString(),
            title: (session.lessonId as any).title,
            language: (session.lessonId as any).language,
          }
        : null,
    };
  }

  /**
   * Get active sessions for user
   */
  @Get('active')
  @ApiOperation({
    summary: 'Get active sessions',
    description: 'Get all active voice sessions for the authenticated user',
  })
  @ApiResponse({
    status: 200,
    description: 'Active sessions retrieved successfully',
    schema: {
      type: 'object',
      properties: {
        sessions: {
          type: 'array',
          items: {
            type: 'object',
            properties: {
              sessionId: { type: 'string' },
              roomUrl: { type: 'string' },
              lessonTitle: { type: 'string' },
              startTime: { type: 'string', format: 'date-time' },
              duration: { type: 'number' },
            },
          },
        },
        count: { type: 'number', example: 2 },
      },
    },
  })
  @ApiResponse({ status: 401, description: 'Unauthorized' })
  async getActiveSessions(@Request() req) {
    const sessions = await this.sessionsService.findAllActive(req.user.userId);

    const activeSessions = sessions.map((session) => {
      const duration = Math.floor(
        (new Date().getTime() - session.startTime.getTime()) / 1000,
      );

      return {
        sessionId: session._id.toString(),
        pipecatSessionId: session.pipecatSessionId,
        roomUrl: session.dailyRoomUrl,
        lessonTitle: session.lessonId?.title || 'Unknown',
        lessonLanguage: session.lessonId?.language || 'Unknown',
        startTime: session.startTime,
        duration,
      };
    });

    return {
      sessions: activeSessions,
      count: activeSessions.length,
    };
  }
}
