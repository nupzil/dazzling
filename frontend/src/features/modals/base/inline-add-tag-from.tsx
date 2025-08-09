import { Loader2Icon } from "lucide-react";
import { memo, useEffect } from "react";
import { useForm } from "react-hook-form";
import { toastErrorIfNeeded } from "@/api/fetcher.ts";
import { mediaAction } from "@/api/media-action.ts";
import { Form, FormControl, FormField, FormItem, FormMessage } from "@/components/ui/form";
import { Input } from "@/components/ui/input";
import { useAllTags } from "@/stores/use-all-tags";

type FormData = {
  name: string;
};

export const TAG_REGEX = /^[\u4e00-\u9fa5a-zA-Z0-9][\u4e00-\u9fa5a-zA-Z0-9_-]{0,11}$/;

interface InlineAddTagFromProps {
  // 考虑到使用场景再表单中，而表单是常驻的，需要重置机制
  needReset: boolean;
  placeholder?: string;
  refresh?: () => Promise<void>;
  onChange?: (value: string) => void;
}

export const InlineAddTagFrom = memo(({ needReset, placeholder, onChange, refresh }: InlineAddTagFromProps) => {
  const allTag = useAllTags();

  const form = useForm<FormData>({
    mode: "onSubmit",
    defaultValues: {
      name: "",
    },
  });

  function hasExisting(value: string) {
    return allTag.some((val) => val.name.trim() === value.trim());
  }

  async function onSubmit(data: FormData) {
    if (data.name.trim() === "") {
      form.setError("name", { message: "标签名称是必须的" });
      return;
    }
    // 新增的接口自动触发刷新的
    await mediaAction.createTag(data.name).catch(toastErrorIfNeeded);
    form.reset({ name: "" });
    refresh?.();
  }

  useEffect(() => {
    const { unsubscribe } = form.watch((value) => {
      if (onChange) {
        onChange(value.name as string);
      }
    });
    return () => unsubscribe();
  }, [form.watch, onChange]);

  useEffect(() => {
    if (needReset) {
      form.reset({ name: "" });
    }
  }, [form.reset, needReset]);

  return (
    <Form {...form}>
      <form onSubmit={form.handleSubmit(onSubmit)}>
        <FormField
          name="name"
          control={form.control}
          render={({ field }) => (
            <FormItem>
              <div className="flex items-center gap-2">
                <FormControl>
                  <Input
                    type="text"
                    placeholder={placeholder || "请输入标签名"}
                    onKeyDown={(ev) => ev.key === "Enter" && form.handleSubmit(onSubmit)()}
                    className="focus-visible:border-primary focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-primary"
                    {...field}
                  />
                </FormControl>
                <button
                  type="submit"
                  disabled={form.formState.isSubmitting}
                  className="cursor-pointer  inline-flex items-center gap-1  rounded-md bg-primary px-3 py-1.5 shrink-0 !text-sm font-medium text-white hover:bg-primary/90
                          disabled:cursor-not-allowed disabled:bg-gray-400 disabled:text-white/70 disabled:hover:bg-gray-400"
                >
                  {form.formState.isSubmitting && <Loader2Icon className="animate-spin w-4 h-4" />}
                  新增标签
                </button>
              </div>
              <FormMessage />
            </FormItem>
          )}
          rules={{
            // required: "标签名称是必须的",
            pattern: {
              value: TAG_REGEX,
              message: "只能包含中文、字母、数字、下划线或短横线，且最多12个字符，不能是符号开头",
            },
            validate: (value) => {
              if (hasExisting(value)) {
                return "标签名已存在";
              }
              return true;
            },
          }}
        />
      </form>
    </Form>
  );
});
