export const GridPagingMode = { Virtual: "virtual", Paginated: "paginated" } as const;
export type GridPagingMode = (typeof GridPagingMode)[keyof typeof GridPagingMode];

export const resolutionOptions = [
  { id: "480p", name: "480p" },
  { id: "720p", name: "720p" },
  { id: "1080p", name: "1080p" },
  { id: "2K", name: "2K" },
  { id: "4K", name: "4K" },
  { id: "8K", name: "8K" },
];
