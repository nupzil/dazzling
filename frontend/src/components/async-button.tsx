import { Loader2 } from "lucide-react";
import { type ComponentPropsWithoutRef, forwardRef, useState } from "react";
import { Button } from "@/components/ui/button";

type ButtonProps = ComponentPropsWithoutRef<typeof Button>;

interface AsyncButtonProps extends Omit<ButtonProps, "onClick"> {
  needLoading?: boolean;
  onClick?: (ev: MouseEvent) => void | Promise<void>;
}

export const AsyncButton = forwardRef<HTMLButtonElement, AsyncButtonProps>((props, ref) => {
  const { onClick, needLoading = false, ...rest } = props;
  const [loading, setLoading] = useState(false);

  const handleClick = async (ev: MouseEvent) => {
    if (loading) return;

    if (onClick) {
      const result = onClick(ev);

      if (result instanceof Promise) {
        setLoading(true);
        try {
          await result;
        } finally {
          setLoading(false);
        }
      }
    }
  };

  const isLoading = needLoading && loading;

  return (
    <Button ref={ref} {...rest} onClick={handleClick as any} disabled={rest.disabled || loading}>
      {isLoading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
      {props.children}
    </Button>
  );
});
