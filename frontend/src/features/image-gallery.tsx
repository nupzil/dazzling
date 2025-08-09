import type { ImageMediaResponse, VideoMediaResponse } from "@/api/petstore.ts";
import type { MediaResponse } from "@/global.d.ts";

import "lightgallery/css/lg-thumbnail.css";
import "lightgallery/css/lg-video.css";
import "lightgallery/css/lg-zoom.css";
import "lightgallery/css/lightgallery.css";
import "video.js/dist/video-js.css";

import type { LightGallery as GalleryInstance } from "lightgallery/lightgallery";
import lgThumbnail from "lightgallery/plugins/thumbnail";
import lgVideo from "lightgallery/plugins/video";
import lgZoom from "lightgallery/plugins/zoom";
import LightGallery from "lightgallery/react";
import { memo } from "react";
import videojs from "video.js";
import { create } from "zustand/react";

// @ts-ignore
window["videojs"] = videojs;

function isShallowEqualById<T extends { id: string }>(a: T[], b: T[]): boolean {
  if (a.length !== b.length) return false;
  return a.every((item, i) => item.id === b[i].id);
}

function toLightGalleryItem(val: ImageMediaResponse | VideoMediaResponse): any {
  return {
    id: val.id,
    src: val.type === "image" ? val.image.url : undefined,
    poster: val.type === "image" ? undefined : val.video.coverImage,
    thumb: val.type === "image" ? val.image.url : val.video.coverImage,
    video:
      val.type === "image"
        ? undefined
        : {
            source: [
              {
                src: val.video.url,
                type: val.video.mimeType,
              },
            ],
            attributes: {
              muted: "",
              controls: true,
              autoplay: true,
              preload: "auto",
              poster: val.video.coverImage,
            },
          },
  };
}

interface WithId {
  id: string;
}

interface GalleryState {
  items: WithId[];
  getId: () => number;
  close: () => void;
  open: (items: MediaResponse[], index: number) => void;
  setInstance: (instance: GalleryInstance) => void;
}

export const ImageGalleryStatus = {
  isOpen: false,
};

export const useImageGalleryStore = create<GalleryState>((set, get) => {
  let instance: GalleryInstance | null = null;

  return {
    items: [],
    open(items: MediaResponse[], index: number) {
      if (!isShallowEqualById(items, get().items)) {
        set({ items: items.map(toLightGalleryItem) });
      }
      // 等待组件拿到正确的 items 后再 open
      requestAnimationFrame(() => {
        instance?.openGallery(index);
        ImageGalleryStatus.isOpen = true;
      });
    },
    getId() {
      return instance?.lgId || 0;
    },
    close() {
      instance?.closeGallery(true);
    },
    setInstance(new_instance: GalleryInstance) {
      instance = new_instance;
    },
  };
});

export const ImageGallery = memo(() => {
  const items = useImageGalleryStore((state) => state.items);
  const setInstance = useImageGalleryStore((state) => state.setInstance);
  return (
    <div style={{ display: "none" }}>
      <LightGallery
        dynamic
        speed={200}
        dynamicEl={items}
        autoplay
        autoplayFirstVideo
        autoplayVideoOnSlide
        videojs
        videojsOptions={{
          muted: false,
          autoplay: true,
        }}
        licenseKey="000000"
        plugins={[lgZoom, lgVideo, lgThumbnail]}
        onInit={(detail) => setInstance(detail.instance)}
      />
    </div>
  );
});
