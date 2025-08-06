import React, { useState, useCallback, useRef } from "react";

export interface TextPart {
  type: "text";
  content: string;
}

export interface ToolCallPart {
  type: "tool_call";
  id: string;
  tool_name: string;
  instruction: string;
  status: "starting" | "partial" | "complete" | "executing" | "completed" | "failed";
}

export type MessagePart = TextPart | ToolCallPart;

export interface Message {
  id: string;
  role: "user" | "assistant";
  parts: MessagePart[];
  timestamp: string;
}

export interface UseChatV2Options {
  api?: string;
  initialMessages?: Message[];
  classId: string;
  onToolCall?: (toolCall: ToolCall) => void;
}

export interface ToolCall {
  tool_name: string;
  instruction: string;
}

export interface UseChatV2Helpers {
  messages: Message[];
  input: string;
  setInput: React.Dispatch<React.SetStateAction<string>>;
  handleSubmit: (input: string) => Promise<void>;
  isLoading: boolean;
  stop: () => void;
  status: "ready" | "streaming" | "error";
}

export function useChatV2({
  api = "http://localhost:8000/chat-v2",
  initialMessages = [],
  classId,
  onToolCall,
}: UseChatV2Options): UseChatV2Helpers {
  const [messages, setMessages] = useState<Message[]>(initialMessages);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [status, setStatus] = useState<"ready" | "streaming" | "error">("ready");
  const abortControllerRef = useRef<AbortController | null>(null);

  // Update messages when initialMessages changes
  React.useEffect(() => {
    setMessages(initialMessages);
  }, [initialMessages]);

  const stop = useCallback(() => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
    }
    setIsLoading(false);
    setStatus("ready");
  }, []);

  const handleSubmit = useCallback(
    async (inputText: string) => {
      if (!inputText.trim() || isLoading) return;

      const userMessage: Message = {
        id: Date.now().toString(),
        role: "user",
        parts: [{ type: "text", content: inputText.trim() }],
        timestamp: new Date().toISOString(),
      };

      // Add user message immediately
      setMessages((prev) => [...prev, userMessage]);
      setInput("");
      setIsLoading(true);
      setStatus("streaming");

      // Create assistant message placeholder
      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        parts: [],
        timestamp: new Date().toISOString(),
      };

      setMessages((prev) => [...prev, assistantMessage]);

      try {
        // Create abort controller for this request
        abortControllerRef.current = new AbortController();

        const response = await fetch(api, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            messages: [...messages, userMessage].map((msg) => ({
              role: msg.role,
              content: msg.parts.map(part => 
                part.type === "text" ? part.content : ""
              ).join("").trim(),
            })),
            class_id: classId,
          }),
          signal: abortControllerRef.current.signal,
        });

        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }

        const reader = response.body?.getReader();
        if (!reader) {
          throw new Error("No response body");
        }

        const decoder = new TextDecoder();
        let buffer = "";

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;

          const chunk = decoder.decode(value, { stream: true });
          buffer += chunk;

          // Process complete JSON lines
          const lines = buffer.split('\n');
          buffer = lines.pop() || ""; // Keep incomplete line in buffer

          for (const line of lines) {
            if (line.trim()) {
              try {
                const jsonChunk = JSON.parse(line);
                console.log("Received chunk:", jsonChunk);
                
                if (jsonChunk.type === "parts_update") {
                  // Update the assistant message with new parts
                  setMessages((prev) =>
                    prev.map((msg) => {
                      if (msg.id === assistantMessage.id) {
                        return { ...msg, parts: jsonChunk.parts };
                      }
                      return msg;
                    })
                  );
                  
                  // Check for completed tool calls (now handled by backend)
                  const completedToolCalls = jsonChunk.parts.filter(
                    (part: any) => part.type === "tool_call" && part.status === "completed"
                  );
                  
                  for (const toolCall of completedToolCalls) {
                    if (onToolCall) {
                      onToolCall({
                        tool_name: toolCall.tool_name,
                        instruction: toolCall.instruction || ""
                      });
                    }
                  }
                }
              } catch (error) {
                console.error("Failed to parse JSON chunk:", line, error);
              }
            }
          }
        }

        setStatus("ready");
      } catch (error) {
        if (error instanceof Error && error.name === "AbortError") {
          // Request was aborted, don't show error
          return;
        }

        console.error("Chat error:", error);
        setStatus("error");

        // Add error message
        const errorMessage: Message = {
          id: (Date.now() + 2).toString(),
          role: "assistant",
          parts: [{ 
            type: "text", 
            content: "I'm sorry, I encountered an error. Please try again." 
          }],
          timestamp: new Date().toISOString(),
        };

        setMessages((prev) => [...prev.slice(0, -1), errorMessage]);
      } finally {
        setIsLoading(false);
        abortControllerRef.current = null;
      }
    },
    [api, messages, isLoading, classId, onToolCall]
  );

  return {
    messages,
    input,
    setInput,
    handleSubmit,
    isLoading,
    stop,
    status,
  };
}