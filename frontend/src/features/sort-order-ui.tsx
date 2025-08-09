import { ArrowDownIcon, ArrowUpIcon } from "@radix-ui/react-icons";
import { MinusIcon } from "lucide-react";
import { memo, useId } from "react";
import type { ControllerRenderProps } from "react-hook-form";
import { type ImageMediaSortField, type MediaSortField, SortOrder, type VideoMediaSortField } from "@/api/petstore.ts";
import type { EntityRef } from "@/global.d.ts";
import { cn } from "@/lib/utils.ts";

type FieldType = MediaSortField | ImageMediaSortField | VideoMediaSortField;

interface SortSelectProps extends ControllerRenderProps {
  label: string;
  fieldOptions: EntityRef[];
  value: { field: FieldType; direction: SortOrder };
  defaultSortDirections?: Record<string, SortOrder>;
  onChange: (val: { field: FieldType; direction: SortOrder }) => void;
}

export const SortSelect = memo((props: SortSelectProps) => {
  const { onChange, value, label, fieldOptions, defaultSortDirections } = props;
  const id = useId();
  const renderDirectionIcon = () => {
    if (value.direction === "ASC")
      return (
        <>
          升序 <ArrowUpIcon className="w-4 h-4" />
        </>
      );
    if (value.direction === "DESC")
      return (
        <>
          降序 <ArrowDownIcon className="w-4 h-4" />
        </>
      );
    return <MinusIcon className="w-4 h-4" />;
  };
  const handleChange = (new_field: FieldType, new_order: SortOrder) => {
    let order = new_order;
    if (new_field !== value.field) {
      order = defaultSortDirections?.[new_field] || SortOrder.DESC;
    }
    onChange({ field: new_field, direction: order });
  };
  return (
    <>
      <label htmlFor={id} className="text-right text-sm text-muted-foreground block w-full">
        {label}:
      </label>
      <div className="flex gap-4">
        <div id={id} className="flex rounded-lg bg-white dark:bg-gray-700 shadow-sm overflow-hidden ">
          {fieldOptions.map((opt) => (
            <button
              key={opt.id}
              type="button"
              onClick={() => opt.id !== value.field && handleChange(opt.id as FieldType, value.direction)}
              className={cn(
                "px-3 py-1.5 text-sm font-medium transition-all duration-200 cursor-pointer",
                value.field === opt.id
                  ? "bg-primary text-white"
                  : "text-gray-600 hover:bg-gray-100 dark:text-gray-300 dark:hover:bg-gray-600",
              )}
            >
              {opt.name}
            </button>
          ))}
        </div>
        <button
          type="button"
          onClick={() => handleChange(value.field, value.direction === "ASC" ? "DESC" : "ASC")}
          className="cursor-pointer inline-flex items-center gap-1 px-2.5 py-1 rounded-md bg-gray-100
                   dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors"
        >
          {renderDirectionIcon()}
        </button>
      </div>
    </>
  );
});
