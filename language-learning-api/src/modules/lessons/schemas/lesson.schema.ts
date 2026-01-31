import { Prop, Schema, SchemaFactory } from '@nestjs/mongoose';
import { Document } from 'mongoose';

export type LessonDocument = Lesson & Document;

@Schema({ timestamps: true })
export class Lesson {
  @Prop({ required: true })
  title: string;

  @Prop({ required: true })
  description: string;

  @Prop({ 
    required: true,
    enum: ['beginner', 'elementary', 'intermediate', 'upper-intermediate', 'advanced']
  })
  level: string;

  @Prop({ required: true })
  language: string;

  @Prop({ 
    required: true,
    enum: ['conversation', 'vocabulary', 'grammar', 'pronunciation', 'listening']
  })
  category: string;

  @Prop({ type: [String], default: [] })
  topics: string[];

  @Prop({ type: [String], default: [] })
  vocabulary: string[];

  @Prop({ type: Number, default: 15 })
  estimatedMinutes: number;

  @Prop({ default: true })
  isActive: boolean;

  @Prop({ type: Object })
  aiPrompt: {
    systemMessage: string;
    scenario: string;
    goals: string[];
  };
}

export const LessonSchema = SchemaFactory.createForClass(Lesson);

// Indexes for faster queries
LessonSchema.index({ language: 1, level: 1 });
LessonSchema.index({ category: 1 });
LessonSchema.index({ isActive: 1 });
