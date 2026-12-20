import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const projects = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/projects' }),
  schema: z.object({
    title: z.string(),
    shortTitle: z.string(),
    description: z.string(),
    cardDescription: z.string().optional(),
    formalTitle: z.string().optional(),
    updated: z
      .string()
      .regex(/^\d{4}-\d{2}-\d{2}$/)
      .optional(),
    category: z.enum([
      'Robotics',
      'Embedded systems',
      'Computer architecture',
      'Signal processing',
    ]),
    status: z.string(),
    year: z.string(),
    order: z.number(),
    image: z.string(),
    bannerImage: z.string().optional(),
    imageAlt: z.string(),
    imageIsSnapshot: z.boolean().default(false),
    imageWidth: z.number().int().positive().optional(),
    imageHeight: z.number().int().positive().optional(),
    tags: z.array(z.string()),
    technologyLabel: z.string().optional(),
    inProgressTags: z.array(z.string()).optional(),
    role: z.string(),
    contribution: z.string(),
    progress: z.string(),
    context: z.string(),
    repository: z.string().url().optional(),
    video: z.string().optional(),
    demoVideo: z.string().optional(),
    videoCaptions: z.string().optional(),
    mediaCaption: z.string().optional(),
    previewLabel: z.string().optional(),
  }),
});

export const collections = { projects };
