import { motion, useAnimationControls } from "framer-motion";
import { HeartIcon } from "lucide-react";
import { type MouseEvent, type MouseEventHandler, useEffect, useRef, useState } from "react";
import { cn } from "@/lib/utils.ts";

interface AnimatedStarProps {
  isFav: boolean;
  className?: string;
  iconClassName?: string;
  onClick?: MouseEventHandler<HTMLDivElement>;
}

export const AnimatedStar = ({ isFav, className, onClick, iconClassName }: AnimatedStarProps) => {
  const prevRef = useRef(isFav);
  const [localFav, setLocalFav] = useState(isFav);
  const controls = useAnimationControls();

  const handleClick = (ev: MouseEvent<HTMLDivElement>) => {
    setLocalFav((prev) => !prev);
    onClick?.(ev);
  };

  useEffect(() => {
    setLocalFav(isFav);
    prevRef.current = isFav;
  }, [isFav]);

  useEffect(() => {
    if (localFav === prevRef.current) return;

    const isNowFav = localFav;

    controls.start({
      scale: isNowFav ? [1, 1.4, 1] : [1, 0.75, 1],
      opacity: isNowFav ? [0.8, 1] : [1, 0.6, 1],
      transition: { duration: 0.3 },
    });

    // 记录本次动画方向
    prevRef.current = localFav;
  }, [localFav]);

  /* 添加了动画，inline-flex 后高度增加了，但是明明控制台看内部的 div 的高度是 24 没错 */
  return (
    <div className={cn("inline-flex", className)}>
      <motion.div animate={controls} onClick={handleClick}>
        <HeartIcon
          className={cn(
            "w-6 h-6 cursor-pointer transition-colors duration-300",
            iconClassName,
            localFav ? "fill-red-500 text-red-500" : "",
          )}
        />
      </motion.div>
    </div>
  );
};
