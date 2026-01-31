import { Module } from '@nestjs/common';
import { MongooseModule } from '@nestjs/mongoose';
import { JwtModule } from '@nestjs/jwt';
import { ConfigModule, ConfigService } from '@nestjs/config';
import { RealtimeGateway } from './realtime.gateway';
import { RealtimeService } from './realtime.service';
import { RealtimeController as RealtimePipecatController } from './realtime-pipecat.controller';
import { PipecatService } from './pipecat.service';
import { Session, SessionSchema } from '../sessions/schemas/session.schema';
import { Lesson, LessonSchema } from '../lessons/schemas/lesson.schema';
import { SessionsModule } from '../sessions/sessions.module';
import { LessonsModule } from '../lessons/lessons.module';

@Module({
  imports: [
    ConfigModule,
    SessionsModule,
    LessonsModule,
    MongooseModule.forFeature([
      { name: Session.name, schema: SessionSchema },
      { name: Lesson.name, schema: LessonSchema },
    ]),
    JwtModule.registerAsync({
      imports: [ConfigModule],
      useFactory: async (configService: ConfigService) => ({
        secret: configService.get<string>('jwt.accessSecret') || 'default-secret',
        signOptions: {
          expiresIn: configService.get<string>('jwt.accessExpiresIn') || '15m',
        },
      }),
      inject: [ConfigService],
    }),
  ],
  providers: [RealtimeGateway, RealtimeService, PipecatService],
  controllers: [RealtimePipecatController],
  exports: [RealtimeService, PipecatService],
})
export class RealtimeModule {}
