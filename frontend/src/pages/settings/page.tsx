import { zodResolver } from "@hookform/resolvers/zod";
import { isEqual } from "radash";
import { memo, useEffect } from "react";
import { useForm } from "react-hook-form";
import { Form, FormControl, FormDescription, FormField, FormItem, FormLabel, FormMessage } from "@/components/ui/form";
import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Switch } from "@/components/ui/switch";
import { isMobile } from "@/config/constants.ts";
import { type AppConfig, configSchema, defaultConfig } from "@/config/schema.ts";
import { setConfig, useSetting } from "@/config/store.ts";
import type { EntityRef } from "@/global.d.ts";
import { useRefObject } from "@/hooks/use-ref-object.ts";
import { SystemTip } from "@/pages/settings/system-tip.tsx";

export default function SettingsPage() {
  const state = useSetting((state) => state);
  const form = useForm<AppConfig>({
    mode: "all",
    defaultValues: state,
    resolver: zodResolver(configSchema) as any,
  });
  const values = form.watch();
  const dataRef = useRefObject(state);
  const { isValidating, isDirty } = form.formState;

  useEffect(() => {
    // FIXME 这里拿到的值可能没有被校验通过
    if (!isDirty || isValidating) return;
    const result = configSchema.safeParse(values);
    if (!result.success) return;
    const parsedValues = result.data;
    if (!isEqual(dataRef.current, parsedValues)) {
      setConfig(parsedValues);
      console.log("✅ 配置已保存:", values);
    }
  }, [values, isDirty, isValidating]);

  return (
    <div className="space-y-4 py-6 pb-20">
      <SystemTip />
      <div className="mb-6">
        <h2 className="text-2xl font-bold mb-2">系统配置</h2>
        <p className="text-muted-foreground">管理你的应用配置。所有更改将实时保存。</p>
      </div>
      <Form {...form}>
        <form className="space-y-6">
          <section className="space-y-4">
            <div className="flex flex-col gap-1.5">
              <h3 className="text-xl text-primary leading-none font-semibold">列表与分页</h3>
              <div className="text-muted-foreground text-sm">控制列表页面的基础行为</div>
            </div>
            <FormField
              control={form.control}
              name="pageSize"
              render={({ field }) => (
                <FormItem>
                  <FormLabel className="py-2">分页大小</FormLabel>
                  <FormControl>
                    <Input type="number" className="max-w-lg" {...field} />
                  </FormControl>
                  <FormDescription>适用于大部分列表页，范围 10 ~ 50，默认值为 15。</FormDescription>
                  <FormMessage />
                </FormItem>
              )}
            />
            <FormField
              control={form.control}
              name="defaultPageMode"
              render={({ field }) => (
                <FormItem>
                  <FormLabel className="py-2">默认分页模式</FormLabel>
                  <Select onValueChange={field.onChange} defaultValue={field.value}>
                    <FormControl>
                      <SelectTrigger disabled={isMobile} className="min-w-[300px]">
                        <SelectValue />
                      </SelectTrigger>
                    </FormControl>
                    <SelectContentWithDefaultMark
                      defaultValue={defaultConfig.defaultPageMode}
                      columns={[
                        { id: "infinite", name: "无限加载" },
                        { id: "pagination", name: "分页模式" },
                      ]}
                    />
                  </Select>
                  <FormDescription>注意：移动端只能使用「无限加载模式」，该配置仅对 PC 有效。</FormDescription>
                  <FormMessage />
                </FormItem>
              )}
            />
          </section>

          <section className="space-y-4">
            <div className="flex flex-col gap-1.5">
              <h3 className="text-xl text-primary leading-none font-semibold">媒体显示布局</h3>
              <div className="text-muted-foreground text-sm">调整卡片外观与网格密度</div>
            </div>

            <FormField
              control={form.control}
              name="mediaCardOnlyContent"
              render={({ field }) => (
                <FormItem className="flex flex-col">
                  <FormLabel className="py-2">只显示媒体内容</FormLabel>
                  <FormControl>
                    <Switch checked={field.value} onCheckedChange={field.onChange} />
                  </FormControl>
                  <FormDescription>隐藏排序、描述、标签等信息，仅显示媒体本身，适合专注浏览。</FormDescription>
                  <FormMessage />
                </FormItem>
              )}
            />

            <FormField
              control={form.control}
              name="cardAspectRatio"
              render={({ field }) => (
                <FormItem>
                  <FormLabel className="py-2">卡片宽高比例</FormLabel>
                  <Select onValueChange={field.onChange} defaultValue={field.value}>
                    <FormControl>
                      <SelectTrigger className="min-w-[300px]">
                        <SelectValue />
                      </SelectTrigger>
                    </FormControl>
                    <SelectContentWithDefaultMark
                      defaultValue={defaultConfig.cardAspectRatio}
                      columns={[
                        { id: "3/3", name: "3/3" },
                        { id: "3/4", name: "3/4" },
                        { id: "16/9", name: "16/9" },
                      ]}
                    />
                  </Select>
                  <FormDescription>影响媒体列表页的封面图片/视频显示比例，影响卡片显示大小。</FormDescription>
                  <FormMessage />
                </FormItem>
              )}
            />
            <FormField
              control={form.control}
              name="columns"
              render={({ field }) => (
                <FormItem>
                  <FormLabel className="py-2">网格列数（响应式）</FormLabel>
                  <Select onValueChange={field.onChange} defaultValue={field.value}>
                    <FormControl>
                      <SelectTrigger className="min-w-[300px]">
                        <SelectValue />
                      </SelectTrigger>
                    </FormControl>
                    <SelectContentWithDefaultMark
                      defaultValue={defaultConfig.columns}
                      columns={[
                        { id: "4", name: "最多 4 列" },
                        { id: "5", name: "最多 5 列" },
                        { id: "6", name: "最多 6 列" },
                      ]}
                    />
                  </Select>
                  <FormDescription>控制不同屏幕尺寸下的最大列数，影响布局密度。</FormDescription>
                  <FormMessage />
                </FormItem>
              )}
            />
          </section>

          <section className="space-y-4">
            <div className="flex flex-col gap-1.5">
              <h3 className="text-xl text-primary leading-none font-semibold">相似媒体算法</h3>
              <div className="text-muted-foreground text-sm">全局控制相似性搜索的行为</div>
            </div>
            <FormField
              control={form.control}
              name="defaultSimilarityAlgorithm"
              render={({ field }) => (
                <FormItem>
                  <FormLabel className="py-2">默认相似算法</FormLabel>
                  <Select onValueChange={field.onChange} defaultValue={field.value}>
                    <FormControl>
                      <SelectTrigger className="min-w-[300px]">
                        <SelectValue />
                      </SelectTrigger>
                    </FormControl>
                    <SelectContentWithDefaultMark
                      defaultValue={defaultConfig.defaultSimilarityAlgorithm}
                      columns={[
                        { id: "vgg", name: "VGG" },
                        { id: "phash", name: "pHash" },
                        { id: "resnet", name: "ResNet" },
                      ]}
                    />
                  </Select>
                  <FormDescription>所有相似推荐功能将默认使用此算法，部分功能无法单独修改。</FormDescription>
                  <FormMessage />
                </FormItem>
              )}
            />

            <FormField
              control={form.control}
              name="similarityTopK"
              render={({ field }) => (
                <FormItem>
                  <FormLabel className="py-2">最大相似结果数</FormLabel>
                  <FormControl>
                    <Input type="number" className="max-w-lg" {...field} />
                  </FormControl>
                  <FormDescription>搜索相似媒体时返回的 Top-K 数量。数量越多，响应越慢。</FormDescription>
                  <FormMessage />
                </FormItem>
              )}
            />
          </section>

          {/*<button*/}
          {/*  type="submit"*/}
          {/*  className="bg-primary cursor-pointer text-white px-4 py-2 rounded-md hover:bg-primary/90 transition"*/}
          {/*>*/}
          {/*  保存配置*/}
          {/*</button>*/}
        </form>
      </Form>
    </div>
  );
}

interface SelectContentWithDefaultMarkProps {
  columns: EntityRef[];
  defaultValue: string;
}
const SelectContentWithDefaultMark = memo(({ defaultValue, columns }: SelectContentWithDefaultMarkProps) => {
  return (
    <SelectContent>
      {columns.map((column) => (
        <SelectItem value={column.id} key={column.id}>
          {column.name}
          {column.id === defaultValue ? "（默认）" : ""}
        </SelectItem>
      ))}
    </SelectContent>
  );
});
