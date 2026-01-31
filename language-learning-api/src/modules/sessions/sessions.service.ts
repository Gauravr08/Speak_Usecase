import {
  Injectable,
  NotFoundException,
  BadRequestException,
  ForbiddenException,
} from '@nestjs/common';
import { InjectModel } from '@nestjs/mongoose';
import { Model, Types } from 'mongoose';
import {
  Session,
  SessionDocument,
  SessionStatus,
} from './schemas/session.schema';
import { StartSessionDto } from './dto/start-session.dto';
import { UpdateSessionDto } from './dto/update-session.dto';
import { CompleteSessionDto } from './dto/complete-session.dto';

@Injectable()
export class SessionsService {
  constructor(
    @InjectModel(Session.name) private sessionModel: Model<SessionDocument>,
  ) {}

  /**
   * Start a new session for a lesson
   */
  async startSession(
    userId: string,
    startSessionDto: StartSessionDto,
  ): Promise<SessionDocument> {
    const { lessonId } = startSessionDto;

    // Check if user already has an active session
    const activeSession = await this.sessionModel.findOne({
      userId: new Types.ObjectId(userId),
      status: SessionStatus.IN_PROGRESS,
    });

    if (activeSession) {
      throw new BadRequestException(
        'You already have an active session. Please complete it before starting a new one.',
      );
    }

    // Create new session
    const session = new this.sessionModel({
      userId: new Types.ObjectId(userId),
      lessonId: new Types.ObjectId(lessonId),
      startTime: new Date(),
      status: SessionStatus.IN_PROGRESS,
    });

    return session.save();
  }

  /**
   * Get all sessions for a user with filters
   */
  async findUserSessions(
    userId: string,
    status?: SessionStatus,
    lessonId?: string,
  ): Promise<SessionDocument[]> {
    const filter: any = { userId: new Types.ObjectId(userId) };

    if (status) {
      filter.status = status;
    }

    if (lessonId) {
      filter.lessonId = new Types.ObjectId(lessonId);
    }

    return this.sessionModel
      .find(filter)
      .populate('lessonId', 'title description level language')
      .sort({ createdAt: -1 })
      .exec();
  }

  /**
   * Get a single session by ID
   */
  async findOne(sessionId: string, userId: string): Promise<SessionDocument> {
    const session = await this.sessionModel
      .findById(sessionId)
      .populate('lessonId', 'title description level language')
      .exec();

    if (!session) {
      throw new NotFoundException('Session not found');
    }

    // Verify the session belongs to the user
    if (session.userId.toString() !== userId) {
      throw new ForbiddenException('You do not have access to this session');
    }

    return session;
  }

  /**
   * Update a session (add transcript, update metrics, etc.)
   */
  async updateSession(
    sessionId: string,
    userId: string,
    updateSessionDto: UpdateSessionDto,
  ): Promise<SessionDocument> {
    const session = await this.findOne(sessionId, userId);

    // If session is already completed or abandoned, don't allow updates
    if (
      session.status !== SessionStatus.IN_PROGRESS &&
      updateSessionDto.status !== SessionStatus.COMPLETED
    ) {
      throw new BadRequestException(
        'Cannot update a session that is not in progress',
      );
    }

    // If adding transcript entries, append to existing transcript
    if (updateSessionDto.transcript && updateSessionDto.transcript.length > 0) {
      const newEntries = updateSessionDto.transcript.map((entry) => ({
        ...entry,
        timestamp: new Date(),
      }));
      session.transcript.push(...newEntries);
    }

    // Update other fields
    if (updateSessionDto.status) {
      session.status = updateSessionDto.status;

      // If completing or abandoning, set end time and calculate duration
      if (
        updateSessionDto.status === SessionStatus.COMPLETED ||
        updateSessionDto.status === SessionStatus.ABANDONED
      ) {
        session.endTime = new Date();
        session.durationMinutes = Math.round(
          (session.endTime.getTime() - session.startTime.getTime()) / 60000,
        );
      }
    }

    if (updateSessionDto.feedback !== undefined) {
      session.feedback = updateSessionDto.feedback;
    }

    if (updateSessionDto.performanceMetrics) {
      session.performanceMetrics = {
        ...(session.performanceMetrics || {}),
        ...updateSessionDto.performanceMetrics,
      } as any;
    }

    if (updateSessionDto.aiSummary) {
      session.aiSummary = updateSessionDto.aiSummary;
    }

    return session.save();
  }

  /**
   * Complete a session
   */
  async completeSession(
    sessionId: string,
    userId: string,
    completeSessionDto: CompleteSessionDto,
  ): Promise<SessionDocument> {
    const session = await this.findOne(sessionId, userId);

    if (session.status !== SessionStatus.IN_PROGRESS) {
      throw new BadRequestException('Session is not in progress');
    }

    // Set end time and calculate duration
    session.endTime = new Date();
    session.durationMinutes = Math.round(
      (session.endTime.getTime() - session.startTime.getTime()) / 60000,
    );
    session.status = SessionStatus.COMPLETED;

    // Update optional fields
    if (completeSessionDto.feedback) {
      session.feedback = completeSessionDto.feedback;
    }

    if (completeSessionDto.performanceMetrics) {
      session.performanceMetrics = {
        ...(session.performanceMetrics || {}),
        ...completeSessionDto.performanceMetrics,
      } as any;
    }

    if (completeSessionDto.aiSummary) {
      session.aiSummary = completeSessionDto.aiSummary;
    }

    return session.save();
  }

  /**
   * Abandon a session (user quit without completing)
   */
  async abandonSession(
    sessionId: string,
    userId: string,
  ): Promise<SessionDocument> {
    const session = await this.findOne(sessionId, userId);

    if (session.status !== SessionStatus.IN_PROGRESS) {
      throw new BadRequestException('Session is not in progress');
    }

    session.endTime = new Date();
    session.durationMinutes = Math.round(
      (session.endTime.getTime() - session.startTime.getTime()) / 60000,
    );
    session.status = SessionStatus.ABANDONED;

    return session.save();
  }

  /**
   * Add transcript entry to an active session
   */
  async addTranscriptEntry(
    sessionId: string,
    userId: string,
    speaker: string,
    text: string,
    audioDuration?: number,
  ): Promise<SessionDocument> {
    const session = await this.findOne(sessionId, userId);

    if (session.status !== SessionStatus.IN_PROGRESS) {
      throw new BadRequestException(
        'Cannot add transcript to a session that is not in progress',
      );
    }

    session.transcript.push({
      speaker,
      text,
      timestamp: new Date(),
      audioDuration,
    });

    return session.save();
  }

  /**
   * Get session statistics for a user
   */
  async getUserStatistics(userId: string): Promise<{
    totalSessions: number;
    completedSessions: number;
    totalMinutes: number;
    averageSessionMinutes: number;
    inProgressSessions: number;
  }> {
    const sessions = await this.sessionModel
      .find({ userId: new Types.ObjectId(userId) })
      .exec();

    const completedSessions = sessions.filter(
      (s) => s.status === SessionStatus.COMPLETED,
    );
    const inProgressSessions = sessions.filter(
      (s) => s.status === SessionStatus.IN_PROGRESS,
    );
    const totalMinutes = completedSessions.reduce(
      (sum, s) => sum + s.durationMinutes,
      0,
    );

    return {
      totalSessions: sessions.length,
      completedSessions: completedSessions.length,
      totalMinutes,
      averageSessionMinutes:
        completedSessions.length > 0
          ? Math.round(totalMinutes / completedSessions.length)
          : 0,
      inProgressSessions: inProgressSessions.length,
    };
  }

  /**
   * Delete a session (admin or user cleanup)
   */
  async deleteSession(sessionId: string, userId: string): Promise<void> {
    const session = await this.findOne(sessionId, userId);
    await this.sessionModel.findByIdAndDelete(sessionId).exec();
  }

  /**
   * Create a new session (for Pipecat integration)
   */
  async create(data: {
    userId: string;
    lessonId: string;
    pipecatSessionId?: string;
    dailyRoomUrl?: string;
    status?: SessionStatus;
  }): Promise<SessionDocument> {
    const session = new this.sessionModel({
      userId: new Types.ObjectId(data.userId),
      lessonId: new Types.ObjectId(data.lessonId),
      pipecatSessionId: data.pipecatSessionId,
      dailyRoomUrl: data.dailyRoomUrl,
      startTime: new Date(),
      status: data.status || SessionStatus.IN_PROGRESS,
    });

    return session.save();
  }

  /**
   * Update session by ID (for Pipecat integration)
   */
  async update(
    sessionId: string,
    updates: Partial<Session>,
  ): Promise<SessionDocument> {
    const session = await this.sessionModel.findById(sessionId).exec();
    
    if (!session) {
      throw new NotFoundException('Session not found');
    }

    Object.assign(session, updates);
    return session.save();
  }

  /**
   * Find all active sessions for a user
   */
  async findAllActive(userId: string): Promise<SessionDocument[]> {
    return this.sessionModel
      .find({
        userId: new Types.ObjectId(userId),
        status: SessionStatus.IN_PROGRESS,
      })
      .populate('lessonId')
      .sort({ startTime: -1 })
      .exec();
  }
}
