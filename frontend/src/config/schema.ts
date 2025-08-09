import { z } from "zod";

export const configSchema = z.object({
  pageSize: z.coerce.number().min(10).max(50).default(15),
  defaultPageMode: z.enum(["pagination", "infinite"]).default("pagination"),
  cardAspectRatio: z.enum(["3/4", "3/3", "16/9"]).default("3/4"),
  defaultSimilarityAlgorithm: z.enum(["resnet", "vgg", "phash"]).default("resnet"),
  similarityTopK: z.coerce.number().min(20).max(100).default(50),
  columns: z.enum(["4", "5", "6"]).default("5"),
  mediaCardOnlyContent: z.boolean().default(false),
});

export type AppConfig = Readonly<z.infer<typeof configSchema>>;
export const defaultConfig: AppConfig = configSchema.parse({});
