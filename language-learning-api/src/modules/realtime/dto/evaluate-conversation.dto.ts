import { IsNotEmpty, IsMongoId, IsOptional, IsArray } from 'class-validator';
import { ApiProperty, ApiPropertyOptional } from '@nestjs/swagger';

export class EvaluateConversationDto {
  @ApiProperty({
    description: 'Session ID to evaluate',
    example: '507f1f77bcf86cd799439013',
  })
  @IsNotEmpty()
  @IsMongoId()
  sessionId: string;

  @ApiPropertyOptional({
    description: 'Specific areas to focus evaluation on',
    type: [String],
    example: ['pronunciation', 'grammar', 'vocabulary'],
  })
  @IsOptional()
  @IsArray()
  focusAreas?: string[];

  @ApiPropertyOptional({
    description: 'Include detailed feedback',
    example: true,
  })
  @IsOptional()
  includeDetailedFeedback?: boolean;
}
