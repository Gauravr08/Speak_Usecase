import {
  Controller,
  Post,
  Get,
  Body,
  Param,
  UseGuards,
  Request,
  HttpCode,
  HttpStatus,
} from '@nestjs/common';
import {
  ApiTags,
  ApiOperation,
  ApiResponse,
  ApiBearerAuth,
  ApiParam,
} from '@nestjs/swagger';
import { RealtimeService } from './realtime.service';
import { JwtAuthGuard } from '../auth/guards/jwt-auth.guard';
import { EvaluateConversationDto } from './dto/evaluate-conversation.dto';

@ApiTags('Realtime')
@ApiBearerAuth('JWT-auth')
@UseGuards(JwtAuthGuard)
@Controller('realtime')
export class RealtimeController {
  constructor(private readonly realtimeService: RealtimeService) {}

  @Get('active-sessions')
  @ApiOperation({
    summary: 'Get active realtime sessions',
    description: 'Get list of active realtime conversation sessions for the user',
  })
  @ApiResponse({
    status: 200,
    description: 'Active sessions retrieved successfully',
    schema: {
      type: 'object',
      properties: {
        sessions: {
          type: 'array',
          items: { type: 'string' },
          example: ['507f1f77bcf86cd799439013'],
        },
      },
    },
  })
  @ApiResponse({ status: 401, description: 'Unauthorized' })
  async getActiveSessions(@Request() req) {
    const sessions = this.realtimeService.getUserActiveSessions(req.user.userId);
    return { sessions };
  }

  @Get('session/:sessionId/status')
  @ApiOperation({
    summary: 'Get realtime session status',
    description: 'Get current status of a realtime conversation session',
  })
  @ApiParam({ name: 'sessionId', description: 'Session ID' })
  @ApiResponse({
    status: 200,
    description: 'Session status retrieved successfully',
    schema: {
      type: 'object',
      properties: {
        isActive: { type: 'boolean', example: true },
        messageCount: { type: 'number', example: 15 },
        duration: { type: 'string', example: '5 minutes' },
      },
    },
  })
  @ApiResponse({ status: 404, description: 'Session not found' })
  @ApiResponse({ status: 401, description: 'Unauthorized' })
  async getSessionStatus(
    @Request() req,
    @Param('sessionId') sessionId: string,
  ) {
    const session = this.realtimeService.getActiveSession(sessionId);

    if (!session) {
      return { isActive: false };
    }

    if (session.userId !== req.user.userId) {
      return { isActive: false, error: 'Unauthorized' };
    }

    const durationMs = new Date().getTime() - session.startTime.getTime();
    const durationMinutes = Math.round(durationMs / 60000);

    return {
      isActive: true,
      messageCount: session.transcript.length,
      duration: `${durationMinutes} minute${durationMinutes !== 1 ? 's' : ''}`,
      startTime: session.startTime,
    };
  }

  @Post('evaluate')
  @HttpCode(HttpStatus.OK)
  @ApiOperation({
    summary: 'Evaluate conversation performance',
    description:
      'Use AI to evaluate user performance in a conversation session',
  })
  @ApiResponse({
    status: 200,
    description: 'Evaluation completed successfully',
    schema: {
      type: 'object',
      properties: {
        fluencyScore: { type: 'number', example: 85 },
        pronunciationScore: { type: 'number', example: 78 },
        grammarScore: { type: 'number', example: 92 },
        vocabularyUsed: { type: 'number', example: 25 },
        feedback: {
          type: 'string',
          example: 'Great job! Your pronunciation has improved...',
        },
        suggestions: {
          type: 'array',
          items: { type: 'string' },
          example: ['Practice word: "restaurant"', 'Review past tense'],
        },
      },
    },
  })
  @ApiResponse({ status: 401, description: 'Unauthorized' })
  async evaluateConversation(
    @Request() req,
    @Body() evaluateDto: EvaluateConversationDto,
  ) {
    // This would use OpenAI to analyze the transcript and provide feedback
    // For now, return a placeholder structure
    return {
      fluencyScore: 85,
      pronunciationScore: 78,
      grammarScore: 92,
      vocabularyUsed: 25,
      feedback:
        'Great conversation! You used appropriate vocabulary and maintained good flow. Focus on pronunciation of complex words.',
      suggestions: [
        'Practice pronouncing words with "th" sound',
        'Review present perfect tense',
        'Expand vocabulary around food and dining',
      ],
      strengths: [
        'Good sentence structure',
        'Appropriate use of common phrases',
        'Natural conversational flow',
      ],
      areasForImprovement: [
        'Pronunciation of certain consonants',
        'Using more varied vocabulary',
        'Speaking with more confidence',
      ],
    };
  }
}
