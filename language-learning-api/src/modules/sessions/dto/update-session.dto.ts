import {
  IsOptional,
  IsString,
  IsArray,
  ValidateNested,
  IsNumber,
  Min,
  Max,
  IsEnum,
} from 'class-validator';
import { Type } from 'class-transformer';
import { ApiProperty, ApiPropertyOptional } from '@nestjs/swagger';
import { SessionStatus } from '../schemas/session.schema';

export class PerformanceMetricsDto {
  @ApiPropertyOptional({
    description: 'Number of vocabulary words used',
    example: 25,
  })
  @IsOptional()
  @IsNumber()
  @Min(0)
  vocabularyUsed?: number;

  @ApiPropertyOptional({
    description: 'Fluency score from 0-100',
    example: 85,
  })
  @IsOptional()
  @IsNumber()
  @Min(0)
  @Max(100)
  fluencyScore?: number;

  @ApiPropertyOptional({
    description: 'Pronunciation accuracy from 0-100',
    example: 78,
  })
  @IsOptional()
  @IsNumber()
  @Min(0)
  @Max(100)
  pronunciationScore?: number;

  @ApiPropertyOptional({
    description: 'Grammar accuracy from 0-100',
    example: 92,
  })
  @IsOptional()
  @IsNumber()
  @Min(0)
  @Max(100)
  grammarScore?: number;

  @ApiPropertyOptional({
    description: 'Average response time in milliseconds',
    example: 2500,
  })
  @IsOptional()
  @IsNumber()
  @Min(0)
  averageResponseTime?: number;
}

export class TranscriptEntryDto {
  @ApiProperty({
    description: 'Speaker role (user or ai)',
    example: 'user',
  })
  @IsString()
  speaker: string;

  @ApiProperty({
    description: 'Message text',
    example: 'Hello, how are you?',
  })
  @IsString()
  text: string;

  @ApiPropertyOptional({
    description: 'Audio duration in seconds',
    example: 3.5,
  })
  @IsOptional()
  @IsNumber()
  @Min(0)
  audioDuration?: number;
}

export class UpdateSessionDto {
  @ApiPropertyOptional({
    description: 'Session status',
    enum: SessionStatus,
    example: SessionStatus.COMPLETED,
  })
  @IsOptional()
  @IsEnum(SessionStatus)
  status?: SessionStatus;

  @ApiPropertyOptional({
    description: 'Add transcript entries',
    type: [TranscriptEntryDto],
  })
  @IsOptional()
  @IsArray()
  @ValidateNested({ each: true })
  @Type(() => TranscriptEntryDto)
  transcript?: TranscriptEntryDto[];

  @ApiPropertyOptional({
    description: 'User feedback or notes',
    example: 'Great session, learned a lot!',
  })
  @IsOptional()
  @IsString()
  feedback?: string;

  @ApiPropertyOptional({
    description: 'Performance metrics',
    type: PerformanceMetricsDto,
  })
  @IsOptional()
  @ValidateNested()
  @Type(() => PerformanceMetricsDto)
  performanceMetrics?: PerformanceMetricsDto;

  @ApiPropertyOptional({
    description: 'AI-generated summary',
    example: 'User practiced ordering food at a restaurant...',
  })
  @IsOptional()
  @IsString()
  aiSummary?: string;
}
