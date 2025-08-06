import React from "react";
import { Markdown } from "./Markdown";
import { ToolCall } from "./ToolCall";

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

export interface MessageType {
  id: string;
  role: "user" | "assistant";
  parts: MessagePart[];
  timestamp: string;
}

interface MessageProps {
  message: MessageType;
}

const PureMessage = ({ message }: MessageProps) => {
  console.log("Rendering message:", message.id, "with parts:", message.parts);
  
  return (
    <div
      className={`${
        message.role === "user"
          ? "w-fit max-w-[80%] self-end bg-gray-200 px-3 py-2"
          : "w-full"
      } flex flex-col gap-2 rounded-xl`}
    >
      {/* Render each part in the message */}
      {message.parts.map((part, index) => {
        console.log("Rendering part:", index, part);
        if (part.type === "text") {
          return part.content ? (
            <Markdown key={index}>{part.content}</Markdown>
          ) : null;
        } else if (part.type === "tool_call") {
          return (
            <ToolCall
              key={part.id}
              id={part.id}
              toolName={part.tool_name}
              instruction={part.instruction}
              status={part.status}
            />
          );
        }
        return null;
      })}
      
      {message.timestamp && (
        <div className="text-xs text-gray-500 mt-1">
          {new Date(message.timestamp).toLocaleTimeString()}
        </div>
      )}
    </div>
  );
};

// Temporarily disable memo to test if it's causing the issue
export const Message = PureMessage;
