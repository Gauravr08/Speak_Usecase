import { Prop, Schema, SchemaFactory } from '@nestjs/mongoose';
import { Document, Types } from 'mongoose';
import { ApiProperty } from '@nestjs/swagger';

export type SessionDocument = Session & Document;

export enum SessionStatus {
  IN_PROGRESS = 'in-progress',
  COMPLETED = 'completed',
  ABANDONED = 'abandoned',
}

export class PerformanceMetrics {
  @ApiProperty({
    description: 'Number of vocabulary words used',
    example: 25,
  })
  @Prop({ default: 0 })
  vocabularyUsed: number;

  @ApiProperty({
    description: 'Fluency score from 0-100',
    example: 85,
  })
  @Prop({ min: 0, max: 100 })
  fluencyScore?: number;

  @ApiProperty({
    description: 'Pronunciation accuracy from 0-100',
    example: 78,
  })
  @Prop({ min: 0, max: 100 })
  pronunciationScore?: number;

  @ApiProperty({
    description: 'Grammar accuracy from 0-100',
    example: 92,
  })
  @Prop({ min: 0, max: 100 })
  grammarScore?: number;

  @ApiProperty({
    description: 'Response time in milliseconds',
    example: 2500,
  })
  @Prop()
  averageResponseTime?: number;
}

export class TranscriptEntry {
  @ApiProperty({
    description: 'Speaker role (user or ai)',
    example: 'user',
  })
  @Prop({ required: true })
  speaker: string;

  @ApiProperty({
    description: 'Message text',
    example: 'Hello, how are you?',
  })
  @Prop({ required: true })
  text: string;

  @ApiProperty({
    description: 'Timestamp of message',
    example: '2026-01-30T14:30:00Z',
  })
  @Prop({ default: Date.now })
  timestamp: Date;

  @ApiProperty({
    description: 'Audio duration in seconds',
    example: 3.5,
  })
  @Prop()
  audioDuration?: number;
}

@Schema({ timestamps: true })
export class Session {
  @ApiProperty({
    description: 'User ID who owns this session',
    example: '507f1f77bcf86cd799439011',
  })
  @Prop({ type: Types.ObjectId, ref: 'User', required: true, index: true })
  userId: Types.ObjectId;

  @ApiProperty({
    description: 'Lesson ID for this session',
    example: '507f1f77bcf86cd799439012',
  })
  @Prop({ type: Types.ObjectId, ref: 'Lesson', required: true, index: true })
  lessonId: Types.ObjectId;

  @ApiProperty({
    description: 'Session start time',
    example: '2026-01-30T14:00:00Z',
  })
  @Prop({ required: true, default: Date.now })
  startTime: Date;

  @ApiProperty({
    description: 'Session end time',
    example: '2026-01-30T14:30:00Z',
  })
  @Prop()
  endTime?: Date;

  @ApiProperty({
    description: 'Session duration in minutes',
    example: 30,
  })
  @Prop({ default: 0 })
  durationMinutes: number;

  @ApiProperty({
    description: 'Session status',
    enum: SessionStatus,
    example: SessionStatus.IN_PROGRESS,
  })
  @Prop({
    type: String,
    enum: Object.values(SessionStatus),
    default: SessionStatus.IN_PROGRESS,
    index: true,
  })
  status: SessionStatus;

  @ApiProperty({
    description: 'Conversation transcript',
    type: [TranscriptEntry],
  })
  @Prop({ type: [TranscriptEntry], default: [] })
  transcript: TranscriptEntry[];

  @ApiProperty({
    description: 'User feedback or notes',
    example: 'Great session, learned a lot!',
  })
  @Prop()
  feedback?: string;

  @ApiProperty({
    description: 'Performance metrics',
    type: PerformanceMetrics,
  })
  @Prop({ type: PerformanceMetrics })
  performanceMetrics?: PerformanceMetrics;

  @ApiProperty({
    description: 'AI-generated summary',
    example: 'User practiced ordering food at a restaurant...',
  })
  @Prop()
  aiSummary?: string;

  @ApiProperty({
    description: 'Pipecat session ID for voice conversation',
    example: 'pipecat-session-abc123',
  })
  @Prop()
  pipecatSessionId?: string;

  @ApiProperty({
    description: 'Daily.co room URL for voice chat',
    example: 'https://pipecat.daily.co/room-xyz',
  })
  @Prop()
  dailyRoomUrl?: string;

  @ApiProperty({
    description: 'Daily.co room token for secure access',
    example: 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...',
  })
  @Prop()
  dailyRoomToken?: string;

  @ApiProperty({
    description: 'Session creation date',
    example: '2026-01-30T14:00:00Z',
  })
  createdAt?: Date;

  @ApiProperty({
    description: 'Session last update date',
    example: '2026-01-30T14:30:00Z',
  })
  updatedAt?: Date;
}

export const SessionSchema = SchemaFactory.createForClass(Session);

// Create compound indexes for efficient queries
SessionSchema.index({ userId: 1, createdAt: -1 });
SessionSchema.index({ userId: 1, status: 1 });
SessionSchema.index({ lessonId: 1, status: 1 });
