import {
  Controller,
  Get,
  Post,
  Patch,
  Delete,
  Body,
  Param,
  Query,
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
  ApiQuery,
} from '@nestjs/swagger';
import { SessionsService } from './sessions.service';
import { StartSessionDto } from './dto/start-session.dto';
import { UpdateSessionDto } from './dto/update-session.dto';
import { CompleteSessionDto } from './dto/complete-session.dto';
import { JwtAuthGuard } from '../auth/guards/jwt-auth.guard';
import { Session, SessionStatus } from './schemas/session.schema';

@ApiTags('Sessions')
@ApiBearerAuth('JWT-auth')
@UseGuards(JwtAuthGuard)
@Controller('sessions')
export class SessionsController {
  constructor(private readonly sessionsService: SessionsService) {}

  @Post('start')
  @ApiOperation({
    summary: 'Start a new lesson session',
    description:
      'Creates a new session for a lesson. Users can only have one active session at a time.',
  })
  @ApiResponse({
    status: 201,
    description: 'Session started successfully',
    type: Session,
  })
  @ApiResponse({
    status: 400,
    description: 'User already has an active session',
  })
  @ApiResponse({ status: 401, description: 'Unauthorized' })
  async startSession(
    @Request() req,
    @Body() startSessionDto: StartSessionDto,
  ) {
    return this.sessionsService.startSession(req.user.userId, startSessionDto);
  }

  @Get()
  @ApiOperation({
    summary: 'Get user sessions',
    description: 'Retrieve all sessions for the authenticated user with optional filters',
  })
  @ApiQuery({
    name: 'status',
    required: false,
    enum: SessionStatus,
    description: 'Filter by session status',
  })
  @ApiQuery({
    name: 'lessonId',
    required: false,
    description: 'Filter by lesson ID',
  })
  @ApiResponse({
    status: 200,
    description: 'Sessions retrieved successfully',
    type: [Session],
  })
  @ApiResponse({ status: 401, description: 'Unauthorized' })
  async getUserSessions(
    @Request() req,
    @Query('status') status?: SessionStatus,
    @Query('lessonId') lessonId?: string,
  ) {
    return this.sessionsService.findUserSessions(
      req.user.userId,
      status,
      lessonId,
    );
  }

  @Get('statistics')
  @ApiOperation({
    summary: 'Get user session statistics',
    description:
      'Retrieve statistics including total sessions, completed sessions, and total minutes',
  })
  @ApiResponse({
    status: 200,
    description: 'Statistics retrieved successfully',
    schema: {
      type: 'object',
      properties: {
        totalSessions: { type: 'number', example: 10 },
        completedSessions: { type: 'number', example: 8 },
        totalMinutes: { type: 'number', example: 240 },
        averageSessionMinutes: { type: 'number', example: 30 },
        inProgressSessions: { type: 'number', example: 1 },
      },
    },
  })
  @ApiResponse({ status: 401, description: 'Unauthorized' })
  async getUserStatistics(@Request() req) {
    return this.sessionsService.getUserStatistics(req.user.userId);
  }

  @Get(':id')
  @ApiOperation({
    summary: 'Get session by ID',
    description: 'Retrieve a specific session with full details including transcript',
  })
  @ApiParam({ name: 'id', description: 'Session ID' })
  @ApiResponse({
    status: 200,
    description: 'Session retrieved successfully',
    type: Session,
  })
  @ApiResponse({ status: 404, description: 'Session not found' })
  @ApiResponse({
    status: 403,
    description: 'You do not have access to this session',
  })
  @ApiResponse({ status: 401, description: 'Unauthorized' })
  async getSession(@Request() req, @Param('id') id: string) {
    return this.sessionsService.findOne(id, req.user.userId);
  }

  @Patch(':id')
  @ApiOperation({
    summary: 'Update a session',
    description:
      'Update session details, add transcript entries, or update performance metrics',
  })
  @ApiParam({ name: 'id', description: 'Session ID' })
  @ApiResponse({
    status: 200,
    description: 'Session updated successfully',
    type: Session,
  })
  @ApiResponse({ status: 404, description: 'Session not found' })
  @ApiResponse({
    status: 400,
    description: 'Cannot update a session that is not in progress',
  })
  @ApiResponse({ status: 401, description: 'Unauthorized' })
  async updateSession(
    @Request() req,
    @Param('id') id: string,
    @Body() updateSessionDto: UpdateSessionDto,
  ) {
    return this.sessionsService.updateSession(
      id,
      req.user.userId,
      updateSessionDto,
    );
  }

  @Post(':id/complete')
  @HttpCode(HttpStatus.OK)
  @ApiOperation({
    summary: 'Complete a session',
    description:
      'Mark a session as completed, calculate duration, and optionally add feedback and metrics',
  })
  @ApiParam({ name: 'id', description: 'Session ID' })
  @ApiResponse({
    status: 200,
    description: 'Session completed successfully',
    type: Session,
  })
  @ApiResponse({ status: 404, description: 'Session not found' })
  @ApiResponse({ status: 400, description: 'Session is not in progress' })
  @ApiResponse({ status: 401, description: 'Unauthorized' })
  async completeSession(
    @Request() req,
    @Param('id') id: string,
    @Body() completeSessionDto: CompleteSessionDto,
  ) {
    return this.sessionsService.completeSession(
      id,
      req.user.userId,
      completeSessionDto,
    );
  }

  @Post(':id/abandon')
  @HttpCode(HttpStatus.OK)
  @ApiOperation({
    summary: 'Abandon a session',
    description: 'Mark a session as abandoned when user quits without completing',
  })
  @ApiParam({ name: 'id', description: 'Session ID' })
  @ApiResponse({
    status: 200,
    description: 'Session abandoned successfully',
    type: Session,
  })
  @ApiResponse({ status: 404, description: 'Session not found' })
  @ApiResponse({ status: 400, description: 'Session is not in progress' })
  @ApiResponse({ status: 401, description: 'Unauthorized' })
  async abandonSession(@Request() req, @Param('id') id: string) {
    return this.sessionsService.abandonSession(id, req.user.userId);
  }

  @Post(':id/transcript')
  @HttpCode(HttpStatus.OK)
  @ApiOperation({
    summary: 'Add transcript entry',
    description: 'Add a single transcript entry to an active session',
  })
  @ApiParam({ name: 'id', description: 'Session ID' })
  @ApiResponse({
    status: 200,
    description: 'Transcript entry added successfully',
    type: Session,
  })
  @ApiResponse({ status: 404, description: 'Session not found' })
  @ApiResponse({
    status: 400,
    description: 'Cannot add transcript to a session that is not in progress',
  })
  @ApiResponse({ status: 401, description: 'Unauthorized' })
  async addTranscriptEntry(
    @Request() req,
    @Param('id') id: string,
    @Body()
    body: {
      speaker: string;
      text: string;
      audioDuration?: number;
    },
  ) {
    return this.sessionsService.addTranscriptEntry(
      id,
      req.user.userId,
      body.speaker,
      body.text,
      body.audioDuration,
    );
  }

  @Delete(':id')
  @HttpCode(HttpStatus.NO_CONTENT)
  @ApiOperation({
    summary: 'Delete a session',
    description: 'Delete a session permanently',
  })
  @ApiParam({ name: 'id', description: 'Session ID' })
  @ApiResponse({ status: 204, description: 'Session deleted successfully' })
  @ApiResponse({ status: 404, description: 'Session not found' })
  @ApiResponse({ status: 401, description: 'Unauthorized' })
  async deleteSession(@Request() req, @Param('id') id: string) {
    await this.sessionsService.deleteSession(id, req.user.userId);
  }
}
