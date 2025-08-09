import { type ImgHTMLAttributes, memo, type RefObject, useCallback, useRef, useState } from "react";
import { useDOMVisibility } from "@/hooks/use-dom-visibility.ts";
import { blurHashToDataURL } from "@/lib/blurhash.ts";

interface ImageProps extends ImgHTMLAttributes<HTMLImageElement> {
  src: string;
  blurhash: string;
}

// 由一个全局的 useDOMVisibility hook 提供支持，支持在 blurhash 与真实 url 直接切换。
export const BlurImage = memo(({ src, blurhash, ...rest }: ImageProps) => {
  // 经过测试：blurHashToDataURL 的解码速度大概在 1ms 左右，性能上没啥大问题
  const [url, setUrl] = useState(() => {
    try {
      if (!blurhash) return undefined;
      return blurHashToDataURL(blurhash);
    } catch {
      console.warn("Invalid blurhash:", blurhash);
      return undefined;
    }
  });
  const versionRef = useRef(0);

  const loadRealImage = useCallback(() => {
    if (!src) setUrl(undefined);
    versionRef.current++;
    const currentVersion = versionRef.current;
    const img = new Image();
    img.onload = () => {
      if (versionRef.current !== currentVersion) return;
      setUrl(src);
    };
    img.src = src;
  }, [src]);

  // 因为 callback 可变，所以 src 变化时，会自动更新，毕竟如果已经在视界添加订阅，应该会直接触发。
  const ref = useDOMVisibility(loadRealImage);

  return (
    <img ref={ref as RefObject<HTMLImageElement>} crossOrigin="anonymous" src={url} alt="" loading="lazy" {...rest} />
  );
});
