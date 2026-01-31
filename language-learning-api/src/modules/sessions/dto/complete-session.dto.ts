import { IsOptional, IsString, ValidateNested, IsEnum } from 'class-validator';
import { Type } from 'class-transformer';
import { ApiPropertyOptional } from '@nestjs/swagger';
import { PerformanceMetricsDto } from './update-session.dto';

export class CompleteSessionDto {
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
    example: 'User practiced ordering food at a restaurant. Good progress on vocabulary.',
  })
  @IsOptional()
  @IsString()
  aiSummary?: string;
}
