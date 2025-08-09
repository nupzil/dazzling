import { type ChangeEvent, type FC, type InputHTMLAttributes, useEffect, useRef, useState } from "react";

type OmitParams = "value" | "onChange" | "onCompositionEnd" | "onCompositionStart" | "type";

interface Props extends Omit<InputHTMLAttributes<HTMLInputElement>, OmitParams> {
  defaultValue?: string;
  onSearch: (value: string) => void;
}

// 封装 onChange 触发搜索的操作，支持类似拼音的场景，只会在拼音完成后触发一次，未完成期间不会触发 onChange
// 主要 defaultValue 主要用于重置操作，它应该是初始值，一般是空字符串，在 onSearch 时需要修改它
// FIXME 目前操作 onSearch 触发，内部会 setInput 两次？一次再 useEffect 中
export const SearchInput: FC<Props> = ({ defaultValue = "", onSearch, ...rest }: Props) => {
  const [input, setInput] = useState(defaultValue);
  const compositionFlagRef = useRef(false);

  const onChange = (ev: ChangeEvent<HTMLInputElement>) => {
    setInput(ev.target.value.trim());
    if (compositionFlagRef.current === false) {
      onSearch(ev.target.value.trim());
    }
  };

  const onCompositionStart = () => {
    compositionFlagRef.current = true;
  };

  const onCompositionEnd = (ev: any) => {
    compositionFlagRef.current = false;
    onChange(ev as any);
  };

  // 外部可以通过 value 来重置内部的状态
  useEffect(() => {
    setInput(defaultValue);
  }, [defaultValue]);

  return (
    <input
      {...rest}
      type="text"
      value={input}
      onChange={onChange}
      onCompositionEnd={onCompositionEnd}
      onCompositionStart={onCompositionStart}
    />
  );
};
