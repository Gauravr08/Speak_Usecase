import { Prop, Schema, SchemaFactory } from '@nestjs/mongoose';
import { Document } from 'mongoose';

export type UserDocument = User & Document;

@Schema({ timestamps: true })
export class User {
  @Prop({ required: true, unique: true, lowercase: true, trim: true })
  email: string;

  @Prop({ required: true })
  passwordHash: string;

  @Prop({ required: true })
  firstName: string;

  @Prop({ required: true })
  lastName: string;

  @Prop({ required: true, default: 'en' })
  nativeLanguage: string;

  @Prop({ required: true })
  learningLanguage: string;

  @Prop({ 
    required: true, 
    enum: ['beginner', 'elementary', 'intermediate', 'upper-intermediate', 'advanced'],
    default: 'beginner'
  })
  proficiencyLevel: string;

  @Prop({ default: 0 })
  totalSessionMinutes: number;

  @Prop({ default: 0 })
  completedLessonsCount: number;

  @Prop({ default: 0 })
  streakDays: number;

  @Prop({ type: Date })
  lastActiveDate: Date;

  @Prop({ default: true })
  isActive: boolean;

  @Prop()
  refreshToken?: string;
}

export const UserSchema = SchemaFactory.createForClass(User);

// Index for faster email lookups
UserSchema.index({ email: 1 });
