import type { ImageMediaResponse, VideoMediaResponse } from "@/api/petstore.ts";

export interface EntityRef {
  id: string;
  name: string;
}

export type MediaResponse = ImageMediaResponse | VideoMediaResponse;
