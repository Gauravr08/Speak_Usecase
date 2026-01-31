import { registerAs } from '@nestjs/config';

export default registerAs('openai', () => ({
  apiKey: process.env.OPENAI_API_KEY,
  model: process.env.OPENAI_MODEL || 'gpt-4o-mini-realtime-preview',
  voice: process.env.OPENAI_VOICE || 'alloy',
}));
