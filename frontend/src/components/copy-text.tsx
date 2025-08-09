import { CheckIcon, CopyIcon } from "@radix-ui/react-icons";
import copy from "copy-to-clipboard";
import { memo, useState } from "react";

export const CopyText = memo(({ text }: { text: string }) => {
  const [ok, setOk] = useState(false);

  function handle() {
    if (copy(text)) {
      setOk(true);
      setTimeout(() => setOk(false), 4000);
    }
  }

  if (ok) {
    return <CheckIcon className="inline-block text-blue-600 w-4 h-4 " />;
  }
  return <CopyIcon onClick={handle} className="inline-block text-blue-600 cursor-pointer" />;
});
