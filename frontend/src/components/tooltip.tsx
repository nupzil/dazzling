import { memo, type ReactNode } from "react";
import { Tooltip, TooltipContent, TooltipTrigger } from "./ui/tooltip";

interface SimpleTooltipProps {
  tip: string;
  children: ReactNode;
}
export const SimpleTooltip = memo(({ tip, children }: SimpleTooltipProps) => {
  return (
    <Tooltip>
      <TooltipTrigger asChild>{children}</TooltipTrigger>
      <TooltipContent>
        <p>{tip}</p>
      </TooltipContent>
    </Tooltip>
  );
});
