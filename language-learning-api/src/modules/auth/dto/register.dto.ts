import { IsEmail, IsNotEmpty, IsString, MinLength, IsEnum, IsOptional } from 'class-validator';
import { ApiProperty } from '@nestjs/swagger';

export class RegisterDto {
  @ApiProperty({ example: 'john.doe@example.com', description: 'User email address' })
  @IsEmail()
  @IsNotEmpty()
  email: string;

  @ApiProperty({ example: 'password123', description: 'User password (minimum 8 characters)', minLength: 8 })
  @IsString()
  @MinLength(8)
  @IsNotEmpty()
  password: string;

  @ApiProperty({ example: 'John', description: 'User first name' })
  @IsString()
  @IsNotEmpty()
  firstName: string;

  @ApiProperty({ example: 'Doe', description: 'User last name' })
  @IsString()
  @IsNotEmpty()
  lastName: string;

  @ApiProperty({ example: 'en', description: 'Native language code (e.g., en, es, fr)' })
  @IsString()
  @IsNotEmpty()
  nativeLanguage: string;

  @ApiProperty({ example: 'es', description: 'Language to learn (e.g., es, fr, de)' })
  @IsString()
  @IsNotEmpty()
  learningLanguage: string;

  @ApiProperty({ 
    example: 'beginner', 
    description: 'Proficiency level',
    enum: ['beginner', 'elementary', 'intermediate', 'upper-intermediate', 'advanced'],
    required: false
  })
  @IsEnum(['beginner', 'elementary', 'intermediate', 'upper-intermediate', 'advanced'])
  @IsOptional()
  proficiencyLevel?: string;
}
