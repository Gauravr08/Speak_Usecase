import { IsString, IsNotEmpty, IsEnum, IsOptional, IsArray, IsNumber, Min, IsBoolean, ValidateNested } from 'class-validator';
import { Type } from 'class-transformer';
import { ApiProperty, ApiPropertyOptional } from '@nestjs/swagger';

class AiPromptDto {
  @ApiProperty({ example: 'You are a friendly barista at a Spanish café', description: 'System message for AI' })
  @IsString()
  @IsNotEmpty()
  systemMessage: string;

  @ApiProperty({ example: 'Student walks into your café and wants to order coffee', description: 'Conversation scenario' })
  @IsString()
  @IsNotEmpty()
  scenario: string;

  @ApiProperty({ example: ['Successfully place an order', 'Use polite expressions'], description: 'Learning goals' })
  @IsArray()
  @IsString({ each: true })
  goals: string[];
}

export class CreateLessonDto {
  @ApiProperty({ example: 'Coffee Shop Conversation', description: 'Lesson title' })
  @IsString()
  @IsNotEmpty()
  title: string;

  @ApiProperty({ example: 'Practice ordering drinks and food at a café', description: 'Lesson description' })
  @IsString()
  @IsNotEmpty()
  description: string;

  @ApiProperty({ 
    example: 'beginner', 
    enum: ['beginner', 'elementary', 'intermediate', 'upper-intermediate', 'advanced'],
    description: 'Difficulty level'
  })
  @IsEnum(['beginner', 'elementary', 'intermediate', 'upper-intermediate', 'advanced'])
  @IsNotEmpty()
  level: string;

  @ApiProperty({ example: 'es', description: 'Language code (e.g., es for Spanish, fr for French)' })
  @IsString()
  @IsNotEmpty()
  language: string;

  @ApiProperty({ 
    example: 'conversation', 
    enum: ['conversation', 'vocabulary', 'grammar', 'pronunciation', 'listening'],
    description: 'Lesson category'
  })
  @IsEnum(['conversation', 'vocabulary', 'grammar', 'pronunciation', 'listening'])
  @IsNotEmpty()
  category: string;

  @ApiPropertyOptional({ example: ['food', 'drinks', 'ordering'], description: 'Lesson topics' })
  @IsArray()
  @IsString({ each: true })
  @IsOptional()
  topics?: string[];

  @ApiPropertyOptional({ example: ['café', 'por favor', 'gracias'], description: 'Vocabulary words' })
  @IsArray()
  @IsString({ each: true })
  @IsOptional()
  vocabulary?: string[];

  @ApiPropertyOptional({ example: 15, description: 'Estimated time in minutes', minimum: 1 })
  @IsNumber()
  @Min(1)
  @IsOptional()
  estimatedMinutes?: number;

  @ApiPropertyOptional({ example: true, description: 'Whether lesson is active' })
  @IsBoolean()
  @IsOptional()
  isActive?: boolean;

  @ApiPropertyOptional({ description: 'AI conversation prompt configuration' })
  @ValidateNested()
  @Type(() => AiPromptDto)
  @IsOptional()
  aiPrompt?: AiPromptDto;
}
