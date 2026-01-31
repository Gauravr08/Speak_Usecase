import { Injectable, Logger } from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import { JwtService } from '@nestjs/jwt';
import { InjectModel } from '@nestjs/mongoose';
import { Model, Types } from 'mongoose';
import OpenAI from 'openai';
import { Socket } from 'socket.io';
import { Session, SessionDocument } from '../sessions/schemas/session.schema';
import { Lesson, LessonDocument } from '../lessons/schemas/lesson.schema';

interface ActiveSession {
  userId: string;
  sessionId: string;
  lessonId: string;
  openaiClient: OpenAI;
  socket: Socket | null;
  transcript: Array<{ speaker: string; text: string; timestamp: Date }>;
  startTime: Date;
}

@Injectable()
export class RealtimeService {
  private readonly logger = new Logger(RealtimeService.name);
  private activeSessions: Map<string, ActiveSession> = new Map();
  private openaiApiKey: string;
  private openaiModel: string;
  private openaiVoice: string;

  constructor(
    private configService: ConfigService,
    private jwtService: JwtService,
    @InjectModel(Session.name) private sessionModel: Model<SessionDocument>,
    @InjectModel(Lesson.name) private lessonModel: Model<LessonDocument>,
  ) {
    this.openaiApiKey = this.configService.get<string>('openai.apiKey') || '';
    this.openaiModel = this.configService.get<string>('openai.model') || 'gpt-4o-mini-realtime-preview-2024-12-17';
    this.openaiVoice = this.configService.get<string>('openai.voice') || 'alloy';
  }

  /**
   * Validate JWT token and extract userId
   */
  async validateToken(token: string): Promise<string> {
    try {
      const payload = await this.jwtService.verifyAsync(token, {
        secret: this.configService.get<string>('jwt.accessSecret'),
      });
      return payload.userId;
    } catch (error) {
      throw new Error('Invalid token');
    }
  }

  /**
   * Start a conversation session with OpenAI
   */
  async startConversation(
    userId: string,
    sessionId: string,
    lessonId: string,
  ): Promise<any> {
    try {
      // Verify session exists and belongs to user
      const session = await this.sessionModel
        .findOne({
          _id: new Types.ObjectId(sessionId),
          userId: new Types.ObjectId(userId),
        })
        .exec();

      if (!session) {
        throw new Error('Session not found');
      }

      // Get lesson details for AI context
      const lesson = await this.lessonModel
        .findById(new Types.ObjectId(lessonId))
        .exec();

      if (!lesson) {
        throw new Error('Lesson not found');
      }

      // Initialize OpenAI client
      const openaiClient = new OpenAI({
        apiKey: this.openaiApiKey,
      });

      // Store active session
      const activeSession: ActiveSession = {
        userId,
        sessionId,
        lessonId,
        openaiClient,
        socket: null, // Will be set in setupEventHandlers
        transcript: [],
        startTime: new Date(),
      };

      this.activeSessions.set(sessionId, activeSession);

      this.logger.log(
        `Conversation started for session ${sessionId}, lesson: ${lesson.title}`,
      );

      // Build AI system prompt from lesson
      const systemPrompt = this.buildSystemPrompt(lesson);

      return {
        model: this.openaiModel,
        voice: this.openaiVoice,
        systemPrompt,
        lessonTitle: lesson.title,
        lessonDescription: lesson.description,
        vocabulary: lesson.vocabulary || [],
        topics: lesson.topics || [],
      };
    } catch (error) {
      this.logger.error(`Error starting conversation: ${error.message}`);
      throw error;
    }
  }

  /**
   * Build system prompt from lesson configuration
   */
  private buildSystemPrompt(lesson: LessonDocument): string {
    const basePrompt = lesson.aiPrompt?.systemMessage || 
      `You are a helpful language teacher for ${lesson.language} at ${lesson.level} level.`;

    const scenario = lesson.aiPrompt?.scenario || '';
    const goals = lesson.aiPrompt?.goals || [];
    const vocabulary = lesson.vocabulary || [];
    const topics = lesson.topics || [];

    let prompt = basePrompt;

    if (scenario) {
      prompt += `\n\nScenario: ${scenario}`;
    }

    if (goals.length > 0) {
      prompt += `\n\nLearning goals:\n${goals.map((g) => `- ${g}`).join('\n')}`;
    }

    if (topics.length > 0) {
      prompt += `\n\nTopics to cover:\n${topics.map((t) => `- ${t}`).join('\n')}`;
    }

    if (vocabulary.length > 0) {
      prompt += `\n\nKey vocabulary to use:\n${vocabulary.map((v) => `- ${v}`).join('\n')}`;
    }

    prompt += `\n\nInstructions:
- Speak clearly and at an appropriate pace for ${lesson.level} level learners
- Encourage the student to practice speaking
- Provide gentle corrections when needed
- Use the vocabulary and topics from this lesson
- Keep the conversation natural and engaging
- Ask follow-up questions to encourage more practice`;

    return prompt;
  }

  /**
   * Setup event handlers for OpenAI streaming
   */
  async setupEventHandlers(socket: Socket, sessionId: string) {
    const activeSession = this.activeSessions.get(sessionId);
    if (!activeSession) {
      throw new Error('Session not found');
    }

    activeSession.socket = socket;

    // In a real implementation, you would set up WebSocket connection to OpenAI
    // and forward events between client and OpenAI
    // For now, we'll prepare the structure
    
    this.logger.log(`Event handlers setup for session ${sessionId}`);
  }

  /**
   * Send audio data to OpenAI
   */
  async sendAudio(sessionId: string, audioData: string) {
    const activeSession = this.activeSessions.get(sessionId);
    if (!activeSession) {
      throw new Error('Session not found');
    }

    // In production, you would:
    // 1. Decode base64 audio
    // 2. Send to OpenAI Realtime API via WebSocket
    // 3. Handle streaming response
    
    this.logger.debug(`Audio received for session ${sessionId}`);
  }

  /**
   * Send text message to OpenAI
   */
  async sendText(sessionId: string, text: string) {
    const activeSession = this.activeSessions.get(sessionId);
    if (!activeSession) {
      throw new Error('Session not found');
    }

    // Add user message to transcript
    activeSession.transcript.push({
      speaker: 'user',
      text,
      timestamp: new Date(),
    });

    // Send text to OpenAI (in production, this would be via WebSocket)
    try {
      const response = await activeSession.openaiClient.chat.completions.create({
        model: 'gpt-4o-mini',
        messages: [
          {
            role: 'system',
            content: await this.getSystemPrompt(sessionId),
          },
          ...activeSession.transcript.map((t) => ({
            role: t.speaker === 'user' ? 'user' as const : 'assistant' as const,
            content: t.text,
          })),
        ],
        temperature: 0.7,
        max_tokens: 150,
      });

      const aiResponse = response.choices[0]?.message?.content || '';

      // Add AI response to transcript
      activeSession.transcript.push({
        speaker: 'ai',
        text: aiResponse,
        timestamp: new Date(),
      });

      // Send response to client
      if (activeSession.socket) {
        activeSession.socket.emit('ai-response', {
          text: aiResponse,
          timestamp: new Date(),
        });
      }

      // Save transcript to database
      await this.saveTranscript(sessionId, activeSession.transcript.slice(-2));

      return aiResponse;
    } catch (error) {
      this.logger.error(`Error sending text: ${error.message}`);
      throw error;
    }
  }

  /**
   * Get system prompt for active session
   */
  private async getSystemPrompt(sessionId: string): Promise<string> {
    const activeSession = this.activeSessions.get(sessionId);
    if (!activeSession) {
      throw new Error('Session not found');
    }

    const lesson = await this.lessonModel
      .findById(new Types.ObjectId(activeSession.lessonId))
      .exec();

    if (!lesson) {
      throw new Error('Lesson not found');
    }

    return this.buildSystemPrompt(lesson);
  }

  /**
   * Interrupt current AI response
   */
  async interrupt(sessionId: string) {
    const activeSession = this.activeSessions.get(sessionId);
    if (!activeSession) {
      throw new Error('Session not found');
    }

    // In production, send interrupt command to OpenAI
    this.logger.log(`Interrupting response for session ${sessionId}`);
  }

  /**
   * End conversation and cleanup
   */
  async endConversation(sessionId: string) {
    const activeSession = this.activeSessions.get(sessionId);
    if (!activeSession) {
      return null;
    }

    this.logger.log(`Ending conversation for session ${sessionId}`);

    // Calculate duration
    const durationMinutes = Math.round(
      (new Date().getTime() - activeSession.startTime.getTime()) / 60000,
    );

    // Save final transcript to database
    if (activeSession.transcript.length > 0) {
      await this.saveTranscript(sessionId, activeSession.transcript);
    }

    // Generate summary
    const summary = {
      duration: durationMinutes,
      messageCount: activeSession.transcript.length,
      vocabularyUsed: this.extractVocabulary(activeSession.transcript),
    };

    // Cleanup
    this.activeSessions.delete(sessionId);

    return summary;
  }

  /**
   * Update session configuration
   */
  async updateSessionConfig(sessionId: string, config: any) {
    const activeSession = this.activeSessions.get(sessionId);
    if (!activeSession) {
      throw new Error('Session not found');
    }

    // In production, update OpenAI session config
    this.logger.log(`Config updated for session ${sessionId}`, config);
  }

  /**
   * Save transcript entries to database
   */
  private async saveTranscript(
    sessionId: string,
    entries: Array<{ speaker: string; text: string; timestamp: Date }>,
  ) {
    try {
      await this.sessionModel.findByIdAndUpdate(
        sessionId,
        {
          $push: {
            transcript: {
              $each: entries,
            },
          },
        },
        { new: true },
      );
    } catch (error) {
      this.logger.error(`Error saving transcript: ${error.message}`);
    }
  }

  /**
   * Extract vocabulary words from transcript
   */
  private extractVocabulary(
    transcript: Array<{ speaker: string; text: string; timestamp: Date }>,
  ): string[] {
    // Simple word extraction (in production, use NLP)
    const words = new Set<string>();
    
    transcript
      .filter((t) => t.speaker === 'user')
      .forEach((t) => {
        const tokens: string[] = t.text.toLowerCase().match(/\b\w+\b/g) || [];
        tokens.forEach((word: string) => {
          if (word.length > 3) {
            // Filter short words
            words.add(word);
          }
        });
      });

    return Array.from(words);
  }

  /**
   * Get active session info
   */
  getActiveSession(sessionId: string): ActiveSession | undefined {
    return this.activeSessions.get(sessionId);
  }

  /**
   * Get all active sessions for a user
   */
  getUserActiveSessions(userId: string): string[] {
    const sessions: string[] = [];
    this.activeSessions.forEach((session, sessionId) => {
      if (session.userId === userId) {
        sessions.push(sessionId);
      }
    });
    return sessions;
  }
}
