import * as Dialog from "@radix-ui/react-dialog";
import { Loader2Icon, X } from "lucide-react";
import { type FC, memo, type ReactNode } from "react";
import { MODAL_OVERLAY_CLASS, MODAL_ROOT_CSS_CLASS } from "@/config/constants.ts";
import { cn } from "@/lib/utils.ts";

interface BaseDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  title: string;
  description?: string;
  children: ReactNode;
  className?: string;
}

export const BaseModal: FC<BaseDialogProps> = (props: BaseDialogProps) => {
  const { open, onOpenChange, title, description, children, className = "" } = props;

  return (
    <Dialog.Root open={open} onOpenChange={onOpenChange}>
      <Dialog.Portal>
        <Dialog.Overlay
          className={cn(
            MODAL_OVERLAY_CLASS,
            "fixed inset-0 z-40 bg-black/50 data-[state=open]:animate-in data-[state=closed]:animate-out data-[state=closed]:fade-out-0 data-[state=open]:fade-in-0",
          )}
        />
        <Dialog.Content
          aria-describedby={undefined}
          className={cn(
            MODAL_ROOT_CSS_CLASS,
            "fixed left-[50%] top-[33%] z-50 w-[95%] md:w-full  max-w-lg translate-x-[-50%] translate-y-[-33%] ",
            "rounded-lg border bg-white p-4 shadow-lg duration-200 data-[state=open]:animate-in data-[state=closed]:animate-out ",
            "data-[state=closed]:fade-out-0 data-[state=open]:fade-in-0 data-[state=closed]:zoom-out-95 data-[state=open]:zoom-in-95",
            className,
          )}
        >
          <Dialog.Title className="text-lg font-semibold text-gray-900">{title}</Dialog.Title>
          {description && <Dialog.Description className="mt-1 text-sm text-gray-500">{description}</Dialog.Description>}
          <div className="mt-4">{children}</div>
          <Dialog.Close asChild>
            <button
              type="button"
              className="cursor-pointer absolute right-4 top-4 inline-flex h-6 w-6 items-center justify-center rounded-full text-gray-500 hover:bg-gray-100 focus:outline-none"
              aria-label="Close"
            >
              <X className="h-4 w-4" />
            </button>
          </Dialog.Close>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
};

interface BaseModalFooterProps {
  onCancel: () => void;
  isSubmitting: boolean;
  children?: ReactNode;
  disabled?: boolean;
  onSubmit?: () => Promise<void> | void;
}

export const BaseModalFooter = memo((props: BaseModalFooterProps) => {
  const { onCancel, disabled, isSubmitting, onSubmit, children } = props;
  return (
    <div className="pt-4 flex justify-end gap-2">
      <button
        type="button"
        onClick={onCancel}
        className="cursor-pointer rounded-md px-3 py-1.5 !text-sm font-medium text-gray-700 hover:bg-gray-100"
      >
        取消
      </button>
      <button
        type="submit"
        onClick={onSubmit}
        disabled={disabled || isSubmitting}
        className="cursor-pointer inline-flex items-center gap-1 rounded-md bg-primary px-3 py-1.5 !text-sm font-medium text-white hover:bg-primary/90
                disabled:cursor-not-allowed disabled:bg-gray-400 disabled:text-white/70 disabled:hover:bg-gray-400"
      >
        {isSubmitting && <Loader2Icon className="animate-spin w-4 h-4" />}
        {children}
      </button>
    </div>
  );
});
