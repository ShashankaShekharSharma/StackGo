import { defineCollection, z } from 'astro:content';

const articles = defineCollection({
  schema: z.object({
    title: z.string(),
    date: z.string(),
    slug: z.string(),
    excerpt: z.string(),
    image: z.string().optional(),
    categories: z.array(z.string()).optional(),
  }),
});

export const collections = {
  articles,
};