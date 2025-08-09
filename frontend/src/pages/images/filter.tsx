import { isEqual } from "radash";
import { memo, useEffect, useRef } from "react";
import { useForm } from "react-hook-form";
import { BadgeSelect } from "@/components/badge-select.tsx";
import { Form, FormField } from "@/components/ui/form";
import { resolutionOptions } from "@/config/enums.ts";
import { useMediaListStore } from "@/features/list/store.ts";
import { SortSelect } from "@/features/sort-order-ui.tsx";
import {
  defaultImageListSortDirections,
  type ImageListQuery,
  ImageListQueryOrderFieldOptions,
} from "@/pages/images/store.ts";
import { useAllTags } from "@/stores/use-all-tags";

interface ImageFilterProps {
  defaultQuery: ImageListQuery;
}

export const ImageFilter = memo(({ defaultQuery }: ImageFilterProps) => {
  const allTags = useAllTags().filter((val) => val.imageCount > 0);
  const onFilterValueChange = useMediaListStore((state) => state.onFilterValueChange);
  const form = useForm({
    defaultValues: defaultQuery,
  });
  const prevDefaultQuery = useRef<typeof defaultQuery | null>(null);
  const values = form.watch();

  // values 本身的引用会一直变，貌似 defaultValues 变化他就会变
  useEffect(() => {
    if (prevDefaultQuery.current && !isEqual(values, prevDefaultQuery.current)) {
      onFilterValueChange(values);
    }
    prevDefaultQuery.current = values;
  }, [values]);

  useEffect(() => {
    form.reset(defaultQuery);
  }, [defaultQuery]);

  return (
    <div className="hidden md:block">
      <Form {...form}>
        <div className="grid grid-cols-[auto_1fr] items-baseline gap-x-2 gap-y-4">
          <FormField
            name="resolutions"
            control={form.control}
            render={({ field }) => <BadgeSelect label="Resolution" options={resolutionOptions} {...field} />}
          />
          {allTags.length > 0 && (
            <FormField
              name="tags"
              control={form.control}
              render={({ field }) => <BadgeSelect label="Tags" options={allTags} {...field} />}
            />
          )}
          <FormField
            name="orderBy"
            control={form.control}
            render={({ field }) => (
              <SortSelect
                label="Order by"
                fieldOptions={ImageListQueryOrderFieldOptions}
                defaultSortDirections={defaultImageListSortDirections}
                {...field}
              />
            )}
          />
        </div>
      </Form>
    </div>
  );
});
