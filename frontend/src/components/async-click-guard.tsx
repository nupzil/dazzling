import { forwardRef, type HTMLAttributes, type JSX, type ReactNode, useState } from "react";

interface AsyncClickGuardProps extends Omit<HTMLAttributes<HTMLElement>, "onClick"> {
  // 这里只支持普通元素就不支持 loading 属性了
  as?: keyof JSX.IntrinsicElements; // 'button', 'div', 'a' 等
  onClick?: (ev: MouseEvent) => void | Promise<void>;
  // 支持 disabled 的元素会自动设置，不支持的它自己会忽略
  disabled?: boolean;
  type?: HTMLButtonElement["type"];
  className?: string;
  children?: ReactNode;
}

export const AsyncClickGuard = forwardRef<HTMLElement, AsyncClickGuardProps>(
  ({ as = "button", onClick, disabled, children, ...rest }, ref) => {
    const [internalLoading, setInternalLoading] = useState(false);

    const handleClick = async (ev: MouseEvent) => {
      if (internalLoading) return;

      const result = onClick?.(ev);
      if (result instanceof Promise) {
        setInternalLoading(true);
        try {
          await result;
        } finally {
          setInternalLoading(false);
        }
      }
    };

    const Element = as as any; // 强转 TS 类型，as prop 控制元素类型

    return (
      <Element ref={ref} onClick={handleClick} disabled={disabled || internalLoading} {...rest}>
        {children}
      </Element>
    );
  },
);
