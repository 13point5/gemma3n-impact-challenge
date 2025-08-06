import React from "react";

export interface ToolCallProps {
  id: string;
  toolName: string;
  instruction?: string;
  status: "starting" | "partial" | "complete" | "executing" | "completed" | "failed";
}

export const ToolCall: React.FC<ToolCallProps> = ({ 
  id,
  toolName, 
  instruction,
  status
}) => {
  const getStatusIcon = () => {
    switch (status) {
      case "starting":
      case "partial":
        return (
          <div className="h-4 w-4 animate-spin rounded-full border-2 border-blue-500 border-t-transparent"></div>
        );
      case "complete":
        return (
          <div className="h-4 w-4 rounded-full bg-blue-500 flex items-center justify-center">
            <svg className="h-2 w-2 text-white" fill="currentColor" viewBox="0 0 8 8">
              <path d="M6.564.75l-3.59 3.612-1.538-1.55L0 4.26l2.974 2.99L8 2.193z"/>
            </svg>
          </div>
        );
      case "executing":
        return (
          <div className="h-4 w-4 animate-spin rounded-full border-2 border-orange-500 border-t-transparent"></div>
        );
      case "completed":
        return (
          <div className="h-4 w-4 rounded-full bg-green-500 flex items-center justify-center">
            <svg className="h-2 w-2 text-white" fill="currentColor" viewBox="0 0 8 8">
              <path d="M6.564.75l-3.59 3.612-1.538-1.55L0 4.26l2.974 2.99L8 2.193z"/>
            </svg>
          </div>
        );
      case "failed":
        return (
          <div className="h-4 w-4 rounded-full bg-red-500 flex items-center justify-center">
            <svg className="h-2 w-2 text-white" fill="currentColor" viewBox="0 0 8 8">
              <path d="m1.41 0 5.66 5.66L5.66 7.07 0 1.41z"/>
              <path d="m5.66 0 1.41 1.41L1.41 7.07 0 5.66z"/>
            </svg>
          </div>
        );
    }
  };

  const getStatusText = () => {
    switch (status) {
      case "starting":
        return "Initializing tool call...";
      case "partial":
        return toolName ? `Preparing ${toolName}...` : "Loading tool...";
      case "complete":
        return `Tool call ready: ${toolName}`;
      case "executing":
        return `Executing ${toolName}...`;
      case "completed":
        return `Tool executed successfully: ${toolName}`;
      case "failed":
        return `Tool execution failed: ${toolName}`;
    }
  };

  return (
    <div className="border border-blue-200 rounded-lg p-4 bg-blue-50 my-2">
      <div className="flex items-center gap-2 mb-2">
        {getStatusIcon()}
        <span className="font-medium text-blue-800">
          {toolName || "Tool Call"}
        </span>
      </div>
      
      <div className="text-sm text-blue-600 mb-2">
        {getStatusText()}
      </div>
      
      {instruction && (status === "complete" || status === "executing" || status === "completed" || status === "failed") && (
        <div className="text-sm text-gray-600 bg-white rounded p-2 border">
          <strong>Instruction:</strong>
          <div className="mt-1">
            <span className="break-words">{instruction.length > 200 ? instruction.substring(0, 200) + "..." : instruction}</span>
          </div>
        </div>
      )}
    </div>
  );
};