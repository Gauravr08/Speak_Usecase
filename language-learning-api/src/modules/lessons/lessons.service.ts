import { Injectable, NotFoundException } from '@nestjs/common';
import { InjectModel } from '@nestjs/mongoose';
import { Model } from 'mongoose';
import { Lesson, LessonDocument } from './schemas/lesson.schema';
import { CreateLessonDto } from './dto/create-lesson.dto';
import { UpdateLessonDto } from './dto/update-lesson.dto';

@Injectable()
export class LessonsService {
  constructor(
    @InjectModel(Lesson.name) private lessonModel: Model<LessonDocument>,
  ) {}

  async create(createLessonDto: CreateLessonDto): Promise<LessonDocument> {
    const lesson = new this.lessonModel(createLessonDto);
    return lesson.save();
  }

  async findAll(filters?: {
    language?: string;
    level?: string;
    category?: string;
    isActive?: boolean;
  }): Promise<LessonDocument[]> {
    const query: any = {};
    
    if (filters?.language) {
      query.language = filters.language;
    }
    if (filters?.level) {
      query.level = filters.level;
    }
    if (filters?.category) {
      query.category = filters.category;
    }
    if (filters?.isActive !== undefined) {
      query.isActive = filters.isActive;
    }

    return this.lessonModel.find(query).sort({ createdAt: -1 }).exec();
  }

  async findOne(id: string): Promise<LessonDocument> {
    const lesson = await this.lessonModel.findById(id).exec();
    if (!lesson) {
      throw new NotFoundException(`Lesson with ID ${id} not found`);
    }
    return lesson;
  }

  async update(id: string, updateLessonDto: UpdateLessonDto): Promise<LessonDocument> {
    const lesson = await this.lessonModel
      .findByIdAndUpdate(id, updateLessonDto, { new: true })
      .exec();
    
    if (!lesson) {
      throw new NotFoundException(`Lesson with ID ${id} not found`);
    }
    
    return lesson;
  }

  async remove(id: string): Promise<void> {
    const result = await this.lessonModel.findByIdAndDelete(id).exec();
    if (!result) {
      throw new NotFoundException(`Lesson with ID ${id} not found`);
    }
  }

  async findByLanguageAndLevel(language: string, level: string): Promise<LessonDocument[]> {
    return this.lessonModel
      .find({ language, level, isActive: true })
      .sort({ createdAt: -1 })
      .exec();
  }
}
