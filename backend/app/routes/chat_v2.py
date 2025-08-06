from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from typing import List, Any, Dict, Optional
import ollama
from pydantic import BaseModel
import json
import re
import time
from sqlmodel import Session, select
from datetime import datetime
from ..database import engine
from ..models import Activity, Classroom
from .activity import activity_storage
from .tool_executor import execute_tool

router = APIRouter()


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    class_id: str


class TextPart:
    def __init__(self, content: str = ""):
        self.type = "text"
        self.content = content

    def to_dict(self):
        return {"type": self.type, "content": self.content}


class ToolCallPart:
    def __init__(
        self,
        id: str,
        tool_name: str = "",
        instruction: str = "",
        status: str = "starting",
    ):
        self.type = "tool_call"
        self.id = id
        self.tool_name = tool_name
        self.instruction = instruction
        self.status = status

    def to_dict(self):
        return {
            "type": self.type,
            "id": self.id,
            "tool_name": self.tool_name,
            "instruction": self.instruction,
            "status": self.status,
        }


def detect_tool_call_patterns(text: str):
    """Detect tool call start patterns and return position"""
    xml_pos = text.find("<tool_call>")
    malformed_pos = text.find(
        "```tool_call>"
    )  # Check more specific pattern first
    md_pos = text.find("```tool_call")

    # If malformed pattern found, ignore the regular md pattern at same position
    if malformed_pos != -1 and md_pos == malformed_pos:
        md_pos = -1

    positions = [pos for pos in [xml_pos, md_pos, malformed_pos] if pos != -1]

    if positions:
        return min(positions)
    return -1


def parse_tool_call_content(content: str):
    """Parse tool call content to extract tool_name and instruction"""
    tool_name = ""
    instruction = ""

    # Try to extract tool name
    tool_name_match = re.search(
        r"<tool_name>([^<]*?)(?:</tool_name>|$)", content, re.DOTALL
    )
    if tool_name_match:
        tool_name = tool_name_match.group(1).strip()

    # Try to extract instruction
    instruction_match = re.search(
        r"<instruction>(.*?)(?:</instruction>|$)", content, re.DOTALL
    )
    if instruction_match:
        instruction = instruction_match.group(1).strip()

    return tool_name, instruction


def is_tool_call_complete(content: str):
    """Check if tool call XML is complete"""
    if content.startswith("<tool_call>"):
        return "</tool_call>" in content
    elif content.startswith("```tool_call>"):
        # Handle malformed pattern - treat as XML after the >
        return "</tool_call>" in content
    elif content.startswith("```tool_call"):
        return content.count("```") >= 2
    return False


def load_activity_messages(class_id: str) -> List[Dict[str, Any]]:
    """Load existing messages from the first activity in the classroom"""
    try:
        with Session(engine) as session:
            # Get the first activity for this classroom
            activities = session.exec(
                select(Activity)
                .where(Activity.classroom_id == int(class_id))
                .limit(1)
            ).all()
            
            if activities and activities[0].messages:
                return activities[0].messages
            
            return []
    except Exception as e:
        print(f"Failed to load messages: {str(e)}")
        return []


def save_activity_messages(class_id: str, messages: List[Dict[str, Any]]):
    """Save messages to the first activity in the classroom"""
    try:
        with Session(engine) as session:
            # Get the first activity for this classroom
            activities = session.exec(
                select(Activity)
                .where(Activity.classroom_id == int(class_id))
                .limit(1)
            ).all()
            
            if activities:
                activity = activities[0]
                activity.messages = messages
                activity.updated_at = datetime.now()
                session.add(activity)
                session.commit()
                print(f"Saved {len(messages)} messages to activity {activity.id}")
            else:
                print(f"No activity found for classroom {class_id}, cannot save messages")
    except Exception as e:
        print(f"Failed to save messages: {str(e)}")


def get_tool_call_end_position(content: str, start_pos: int):
    """Get the end position of a complete tool call"""
    tool_call_content = content[start_pos:]

    if tool_call_content.startswith("<tool_call>"):
        end_pos = content.find("</tool_call>", start_pos)
        if end_pos != -1:
            return end_pos + len("</tool_call>")
    elif tool_call_content.startswith("```tool_call>"):
        # Handle malformed pattern - look for </tool_call>
        end_pos = content.find("</tool_call>", start_pos)
        if end_pos != -1:
            return end_pos + len("</tool_call>")
    elif tool_call_content.startswith("```tool_call"):
        # Count ``` occurrences
        backtick_count = 0
        pos = start_pos
        while pos < len(content):
            if content[pos : pos + 3] == "```":
                backtick_count += 1
                if backtick_count == 2:  # Found closing ```
                    return pos + 3
                pos += 3
            else:
                pos += 1

    return -1


def stream_chat_v2(messages: List[ChatMessage], class_id: str):
    """New streaming implementation with proper parts management and message persistence"""

    # Add system prompt
    system_prompt = ChatMessage(
        role="system",
        content="""You are an AI tutor assistant that can help create and modify learning activities. You have access to the following tool:

**Available Tool:**
- `edit_activity`: Create or modify a learning activity based on your instruction. This tool will regenerate the entire activity HTML according to your specification.

**Tool Usage Format:**
When you need to use a tool, output it in this EXACT XML format (copy this exactly):

<tool_call>
<tool_name>edit_activity</tool_name>
<instruction>Your detailed instruction for creating or modifying the learning activity</instruction>
</tool_call>

**CRITICAL Rules:**
1. NEVER wrap tool calls in markdown code blocks (```)
2. NEVER use ```tool_call - this is wrong format
3. ALWAYS use <tool_call> with angle brackets
4. Tool calls should appear naturally in your response flow
5. Only use when user requests activity creation/modification
6. For general tutoring questions, respond normally without tools
7. Be detailed in your instruction - describe the type of activity, content, interactivity, and any specific requirements

**Example of CORRECT usage:**
I'll create that math quiz for you.

<tool_call>
<tool_name>edit_activity</tool_name>
<instruction>Create an interactive 8th grade algebra quiz with 5 questions about solving linear equations. Include multiple choice questions with immediate feedback when answers are selected. Make it visually engaging with a clean design using cards for each question. Add a score counter and congratulatory message when completed.</instruction>
</tool_call>

The quiz is being generated and will appear in the activity panel!""",
    )

    # Prepare messages for ollama
    ollama_messages = [system_prompt] + messages
    ollama_messages_dict = [
        {"role": msg.role, "content": msg.content} for msg in ollama_messages
    ]

    # Start streaming
    stream = ollama.chat(
        messages=ollama_messages_dict,
        model="hf.co/13point5/gemma3n-classlm-gguf:latest",
        # model="gemma3n:e4b",
        stream=True,
    )

    # State management
    accumulated_content = ""
    parts = []
    current_tool_call = None
    processed_up_to = (
        0  # Track how much content we've already processed into parts
    )
    processed_tool_calls = (
        []
    )  # Track positions of tool calls we've already processed

    for chunk in stream:
        content = chunk.message.content
        accumulated_content += content

        # Check if we're in the middle of a tool call
        if current_tool_call is not None:
            # We're inside a tool call, check if it's complete
            tool_call_start_pos = current_tool_call["start_pos"]
            tool_call_content = accumulated_content[tool_call_start_pos:]

            if is_tool_call_complete(tool_call_content):
                # Tool call is complete
                tool_call_end_pos = get_tool_call_end_position(
                    accumulated_content, tool_call_start_pos
                )
                complete_tool_call_content = accumulated_content[
                    tool_call_start_pos:tool_call_end_pos
                ]

                # Parse the complete tool call
                tool_name, instruction = parse_tool_call_content(
                    complete_tool_call_content
                )

                # Update the tool call part
                tool_call_part = current_tool_call["part"]
                tool_call_part.tool_name = tool_name
                tool_call_part.instruction = instruction
                tool_call_part.status = "complete"

                print(f"Tool call completed: {tool_name}, {instruction}")

                # Send updated parts with complete status
                yield json.dumps(
                    {
                        "type": "parts_update",
                        "parts": [part.to_dict() for part in parts],
                    }
                ) + "\n"

                # Execute the tool
                tool_call_part.status = "executing"
                yield json.dumps(
                    {
                        "type": "parts_update",
                        "parts": [part.to_dict() for part in parts],
                    }
                ) + "\n"

                execution_result = execute_tool(
                    tool_name, instruction, class_id
                )
                print(f"Tool execution result: {execution_result}")

                # Update status based on execution result
                if execution_result.get("success"):
                    tool_call_part.status = "completed"
                else:
                    tool_call_part.status = "failed"
                    print(
                        f"Tool execution failed: {execution_result.get('error')}"
                    )

                yield json.dumps(
                    {
                        "type": "parts_update",
                        "parts": [part.to_dict() for part in parts],
                    }
                ) + "\n"

                # Update processed position
                processed_up_to = tool_call_end_pos

                # Check if there's content after the tool call
                remaining_content = accumulated_content[tool_call_end_pos:]
                if remaining_content:
                    # Add new text part for content after tool call
                    new_text_part = TextPart(remaining_content)
                    parts.append(new_text_part)

                    yield json.dumps(
                        {
                            "type": "parts_update",
                            "parts": [part.to_dict() for part in parts],
                        }
                    ) + "\n"

                current_tool_call = None
            else:
                # Tool call is still incomplete, update with current content
                tool_name, instruction = parse_tool_call_content(
                    tool_call_content
                )

                tool_call_part = current_tool_call["part"]
                if tool_name and tool_name != tool_call_part.tool_name:
                    tool_call_part.tool_name = tool_name
                    tool_call_part.status = "partial"

                    yield json.dumps(
                        {
                            "type": "parts_update",
                            "parts": [part.to_dict() for part in parts],
                        }
                    ) + "\n"

                if instruction and instruction != tool_call_part.instruction:
                    tool_call_part.instruction = instruction
                    tool_call_part.status = "partial"

                    yield json.dumps(
                        {
                            "type": "parts_update",
                            "parts": [part.to_dict() for part in parts],
                        }
                    ) + "\n"
        else:
            # Check for complete tool calls in the entire accumulated content
            tool_call_start_pos = detect_tool_call_patterns(accumulated_content)

            # Only process tool calls we haven't processed yet
            if (
                tool_call_start_pos != -1
                and tool_call_start_pos not in processed_tool_calls
            ):

                # Check if this tool call is complete
                tool_call_content = accumulated_content[tool_call_start_pos:]
                if is_tool_call_complete(tool_call_content):
                    # Process complete tool call immediately
                    processed_tool_calls.append(tool_call_start_pos)

                    tool_call_end_pos = get_tool_call_end_position(
                        accumulated_content, tool_call_start_pos
                    )
                    complete_tool_call_content = accumulated_content[
                        tool_call_start_pos:tool_call_end_pos
                    ]

                    # Parse the complete tool call
                    tool_name, instruction = parse_tool_call_content(
                        complete_tool_call_content
                    )

                    # Rebuild parts correctly by splitting at tool call boundaries
                    new_parts = []

                    # Add content before tool call (if any)
                    content_before = accumulated_content[:tool_call_start_pos]
                    if content_before:
                        new_parts.append(TextPart(content_before))

                    # Add tool call part
                    tool_call_id = f"tool_call_{int(time.time() * 1000)}"
                    tool_call_part = ToolCallPart(
                        tool_call_id, tool_name, instruction, "complete"
                    )
                    new_parts.append(tool_call_part)

                    # Add content after tool call (if any)
                    content_after = accumulated_content[tool_call_end_pos:]
                    if content_after:
                        new_parts.append(TextPart(content_after))

                    # Replace parts with clean version
                    parts = new_parts

                    # Update processed position to end of tool call
                    processed_up_to = tool_call_end_pos

                    # Send complete status first
                    yield json.dumps(
                        {
                            "type": "parts_update",
                            "parts": [part.to_dict() for part in parts],
                        }
                    ) + "\n"

                    # Execute the tool
                    tool_call_part.status = "executing"
                    yield json.dumps(
                        {
                            "type": "parts_update",
                            "parts": [part.to_dict() for part in parts],
                        }
                    ) + "\n"

                    execution_result = execute_tool(
                        tool_name, instruction, class_id
                    )
                    print(f"Tool execution result: {execution_result}")

                    # Update status based on execution result
                    if execution_result.get("success"):
                        tool_call_part.status = "completed"
                    else:
                        tool_call_part.status = "failed"
                        print(
                            f"Tool execution failed: {execution_result.get('error')}"
                        )

                    yield json.dumps(
                        {
                            "type": "parts_update",
                            "parts": [part.to_dict() for part in parts],
                        }
                    ) + "\n"
                else:
                    # Incomplete tool call found, setting up for streaming
                    # Mark as processed but set up streaming
                    processed_tool_calls.append(tool_call_start_pos)

                    # Clean up text parts to end before the tool call
                    # Rebuild parts correctly by splitting at tool call boundaries
                    new_parts = []

                    # Add content before tool call (if any)
                    content_before = accumulated_content[:tool_call_start_pos]
                    if content_before:
                        new_parts.append(TextPart(content_before))

                    # Create new tool call part
                    tool_call_id = f"tool_call_{int(time.time() * 1000)}"
                    tool_call_part = ToolCallPart(tool_call_id)
                    new_parts.append(tool_call_part)

                    # Replace parts with clean version
                    parts = new_parts

                    # Update processed position to tool call start
                    processed_up_to = tool_call_start_pos

                    current_tool_call = {
                        "part": tool_call_part,
                        "start_pos": tool_call_start_pos,
                    }

                    yield json.dumps(
                        {
                            "type": "parts_update",
                            "parts": [part.to_dict() for part in parts],
                        }
                    ) + "\n"
            else:
                # Normal text streaming - update the last text part or create new one
                new_content = accumulated_content[processed_up_to:]
                if new_content:
                    if parts and parts[-1].type == "text":
                        # Update existing text part
                        parts[-1].content += new_content
                    else:
                        # Create new text part
                        text_part = TextPart(new_content)
                        parts.append(text_part)

                    # Update processed position
                    processed_up_to = len(accumulated_content)

                    yield json.dumps(
                        {
                            "type": "parts_update",
                            "parts": [part.to_dict() for part in parts],
                        }
                    ) + "\n"

    # After streaming is complete, save the conversation to the database
    try:
        # Load existing messages from database
        existing_messages = load_activity_messages(class_id)
        
        # Add the new user message (last message in the request)
        if messages:
            latest_user_message = messages[-1]  # Get the last user message
            existing_messages.append({
                "role": latest_user_message.role,
                "content": latest_user_message.content,
                "timestamp": datetime.now().isoformat()
            })
        
        # Add the assistant response by reconstructing from parts
        assistant_content = ""
        for part in parts:
            if part.type == "text":
                assistant_content += part.content
            elif part.type == "tool_call":
                # Include tool calls in a structured way
                assistant_content += f"\n\n[Tool Call: {part.tool_name}]\nInstruction: {part.instruction}\nStatus: {part.status}\n"
        
        if assistant_content.strip():
            existing_messages.append({
                "role": "assistant",
                "content": assistant_content.strip(),
                "timestamp": datetime.now().isoformat()
            })
        
        # Save updated messages to database
        save_activity_messages(class_id, existing_messages)
        
    except Exception as e:
        print(f"Failed to save conversation: {str(e)}")


@router.post("/chat-v2")
async def chat_v2(request: ChatRequest):
    """New chat endpoint with parts-based streaming"""
    print(f"Received messages: {request.messages}")
    print(f"Class ID: {request.class_id}")

    response = StreamingResponse(
        stream_chat_v2(request.messages, request.class_id),
        media_type="text/plain",
    )
    response.headers["x-vercel-ai-data-stream"] = "v1"
    return response
