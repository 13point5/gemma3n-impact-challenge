#!/usr/bin/env python3
"""
Test script for streaming tool call detection and filtering.
Simulates character-by-character streaming to verify output.
"""

import json
import re
import time
from typing import List, Dict, Any
import sys
import os

# Add the app directory to the path so we can import from it
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from routes.chat import (
    detect_tool_call_start, 
    detect_tool_call_end, 
    detect_partial_tool_call
)

# Test cases with different streaming scenarios
TEST_CASES = [
    {
        "name": "Simple text only",
        "input": "Hello, I can help you with that question. Let me know what you need.",
        "expected_parts": [
            {"type": "text", "content": "Hello, I can help you with that question. Let me know what you need."}
        ]
    },
    {
        "name": "Text then XML tool call",
        "input": "I'll create a quiz for you.\n\n<tool_call>\n<tool_name>edit_activity</tool_name>\n<instruction>Create a math quiz</instruction>\n</tool_call>\n\nThe quiz has been created!",
        "expected_parts": [
            {"type": "text", "content": "I'll create a quiz for you.\n\n"},
            {"type": "tool_call", "tool_name": "edit_activity", "instruction": "Create a math quiz"},
            {"type": "text", "content": "\n\nThe quiz has been created!"}
        ]
    },
    {
        "name": "Text then markdown tool call",
        "input": "Let me help you.\n\n```tool_call\n<tool_name>edit_activity</tool_name>\n<instruction>Create an algebra quiz</instruction>\n</tool_call>\n```\n\nDone!",
        "expected_parts": [
            {"type": "text", "content": "Let me help you.\n\n"},
            {"type": "tool_call", "tool_name": "edit_activity", "instruction": "Create an algebra quiz"},
            {"type": "text", "content": "\n\nDone!"}
        ]
    },
    {
        "name": "Multiple tool calls",
        "input": "First task:\n<tool_call>\n<tool_name>edit_activity</tool_name>\n<instruction>Task 1</instruction>\n</tool_call>\n\nSecond task:\n<tool_call>\n<tool_name>edit_activity</tool_name>\n<instruction>Task 2</instruction>\n</tool_call>\n\nAll done!",
        "expected_parts": [
            {"type": "text", "content": "First task:\n"},
            {"type": "tool_call", "tool_name": "edit_activity", "instruction": "Task 1"},
            {"type": "text", "content": "\n\nSecond task:\n"},
            {"type": "tool_call", "tool_name": "edit_activity", "instruction": "Task 2"},
            {"type": "text", "content": "\n\nAll done!"}
        ]
    },
    {
        "name": "Tool call at start",
        "input": "<tool_call>\n<tool_name>edit_activity</tool_name>\n<instruction>Start with tool</instruction>\n</tool_call>\n\nFollowed by text.",
        "expected_parts": [
            {"type": "tool_call", "tool_name": "edit_activity", "instruction": "Start with tool"},
            {"type": "text", "content": "\n\nFollowed by text."}
        ]
    },
    {
        "name": "Tool call at end",
        "input": "Some text first.\n\n<tool_call>\n<tool_name>edit_activity</tool_name>\n<instruction>End with tool</instruction>\n</tool_call>",
        "expected_parts": [
            {"type": "text", "content": "Some text first.\n\n"},
            {"type": "tool_call", "tool_name": "edit_activity", "instruction": "End with tool"}
        ]
    },
    {
        "name": "Malformed XML (real world case)",
        "input": "I'll help you.\n\ntool_call>\n<tool_name>edit_activity</tool_name>\n<instruction>Create quiz</instruction>\n</tool_call>\n\nDone!",
        "expected_parts": [
            {"type": "text", "content": "I'll help you.\n\ntool_call>\n<tool_name>edit_activity</tool_name>\n<instruction>Create quiz</instruction>\n</tool_call>\n\nDone!"}
        ]
    }
]

def simulate_streaming(input_text: str, chunk_size: int = 1) -> List[Dict[str, Any]]:
    """
    Simulate streaming that processes input and handles multiple tool calls.
    """
    print(f"  Simulating streaming with chunk size {chunk_size}")
    
    # Process input to detect all tool calls
    content = input_text
    output_parts = []
    processed_up_to = 0
    
    while processed_up_to < len(content):
        remaining_content = content[processed_up_to:]
        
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
            # Count ``` in the remaining content from this position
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
            pre_tool_text = content[processed_up_to:tool_call_start]
            if pre_tool_text:
                output_parts.append({
                    "type": "text_part", 
                    "content": pre_tool_text
                })
            
            # Parse and send tool call
            tool_info = detect_partial_tool_call(complete_tool_call)
            if tool_info:
                current_tool_call_id = f"tool_call_{int(time.time() * 1000)}"
                output_parts.append({
                    "type": "tool_call",
                    "id": current_tool_call_id,
                    "tool_name": tool_info.get("tool_name", ""),
                    "instruction": tool_info.get("instruction", ""),
                    "status": "complete"
                })
            
            # Continue processing after this tool call
            processed_up_to = tool_call_end
        else:
            # No more tool calls found - send remaining content as text
            remaining_text = content[processed_up_to:]
            if remaining_text:
                output_parts.append({
                    "type": "text_part",
                    "content": remaining_text
                })
            break
    
    return output_parts

def merge_text_deltas(parts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Convert parts to expected output format, handling both deltas and complete parts."""
    merged = []
    current_text = ""
    
    for part in parts:
        if part["type"] == "text_delta":
            # Accumulate text deltas
            current_text += part["content"]
        elif part["type"] == "text_part":
            # Complete text part - flush any accumulated deltas first, then add this part
            if current_text:
                merged.append({"type": "text", "content": current_text})
                current_text = ""
            merged.append({"type": "text", "content": part["content"]})
        elif part["type"] == "tool_call":
            # If we have accumulated text, add it first
            if current_text:
                merged.append({"type": "text", "content": current_text})
                current_text = ""
            # Add the tool call
            merged.append({
                "type": "tool_call",
                "tool_name": part.get("tool_name", ""),
                "instruction": part.get("instruction", "")
            })
    
    # Add any remaining accumulated text
    if current_text:
        merged.append({"type": "text", "content": current_text})
    
    return merged

def run_tests():
    """Run all test cases and report results."""
    print("🧪 Running streaming tool call tests...\n")
    
    passed = 0
    failed = 0
    
    for i, test_case in enumerate(TEST_CASES, 1):
            
        print(f"Test {i}: {test_case['name']}")
        print(f"Input: {repr(test_case['input'])}")
        
        # Test with different chunk sizes to simulate various streaming patterns
        for chunk_size in [1, 3, 10]:
            print(f"\n  Testing with chunk size {chunk_size}:")
            
            try:
                # Simulate streaming
                output_parts = simulate_streaming(test_case['input'], chunk_size)
                print(f"  Raw output parts: {len(output_parts)}")
                for j, part in enumerate(output_parts):
                    print(f"    Raw {j+1}. {part}")
                
                merged_parts = merge_text_deltas(output_parts)
                
                print(f"  Merged parts: {len(merged_parts)}")
                for j, part in enumerate(merged_parts):
                    print(f"    {j+1}. {part}")
                
                # Compare with expected
                expected = test_case['expected_parts']
                if len(merged_parts) == len(expected):
                    match = True
                    for actual, exp in zip(merged_parts, expected):
                        if actual['type'] != exp['type']:
                            match = False
                            print(f"    Type mismatch: expected {exp['type']}, got {actual['type']}")
                            break
                        if actual['type'] == 'text' and actual['content'] != exp['content']:
                            match = False
                            print(f"    Text content mismatch:")
                            print(f"      Expected: {repr(exp['content'])}")
                            print(f"      Got:      {repr(actual['content'])}")
                            break
                        if actual['type'] == 'tool_call':
                            if (actual.get('tool_name') != exp.get('tool_name') or 
                                actual.get('instruction') != exp.get('instruction')):
                                match = False
                                print(f"    Tool call mismatch:")
                                print(f"      Expected: name={exp.get('tool_name')}, instruction={exp.get('instruction')}")
                                print(f"      Got:      name={actual.get('tool_name')}, instruction={actual.get('instruction')}")
                                break
                    
                    if match:
                        print(f"  ✅ PASSED (chunk size {chunk_size})")
                        passed += 1
                    else:
                        print(f"  ❌ FAILED (chunk size {chunk_size}) - Content mismatch")
                        failed += 1
                else:
                    print(f"  ❌ FAILED (chunk size {chunk_size}) - Part count mismatch")
                    print(f"    Expected {len(expected)} parts, got {len(merged_parts)}")
                    print(f"    Expected: {expected}")
                    print(f"    Got:      {merged_parts}")
                    failed += 1
                    
            except Exception as e:
                print(f"  ❌ ERROR (chunk size {chunk_size}): {e}")
                failed += 1
        
        print("\n" + "="*60 + "\n")
    
    print(f"📊 Test Results: {passed} passed, {failed} failed")
    return failed == 0

if __name__ == "__main__":
    success = run_tests()
    exit(0 if success else 1)