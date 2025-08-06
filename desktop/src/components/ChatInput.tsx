import React, {
  useRef,
  useEffect,
  useCallback,
  memo,
  type Dispatch,
  type SetStateAction,
} from "react";
import { ArrowUp, Square } from "lucide-react";
import { cn } from "@/utils/tailwind";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";

interface ChatInputProps {
  input: string;
  setInput: Dispatch<SetStateAction<string>>;
  status: "ready" | "submitted" | "streaming" | "error";
  onSubmit: (input: string) => void;
  onStop: () => void;
  className?: string;
  disabled?: boolean;
}

function PureChatInput({
  input,
  setInput,
  status,
  onSubmit,
  onStop,
  className,
  disabled = false,
}: ChatInputProps) {
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  // Auto-resize textarea
  const adjustHeight = useCallback(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
      textareaRef.current.style.height = `${
        textareaRef.current.scrollHeight + 2
      }px`;
    }
  }, []);

  // Reset textarea height
  const resetHeight = useCallback(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
      textareaRef.current.style.height = "24px";
    }
  }, []);

  // Adjust height when input changes
  useEffect(() => {
    adjustHeight();
  }, [input, adjustHeight]);

  const handleInput = useCallback(
    (event: React.ChangeEvent<HTMLTextAreaElement>) => {
      if (!disabled) {
        setInput(event.target.value);
      }
    },
    [setInput, disabled],
  );

  const handleSubmit = useCallback(() => {
    if (input?.trim() && !disabled) {
      onSubmit(input.trim());
      setInput("");
      resetHeight();
    }
  }, [input, onSubmit, setInput, resetHeight, disabled]);

  const handleStop = useCallback(() => {
    onStop();
  }, [onStop]);

  const handleKeyDown = useCallback(
    (event: React.KeyboardEvent<HTMLTextAreaElement>) => {
      if (
        event.key === "Enter" &&
        !event.shiftKey &&
        !event.nativeEvent.isComposing
      ) {
        event.preventDefault();
        handleSubmit();
      }
    },
    [handleSubmit],
  );

  return (
    <div
      className={cn(
        "border-input flex w-full flex-col gap-2 rounded-lg border p-4",
        className,
      )}
    >
      <Textarea
        ref={textareaRef}
        placeholder={disabled ? "Chat is disabled" : "Send a message..."}
        value={input || ""}
        onChange={handleInput}
        onKeyDown={handleKeyDown}
        disabled={disabled}
        className="md:text-md md:placeholder:text-md max-h-[200px] min-h-[24px] resize-none border-none bg-none p-0 shadow-none outline-none focus-visible:ring-0 focus-visible:ring-offset-0"
        rows={1}
        autoFocus={!disabled}
      />

      <div className="flex justify-end">
        {status === "submitted" || status === "streaming" ? (
          <StopButton onStop={handleStop} />
        ) : (
          <SendButton
            onSubmit={handleSubmit}
            disabled={
              !input?.trim() ||
              (status !== "ready" && status !== "error") ||
              disabled
            }
          />
        )}
      </div>
    </div>
  );
}

function PureStopButton({ onStop }: { onStop: () => void }) {
  return (
    <Button
      onClick={(event) => {
        event.preventDefault();
        onStop();
      }}
      size="icon"
    >
      <Square size={14} />
    </Button>
  );
}

const StopButton = memo(PureStopButton);

function PureSendButton({
  onSubmit,
  disabled,
}: {
  onSubmit: () => void;
  disabled: boolean;
}) {
  return (
    <Button
      onClick={(event) => {
        event.preventDefault();
        onSubmit();
      }}
      disabled={disabled}
      size="icon"
    >
      <ArrowUp size={14} />
    </Button>
  );
}

const SendButton = memo(PureSendButton, (prevProps, nextProps) => {
  return prevProps.disabled === nextProps.disabled;
});

export const ChatInput = memo(PureChatInput, (prevProps, nextProps) => {
  if (prevProps.input !== nextProps.input) return false;
  if (prevProps.status !== nextProps.status) return false;
  if (prevProps.disabled !== nextProps.disabled) return false;
  return true;
});
