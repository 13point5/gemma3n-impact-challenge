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
  status: "starting" | "partial" | "complete" | "executing";
}

export type MessagePart = TextPart | ToolCallPart;

export interface Message {
  id: string;
  role: "user" | "assistant";
  parts: MessagePart[];
  timestamp: string;
}

export interface UseChatOptions {
  api?: string;
  initialMessages?: Message[];
  onToolCall?: (toolCall: ToolCall) => void;
}

export interface ToolCall {
  tool_name: string;
  instruction: string;
}

export interface UseChatHelpers {
  messages: Message[];
  input: string;
  setInput: React.Dispatch<React.SetStateAction<string>>;
  handleSubmit: (input: string) => Promise<void>;
  isLoading: boolean;
  stop: () => void;
  status: "ready" | "streaming" | "error";
  onToolCall?: (toolCall: ToolCall) => void;
}


// These functions are no longer needed since backend sends clean content
// Keeping minimal versions as safety fallbacks
function cleanToolCallArtifacts(content: string): string {
  return content; // Backend now sends clean content
}

function cleanContentFurther(content: string): string {
  return content; // Backend now sends clean content
}

export function useChat({
  api = "http://localhost:8000/chat",
  initialMessages = [],
  onToolCall,
}: UseChatOptions = {}): UseChatHelpers {
  const [messages, setMessages] = useState<Message[]>(initialMessages);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [status, setStatus] = useState<"ready" | "streaming" | "error">("ready");
  const abortControllerRef = useRef<AbortController | null>(null);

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
                
                if (jsonChunk.type === "text_delta") {
                  // Handle streaming text deltas - append to existing text part
                  setMessages((prev) =>
                    prev.map((msg) => {
                      if (msg.id === assistantMessage.id) {
                        const newParts = [...msg.parts];
                        const lastPartIndex = newParts.length - 1;
                        const lastPart = newParts[lastPartIndex];
                        
                        if (lastPart && lastPart.type === "text") {
                          // Append to existing text part
                          newParts[lastPartIndex] = {
                            ...lastPart,
                            content: lastPart.content + jsonChunk.content
                          };
                        } else {
                          // Create new text part
                          newParts.push({
                            type: "text",
                            content: jsonChunk.content
                          });
                        }
                        
                        return { ...msg, parts: newParts };
                      }
                      return msg;
                    })
                  );
                } else if (jsonChunk.type === "clear_and_replace") {
                  // Clear all existing parts to prepare for clean replacement
                  setMessages((prev) =>
                    prev.map((msg) => {
                      if (msg.id === assistantMessage.id) {
                        return { ...msg, parts: [] };
                      }
                      return msg;
                    })
                  );
                } else if (jsonChunk.type === "text_part") {
                  // Handle complete text parts - add as new parts (content has been cleared)
                  setMessages((prev) =>
                    prev.map((msg) => {
                      if (msg.id === assistantMessage.id) {
                        const newParts = [...msg.parts];
                        
                        // Add the clean text part
                        newParts.push({
                          type: "text",
                          content: jsonChunk.content
                        });
                        
                        return { ...msg, parts: newParts };
                      }
                      return msg;
                    })
                  );
                } else if (jsonChunk.type === "tool_call") {
                  // Update or create tool call part
                  setMessages((prev) =>
                    prev.map((msg) => {
                      if (msg.id === assistantMessage.id) {
                        const newParts = [...msg.parts];
                        const existingIndex = newParts.findIndex(
                          part => part.type === "tool_call" && part.id === jsonChunk.id
                        );
                        
                        const toolCallPart: ToolCallPart = {
                          type: "tool_call",
                          id: jsonChunk.id,
                          tool_name: jsonChunk.tool_name,
                          instruction: jsonChunk.instruction,
                          status: jsonChunk.status
                        };
                        
                        if (existingIndex >= 0) {
                          // Update existing tool call part
                          newParts[existingIndex] = toolCallPart;
                        } else {
                          // Add new tool call part
                          newParts.push(toolCallPart);
                        }
                        
                        return { ...msg, parts: newParts };
                      }
                      return msg;
                    })
                  );
                  
                  // Call onToolCall when tool call is complete
                  if (jsonChunk.status === "complete" && onToolCall) {
                    onToolCall({
                      tool_name: jsonChunk.tool_name,
                      instruction: jsonChunk.instruction
                    });
                  }
                }
              } catch (error) {
                console.error("Failed to parse JSON chunk:", line, error);
                // If JSON parsing fails, treat as text delta (should be rare now)
                if (line.trim()) {
                  setMessages((prev) =>
                    prev.map((msg) => {
                      if (msg.id === assistantMessage.id) {
                        const newParts = [...msg.parts];
                        const lastPartIndex = newParts.length - 1;
                        const lastPart = newParts[lastPartIndex];
                        
                        if (lastPart && lastPart.type === "text") {
                          newParts[lastPartIndex] = {
                            ...lastPart,
                            content: lastPart.content + line
                          };
                        } else {
                          newParts.push({
                            type: "text",
                            content: line
                          });
                        }
                        
                        return { ...msg, parts: newParts };
                      }
                      return msg;
                    })
                  );
                }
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
    [api, messages, isLoading]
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