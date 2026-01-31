import { Injectable, Logger } from '@nestjs/common';
import { ConfigService } from '@nestjs/config';

/**
 * Pipecat Cloud API Service
 * 
 * This service integrates with Pipecat Cloud to manage voice conversation sessions
 * using the OpenAI Realtime API and Daily.co WebRTC infrastructure.
 */
@Injectable()
export class PipecatService {
  private readonly logger = new Logger(PipecatService.name);
  private readonly pipecatApiUrl = 'https://api.pipecat.ai/v1'; // Update with actual API URL
  private readonly pipecatApiKey: string;
  private readonly agentName: string;

  constructor(private configService: ConfigService) {
    this.pipecatApiKey = this.configService.get<string>('PIPECAT_API_KEY') || '';
    this.agentName = this.configService.get<string>('PIPECAT_AGENT_NAME') || 'spanish-tutor';
    
    if (!this.pipecatApiKey) {
      this.logger.warn('PIPECAT_API_KEY not configured. Voice sessions will not work.');
    }
  }

  /**
   * Start a new voice conversation session
   * 
   * @param lessonId - The lesson to practice
   * @param userId - The user starting the session
   * @param config - Optional configuration for the voice bot
   * @returns Session details including Daily room URL
   */
  async startSession(
    lessonId: string,
    userId: string,
    config?: {
      language?: string;
      level?: string;
      systemPrompt?: string;
    },
  ): Promise<{
    sessionId: string;
    roomUrl: string;
    token?: string;
  }> {
    try {
      // Build system prompt based on lesson configuration
      const systemPrompt = config?.systemPrompt || this.buildSystemPrompt(config);

      // Call Pipecat Cloud API to start agent session
      // Note: Update this with actual Pipecat Cloud API endpoint
      const response = await fetch(`${this.pipecatApiUrl}/agents/${this.agentName}/sessions`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${this.pipecatApiKey}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          config: {
            system_prompt: systemPrompt,
            language: config?.language || 'es',
            level: config?.level || 'intermediate',
          },
          metadata: {
            userId,
            lessonId,
            timestamp: new Date().toISOString(),
          },
        }),
      });

      if (!response.ok) {
        throw new Error(`Pipecat API error: ${response.statusText}`);
      }

      const data = await response.json();

      this.logger.log(`Started Pipecat session for user ${userId}, lesson ${lessonId}`);

      return {
        sessionId: data.session_id,
        roomUrl: data.room_url,
        token: data.token, // Daily.co room token (if using private rooms)
      };
    } catch (error) {
      this.logger.error(`Failed to start Pipecat session: ${error.message}`, error.stack);
      throw error;
    }
  }

  /**
   * Stop an active voice session
   * 
   * @param sessionId - The Pipecat session ID to stop
   */
  async stopSession(sessionId: string): Promise<void> {
    try {
      const response = await fetch(
        `${this.pipecatApiUrl}/agents/${this.agentName}/sessions/${sessionId}`,
        {
          method: 'DELETE',
          headers: {
            'Authorization': `Bearer ${this.pipecatApiKey}`,
          },
        },
      );

      if (!response.ok) {
        throw new Error(`Failed to stop session: ${response.statusText}`);
      }

      this.logger.log(`Stopped Pipecat session: ${sessionId}`);
    } catch (error) {
      this.logger.error(`Failed to stop session ${sessionId}: ${error.message}`, error.stack);
      throw error;
    }
  }

  /**
   * Get session status and statistics
   * 
   * @param sessionId - The Pipecat session ID
   * @returns Session status and metadata
   */
  async getSessionStatus(sessionId: string): Promise<{
    status: 'active' | 'completed' | 'error';
    duration?: number;
    participantCount?: number;
  }> {
    try {
      const response = await fetch(
        `${this.pipecatApiUrl}/agents/${this.agentName}/sessions/${sessionId}`,
        {
          headers: {
            'Authorization': `Bearer ${this.pipecatApiKey}`,
          },
        },
      );

      if (!response.ok) {
        throw new Error(`Failed to get session status: ${response.statusText}`);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      this.logger.error(`Failed to get session status: ${error.message}`, error.stack);
      throw error;
    }
  }

  /**
   * Get session transcript
   * 
   * @param sessionId - The Pipecat session ID
   * @returns Array of transcript entries
   */
  async getSessionTranscript(sessionId: string): Promise<
    Array<{
      timestamp: Date;
      speaker: 'user' | 'bot';
      text: string;
      language?: string;
    }>
  > {
    try {
      const response = await fetch(
        `${this.pipecatApiUrl}/agents/${this.agentName}/sessions/${sessionId}/transcript`,
        {
          headers: {
            'Authorization': `Bearer ${this.pipecatApiKey}`,
          },
        },
      );

      if (!response.ok) {
        throw new Error(`Failed to get transcript: ${response.statusText}`);
      }

      const data = await response.json();
      return data.transcript || [];
    } catch (error) {
      this.logger.error(`Failed to get transcript: ${error.message}`, error.stack);
      throw error;
    }
  }

  /**
   * Build system prompt for language learning bot
   */
  private buildSystemPrompt(config?: {
    language?: string;
    level?: string;
  }): string {
    const language = config?.language || 'Spanish';
    const level = config?.level || 'intermediate';

    return `You are an AI language tutor helping students practice ${language}. 
Your student is at ${level} level.

Guidelines:
1. Speak primarily in ${language}, but provide English explanations when the student struggles
2. Correct mistakes gently and encourage practice
3. Ask follow-up questions to keep the conversation flowing
4. Provide vocabulary and grammar tips when relevant
5. Be patient, friendly, and supportive
6. Adapt your complexity to the student's level
7. Celebrate progress and encourage daily practice

Start by greeting the student and asking how they want to practice today.`;
  }

  /**
   * Update bot configuration during a session
   * 
   * @param sessionId - The Pipecat session ID
   * @param updates - Configuration updates to apply
   */
  async updateSessionConfig(
    sessionId: string,
    updates: {
      systemPrompt?: string;
      language?: string;
      level?: string;
    },
  ): Promise<void> {
    try {
      const response = await fetch(
        `${this.pipecatApiUrl}/agents/${this.agentName}/sessions/${sessionId}/config`,
        {
          method: 'PATCH',
          headers: {
            'Authorization': `Bearer ${this.pipecatApiKey}`,
            'Content-Type': 'application/json',
          },
          body: JSON.stringify(updates),
        },
      );

      if (!response.ok) {
        throw new Error(`Failed to update session config: ${response.statusText}`);
      }

      this.logger.log(`Updated config for session: ${sessionId}`);
    } catch (error) {
      this.logger.error(`Failed to update session config: ${error.message}`, error.stack);
      throw error;
    }
  }
}
