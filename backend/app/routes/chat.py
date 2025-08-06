from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse
from typing import List, Any
import ollama
from pydantic import BaseModel
import json
import re
import time

router = APIRouter()


def detect_tool_call_start(text: str):
    """Detect if text contains the start of a tool call"""
    return '<tool_call>' in text or '```tool_call' in text

def detect_tool_call_end(text: str):
    """Detect if text contains the end of a tool call"""
    # Handle both XML and markdown endings
    if '</tool_call>' in text:
        return True
    # Check for markdown code block ending after tool_call
    if '```tool_call' in text and text.count('```') >= 2:
        return True
    return False

def detect_partial_tool_call(text: str):
    """Detect partial or complete tool call and extract available parts"""
    # First try to extract from markdown code blocks
    code_block_pattern = r'```tool_call\s*\n(.*?)(?:\n```|$)'
    code_block_match = re.search(code_block_pattern, text, re.DOTALL)
    
    xml_content = ""
    if code_block_match:
        xml_content = code_block_match.group(1)
    else:
        # Try direct XML extraction
        xml_content = text
    
    # Check for tool name
    tool_name_pattern = r'<tool_name>([^<]*?)(?:</tool_name>|$)'
    tool_name_match = re.search(tool_name_pattern, xml_content, re.DOTALL)
    
    # Check for instruction
    instruction_pattern = r'<instruction>([^<]*?)(?:</instruction>|$)'
    instruction_match = re.search(instruction_pattern, xml_content, re.DOTALL)
    
    # Check if tool call is complete
    complete_pattern = r'<tool_name>([^<]+)</tool_name>\s*<instruction>([^<]+)</instruction>'
    complete_match = re.search(complete_pattern, xml_content, re.DOTALL)
    
    # Check if we have any tool call indicators
    has_tool_indicators = ('<tool_name>' in xml_content or 
                          '```tool_call' in text or 
                          '<tool_call>' in text)
    
    if complete_match:
        return {
            "status": "complete",
            "tool_name": complete_match.group(1).strip(),
            "instruction": complete_match.group(2).strip()
        }
    elif tool_name_match:
        tool_name = tool_name_match.group(1).strip()
        instruction = instruction_match.group(1).strip() if instruction_match else ""
        return {
            "status": "partial",
            "tool_name": tool_name,
            "instruction": instruction
        }
    elif has_tool_indicators:
        return {
            "status": "starting",
            "tool_name": "",
            "instruction": ""
        }
    
    return None


def filter_streaming_content(current_chunk: str, accumulated_content: str, is_tool_call: bool) -> str:
    """Filter out tool call XML and markdown artifacts from streaming content"""
    
    # If we're not in tool call mode, send content as-is
    if not is_tool_call:
        return current_chunk
    
    # More comprehensive patterns to catch all tool call artifacts
    tool_call_patterns = [
        r'```tool_call',  # Start of markdown code block
        r'```\s*$',  # End of code block
        r'tool_call\s*$',  # Standalone "tool_call" at end
        r'</?tool_call>?',  # XML tool call tags (complete or incomplete)
        r'</?tool_name>?',  # Tool name tags (complete or incomplete)
        r'</?instruction>?',  # Instruction tags (complete or incomplete)
        r'^\s*>\s*$',  # Stray > characters
        r'^\s*<\s*$',  # Stray < characters
        r'tool_name\s*$',  # Standalone "tool_name"
        r'instruction\s*$',  # Standalone "instruction"
    ]
    
    # Check if current chunk contains tool call artifacts
    chunk_has_artifacts = any(re.search(pattern, current_chunk, re.IGNORECASE) for pattern in tool_call_patterns)
    
    if chunk_has_artifacts:
        # More aggressive filtering
        filtered_chunk = current_chunk
        
        # Remove all tool call related content
        filtered_chunk = re.sub(r'```tool_call.*?$', '', filtered_chunk, flags=re.MULTILINE | re.DOTALL)
        filtered_chunk = re.sub(r'```\s*$', '', filtered_chunk, flags=re.MULTILINE)
        filtered_chunk = re.sub(r'tool_call\s*$', '', filtered_chunk, flags=re.IGNORECASE)
        filtered_chunk = re.sub(r'</?tool_call>?', '', filtered_chunk, flags=re.IGNORECASE)
        filtered_chunk = re.sub(r'</?tool_name>?', '', filtered_chunk, flags=re.IGNORECASE)
        filtered_chunk = re.sub(r'</?instruction>?', '', filtered_chunk, flags=re.IGNORECASE)
        filtered_chunk = re.sub(r'tool_name\s*$', '', filtered_chunk, flags=re.IGNORECASE)
        filtered_chunk = re.sub(r'instruction\s*$', '', filtered_chunk, flags=re.IGNORECASE)
        filtered_chunk = re.sub(r'^\s*>\s*$', '', filtered_chunk, flags=re.MULTILINE)
        filtered_chunk = re.sub(r'^\s*<\s*$', '', filtered_chunk, flags=re.MULTILINE)
        
        # Clean up but preserve intentional formatting
        filtered_chunk = re.sub(r'\n\s*\n\s*\n+', '\n\n', filtered_chunk)
        
        return filtered_chunk.strip() if filtered_chunk.strip() else ""
    
    return current_chunk


def extract_pre_tool_call_content(accumulated_content: str) -> str:
    """Extract content that appears before any tool call"""
    # Find the start of tool call (either markdown or XML)
    patterns = [
        r'```tool_call',
        r'<tool_call>',
        r'tool_call\s*$'
    ]
    
    earliest_match = len(accumulated_content)
    for pattern in patterns:
        match = re.search(pattern, accumulated_content, re.IGNORECASE)
        if match:
            earliest_match = min(earliest_match, match.start())
    
    if earliest_match < len(accumulated_content):
        pre_content = accumulated_content[:earliest_match].strip()
        # Remove any trailing "tool_call" text
        pre_content = re.sub(r'tool_call\s*$', '', pre_content, flags=re.IGNORECASE).strip()
        return pre_content
    
    return accumulated_content


def extract_post_tool_call_content(accumulated_content: str) -> str:
    """Extract content that appears after tool call completion"""
    # Find the end of tool call
    patterns = [
        r'</tool_call>\s*```',  # End of markdown block
        r'</tool_call>',        # End of XML
        r'```\s*\n'            # End of code block
    ]
    
    latest_match = -1
    for pattern in patterns:
        match = re.search(pattern, accumulated_content, re.IGNORECASE | re.DOTALL)
        if match:
            latest_match = max(latest_match, match.end())
    
    if latest_match > -1:
        post_content = accumulated_content[latest_match:].strip()
        # Clean any remaining artifacts
        post_content = re.sub(r'^```\s*', '', post_content)
        post_content = re.sub(r'</?tool_call>?', '', post_content, flags=re.IGNORECASE)
        post_content = re.sub(r'</?tool_name>?', '', post_content, flags=re.IGNORECASE)
        post_content = re.sub(r'</?instruction>?', '', post_content, flags=re.IGNORECASE)
        return post_content.strip()
    
    return ""


def stream_text(messages: List[Any], protocol: str = "text"):
    # Add system prompt with tool instructions
    system_prompt = {
        "role": "system",
        "content": """You are an AI tutor assistant that can help create and modify learning activities. You have access to the following tool:

**Available Tool:**
- `edit_activity`: Edit or create a learning activity based on instructions

**CRITICAL: Tool Usage Format**
When you need to use a tool, output it in this EXACT XML format (no code blocks, no extra text):

<tool_call>
<tool_name>edit_activity</tool_name>
<instruction>Your detailed instruction for editing/creating the activity</instruction>
</tool_call>

**CORRECT Examples:**

User: "Create a math quiz about fractions"
Assistant: I'll create a math quiz about fractions for you.

<tool_call>
<tool_name>edit_activity</tool_name>
<instruction>Create a math quiz about fractions with 10 multiple choice questions for grade 4 students, focusing on adding and subtracting fractions with like denominators</instruction>
</tool_call>

The quiz has been created and is ready for you to use!

**WRONG Examples (DO NOT DO THIS):**

❌ ```tool_call
<tool_name>edit_activity</tool_name>
<instruction>Create a quiz</instruction>
</tool_call>
```

❌ <tool_call>
<tool_name>edit_activity</tool_name>
<instruction>Create a quiz</instruction>
</tool_call>

❌ I'll use the tool:
<tool_call>
<tool_name>edit_activity</tool_name>
<instruction>Create a quiz</instruction>
</tool_call>
Here's what I did...

**Rules:**
1. NEVER wrap tool calls in markdown code blocks (```)
2. NEVER add extra explanatory text immediately before or after the XML
3. Tool calls should appear naturally in your response flow
4. Only use when user requests activity creation/modification
5. For general tutoring, respond normally without tools

**When to use edit_activity:**
- User asks to create/generate activities, quizzes, exercises
- User wants to modify existing activities
- User requests interactive learning content"""
    }
    
    # Prepend system prompt to messages
    messages_with_system = [system_prompt] + messages
    
    stream = ollama.chat(
        messages=messages_with_system,
        model="gemma3n:e4b",
        stream=True,
    )

    # When protocol is set to "text", you will send a stream of plain text chunks
    # https://ai-sdk.dev/docs/ai-sdk-ui/stream-protocol#text-stream-protocol

    if protocol == "text":
        accumulated_content = ""
        
        # Stream normally first, then process for tool calls at the end
        for chunk in stream:
            content = chunk.message.content
            accumulated_content += content
            
            # Stream content as it comes in
            yield json.dumps({"type": "text_delta", "content": content}) + "\n"
        
        # After streaming is complete, check if we need to clean up tool calls
        print(f"Final accumulated content: {repr(accumulated_content)}")
        
        # Check if there are any tool calls in the content
        has_tool_calls = ('<tool_call>' in accumulated_content or '```tool_call' in accumulated_content)
        
        if has_tool_calls:
            print("Tool calls detected, sending clean parts")
            
            # Send a message to clear previous content
            yield json.dumps({"type": "clear_and_replace"}) + "\n"
            
            # Process the complete content for tool calls
            processed_up_to = 0
            
            while processed_up_to < len(accumulated_content):
                remaining_content = accumulated_content[processed_up_to:]
                
                # Find the next tool call
                xml_pos = remaining_content.find('<tool_call>')
                md_pos = remaining_content.find('```tool_call')
                
                # Check if we have a complete tool call
                complete_tool_call = None
                tool_call_start = -1
                tool_call_end = -1
                
                if xml_pos != -1:
                    # Look for XML tool call end
                    xml_end = remaining_content.find('</tool_call>', xml_pos)
                    if xml_end != -1:
                        complete_tool_call = remaining_content[xml_pos:xml_end + len('</tool_call>')]
                        tool_call_start = processed_up_to + xml_pos
                        tool_call_end = processed_up_to + xml_end + len('</tool_call>')
                
                if not complete_tool_call and md_pos != -1:
                    # Look for markdown tool call end
                    search_start = md_pos
                    backtick_count = 0
                    pos = search_start
                    md_end = -1
                    
                    while pos < len(remaining_content):
                        if remaining_content[pos:pos+3] == '```':
                            backtick_count += 1
                            if backtick_count == 2:  # Found closing ```
                                md_end = pos
                                break
                            pos += 3
                        else:
                            pos += 1
                    
                    if md_end > md_pos:
                        complete_tool_call = remaining_content[md_pos:md_end + 3]
                        tool_call_start = processed_up_to + md_pos
                        tool_call_end = processed_up_to + md_end + 3
                
                if complete_tool_call:
                    print(f"Complete tool call detected: {tool_call_start} to {tool_call_end}")
                    
                    # Send text before tool call (preserve whitespace)
                    pre_tool_text = accumulated_content[processed_up_to:tool_call_start]
                    if pre_tool_text:
                        yield json.dumps({
                            "type": "text_part", 
                            "content": pre_tool_text
                        }) + "\n"
                    
                    # Parse and send tool call
                    tool_info = detect_partial_tool_call(complete_tool_call)
                    if tool_info:
                        current_tool_call_id = f"tool_call_{int(time.time() * 1000)}"
                        yield json.dumps({
                            "type": "tool_call",
                            "id": current_tool_call_id,
                            "tool_name": tool_info.get("tool_name", ""),
                            "instruction": tool_info.get("instruction", ""),
                            "status": "complete"
                        }) + "\n"
                    
                    # Continue processing after this tool call
                    processed_up_to = tool_call_end
                else:
                    # No more tool calls found - send remaining content as text
                    remaining_text = accumulated_content[processed_up_to:]
                    if remaining_text:
                        yield json.dumps({
                            "type": "text_part",
                            "content": remaining_text
                        }) + "\n"
                    break


class Request(BaseModel):
    messages: List[Any]


@router.post("/chat")
async def handle_chat_data(request: Request, protocol: str = Query("text")):
    messages = request.messages

    print(messages)

    response = StreamingResponse(stream_text(messages, protocol))
    response.headers["x-vercel-ai-data-stream"] = "v1"
    return response


@router.get("/activity/html")
async def get_activity_html():
    """Placeholder endpoint to fetch the latest activity HTML"""
    # This will be implemented later to return actual activity HTML
    return {
        "html": "<div class='activity'><h2>Sample Activity</h2><p>This is a placeholder activity content.</p></div>",
        "updated_at": "2025-01-01T00:00:00Z"
    }
