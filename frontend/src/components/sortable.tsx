import {
  closestCenter,
  DndContext,
  type DragEndEvent,
  PointerSensor,
  TouchSensor,
  useSensor,
  useSensors,
} from "@dnd-kit/core";
import { restrictToWindowEdges } from "@dnd-kit/modifiers";
import { arrayMove, rectSortingStrategy, SortableContext, useSortable } from "@dnd-kit/sortable";
import { CSS } from "@dnd-kit/utilities";
import { type CSSProperties, memo, type ReactNode, useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useRefObject } from "@/hooks/use-ref-object.ts";

interface WithId {
  id: string | number;
}

const SortableElement = memo(
  <T extends WithId>(props: { item: T; index: number; render: SortableGridListProps<T>["renderItem"] }) => {
    const { item, render, index } = props;
    const { setNodeRef, attributes, listeners, transform, transition, isDragging } = useSortable({ id: item.id });
    const style: CSSProperties = {
      transition,
      opacity: isDragging ? 0.4 : 1,
      transform: CSS.Translate.toString(transform),
    };

    return (
      <div ref={setNodeRef} className="h-full" style={style} {...attributes} {...listeners}>
        {render(item, isDragging, index)}
      </div>
    );
  },
);

interface SortableGridListProps<T> {
  items: T[];
  className?: string;
  onOrderChange: (items: T[]) => void;
  renderItem: (item: T, dragging: boolean, index: number) => ReactNode;
}

function SortableGridListInner<T extends WithId>(props: SortableGridListProps<T>) {
  const { className, renderItem, items, onOrderChange } = props;
  // 支持鼠标 + 键盘（⌘/Ctrl + ↑↓）
  const [internal, setInternal] = useState(items);
  const justDraggedRef = useRef(false);
  const dataRef = useRefObject({
    items,
    internal,
  });

  const sensors = useSensors(
    useSensor(TouchSensor),
    useSensor(PointerSensor, {
      activationConstraint: {
        delay: 200, // 按住200ms才触发拖拽
        tolerance: 5, // 鼠标/手指移动超过5px才触发
      },
    }),
  );

  const handleDragEnd = useCallback(({ active, over }: DragEndEvent) => {
    if (!over || active.id === over.id) return;
    justDraggedRef.current = true;
    // 修复拖拽停止后没有触发 clickCapture 的问题
    setTimeout(() => {
      justDraggedRef.current = false;
    }, 30);
    const oldIndex = dataRef.current.items.findIndex((i) => i.id === active.id);
    const newIndex = dataRef.current.items.findIndex((i) => i.id === over.id);
    const reordered = arrayMove(dataRef.current.internal, oldIndex, newIndex);
    setInternal(reordered);
    onOrderChange(reordered);
  }, []);

  // 修复拖拽后松开触发点击事件问题
  // 经过观察是先 dragEnd 再 capture，但是有时它不触发 capture 啊
  // FIXME: 怎么突然不触发了，难道是 nextjs 切换到 vite 导致的？这能影响到吗？
  // 现在 click 貌似自然就不触发了，但是 Link 也就是 a 标签还是会触发
  const handleClickCapture = useCallback((e: any) => {
    if (justDraggedRef.current) {
      e.preventDefault();
      e.stopPropagation();
      justDraggedRef.current = false;
    }
  }, []);

  useEffect(() => setInternal(items), [items]);

  const ids = useMemo(() => items.map((val) => val.id), [items]);

  return (
    <DndContext
      sensors={sensors}
      onDragEnd={handleDragEnd}
      collisionDetection={closestCenter}
      modifiers={[restrictToWindowEdges]}
    >
      <SortableContext items={ids} strategy={rectSortingStrategy}>
        <div className={className} onClickCapture={handleClickCapture}>
          {internal.map((item, index) => (
            <SortableElement key={item.id} index={index} item={item} render={renderItem as any} />
          ))}
        </div>
      </SortableContext>
    </DndContext>
  );
}

export const SortableGridList = memo(SortableGridListInner) as typeof SortableGridListInner;
