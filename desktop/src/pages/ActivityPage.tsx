import React, { useRef, useEffect, useState } from "react";
import { useParams } from "@tanstack/react-router";
import {
  ResizableHandle,
  ResizablePanel,
  ResizablePanelGroup,
} from "../components/ui/resizable";
import { useChatV2, Message as ChatMessage } from "../hooks/useChatV2";
import { ChatInput } from "../components/ChatInput";
import { Message } from "../components/Message";
import { ActivityPanel } from "../components/ActivityPanel";
import PageLayout from "../layouts/PageLayout";
import PageBreadcrumb from "../components/PageBreadcrumb";
import { useClassroom } from "../api";

interface StoredMessage {
  role: string;
  content: string;
  timestamp: string;
}

export default function ActivityPage() {
  const { id } = useParams({ from: "/classrooms/$id/activity" });
  const {
    data: classroom,
    isLoading: classroomLoading,
    error,
  } = useClassroom(id);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const [initialMessages, setInitialMessages] = useState<ChatMessage[]>([]);
  const [messagesLoaded, setMessagesLoaded] = useState(false);

  // Load existing messages from the backend
  useEffect(() => {
    const loadMessages = async () => {
      try {
        const response = await fetch(`http://localhost:8000/classrooms/${id}/messages`);
        if (response.ok) {
          const storedMessages: StoredMessage[] = await response.json();
          
          // Convert stored messages to ChatMessage format
          const chatMessages: ChatMessage[] = storedMessages.map((msg, index) => ({
            id: `stored_${index}`,
            role: msg.role as "user" | "assistant",
            parts: [{ type: "text" as const, content: msg.content }],
            timestamp: msg.timestamp,
          }));
          
          // If no stored messages, add the initial welcome message
          if (chatMessages.length === 0) {
            chatMessages.push({
              id: "initial",
              role: "assistant",
              parts: [{
                type: "text",
                content: "Hello! Welcome to the learning activity. I'm here to help you with any questions you might have about any subject. What would you like to learn about today?",
              }],
              timestamp: new Date().toISOString(),
            });
          }
          
          setInitialMessages(chatMessages);
        }
      } catch (error) {
        console.error("Failed to load messages:", error);
        // Fallback to initial welcome message
        setInitialMessages([{
          id: "initial",
          role: "assistant",
          parts: [{
            type: "text",
            content: "Hello! Welcome to the learning activity. I'm here to help you with any questions you might have about any subject. What would you like to learn about today?",
          }],
          timestamp: new Date().toISOString(),
        }]);
      } finally {
        setMessagesLoaded(true);
      }
    };

    if (id && !messagesLoaded) {
      loadMessages();
    }
  }, [id, messagesLoaded]);

  const { messages, input, setInput, handleSubmit, stop, status } = useChatV2({
    api: "http://localhost:8000/chat-v2",
    classId: id,
    initialMessages: initialMessages,
  });

  // Auto-scroll to bottom when new messages are added
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Create a custom submit handler that handles string input from ChatInput
  const handleChatSubmit = async (inputText: string) => {
    await handleSubmit(inputText);
  };

  if (classroomLoading || !messagesLoaded) {
    return (
      <PageLayout>
        <div className="flex items-center justify-center p-8">
          <div>Loading classroom...</div>
        </div>
      </PageLayout>
    );
  }

  if (error || !classroom) {
    return (
      <PageLayout>
        <div className="text-center">
          <h1 className="text-2xl font-bold text-gray-900">
            Classroom Not Found
          </h1>
          <p className="mt-2 text-gray-600">
            The classroom you&apos;re looking for doesn&apos;t exist.
          </p>
        </div>
      </PageLayout>
    );
  }

  const breadcrumbItems = [
    {
      label: "Classrooms",
      href: "/",
    },
    {
      label: classroom.name,
      href: `/classrooms/${id}`,
    },
    {
      label: "Activity",
      isCurrentPage: true,
    },
  ];

  const headerLeft = <PageBreadcrumb items={breadcrumbItems} />;

  return (
    <PageLayout headerLeft={headerLeft}>
      <div className="h-[calc(100vh-8rem)]">
        <ResizablePanelGroup direction="horizontal" className="h-full">
          {/* Chat Panel */}
          <ResizablePanel defaultSize={50} minSize={30}>
            <div className="mr-2 flex h-full flex-col rounded-lg border bg-white shadow-sm">
              {/* Messages Area */}
              <div
                ref={containerRef}
                className="flex min-h-0 flex-1 flex-col gap-4 overflow-y-auto p-6"
              >
                {messages.map((message) => (
                  <Message key={message.id} message={message} />
                ))}

                {status === "streaming" && (
                  <div className="text-muted-foreground flex items-center gap-2 text-sm">
                    <div className="border-primary h-4 w-4 animate-spin rounded-full border-2 border-t-transparent"></div>
                    Thinking...
                  </div>
                )}

                {/* Invisible element at the bottom for scrolling */}
                <div
                  ref={messagesEndRef}
                  className="min-h-[24px] min-w-[24px] shrink-0"
                />
              </div>

              {/* Input Area */}
              <div className="border-t bg-white p-6">
                <ChatInput
                  input={input}
                  setInput={setInput}
                  status={status}
                  onSubmit={handleChatSubmit}
                  onStop={stop}
                  disabled={false}
                />
              </div>
            </div>
          </ResizablePanel>

          {/* Resize Handle */}
          {/* <ResizableHandle withHandle /> */}
          <ResizableHandle className="hover:bg-border group relative bg-transparent transition-colors duration-200">
            <div className="bg-border/30 absolute inset-y-1/4 left-1/2 w-1 -translate-x-1/2 rounded-full opacity-0 group-hover:opacity-100" />
          </ResizableHandle>

          {/* Activity Panel */}
          <ResizablePanel defaultSize={50} minSize={30}>
            <ActivityPanel classId={id} />
          </ResizablePanel>
        </ResizablePanelGroup>
      </div>
    </PageLayout>
  );
}
