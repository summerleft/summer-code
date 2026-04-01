import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from config import WORKDIR, client, MODEL


COMPACT_THRESHOLD = 50000
CONVERSATIONS_DIR = WORKDIR / ".conversations"
CONVERSATIONS_DIR.mkdir(exist_ok=True)

# Tool whitelist: keep full results for these tools
TOOL_RESULT_WHITELIST = {"read_file"}

# Keep full results for the N most recent tool calls
KEEP_RECENT_TOOL_RESULTS = 3


def _count_tokens(text: str) -> int:
    """Estimate token count (rough approximation: 1 token ~= 4 chars)."""
    return len(text) // 4


def _message_to_text(msg: Dict[str, Any]) -> str:
    """Convert a message to text for token counting."""
    role = msg.get("role", "")
    content = msg.get("content", "")
    if isinstance(content, list):
        parts = []
        for block in content:
            if hasattr(block, "text"):
                parts.append(block.text)
            elif isinstance(block, dict) and "text" in block:
                parts.append(block["text"])
            elif isinstance(block, dict) and "content" in block:
                parts.append(str(block["content"]))
        content = " ".join(parts)
    return f"{role}: {content}"


def count_messages_tokens(messages: List[Dict[str, Any]]) -> int:
    """Count total tokens in messages list."""
    total = 0
    for msg in messages:
        total += _count_tokens(_message_to_text(msg))
    return total


def _get_tool_use_map(messages: List[Dict[str, Any]]) -> Dict[str, str]:
    """Build a map from tool_use_id to tool name."""
    tool_use_map = {}
    for msg in messages:
        if isinstance(msg, dict):
            role = msg.get("role")
            content = msg.get("content")
        else:
            role = getattr(msg, "role", None)
            content = getattr(msg, "content", None)

        if role == "assistant" and isinstance(content, list):
            for block in content:
                if isinstance(block, dict) and block.get("type") == "tool_use":
                    tool_use_id = block.get("id", "")
                    tool_name = block.get("name", "")
                    tool_use_map[tool_use_id] = tool_name
                elif hasattr(block, "type") and getattr(block, "type") == "tool_use":
                    tool_use_id = getattr(block, "id", "")
                    tool_name = getattr(block, "name", "")
                    tool_use_map[tool_use_id] = tool_name
    return tool_use_map


def _get_recent_tool_result_ids(messages: List[Dict[str, Any]]) -> List[str]:
    """Get tool_use_ids of the N most recent tool results."""
    recent_ids = []
    # Iterate backwards to find most recent first
    for msg in reversed(messages):
        if isinstance(msg, dict):
            role = msg.get("role")
            content = msg.get("content")
        else:
            role = getattr(msg, "role", None)
            content = getattr(msg, "content", None)

        if role == "user" and isinstance(content, list):
            for block in content:
                tool_use_id = None
                if isinstance(block, dict) and block.get("type") == "tool_result":
                    tool_use_id = block.get("tool_use_id", "")
                elif hasattr(block, "type") and getattr(block, "type") == "tool_result":
                    tool_use_id = getattr(block, "tool_use_id", "")

                if tool_use_id and tool_use_id not in recent_ids:
                    recent_ids.append(tool_use_id)
                    if len(recent_ids) >= KEEP_RECENT_TOOL_RESULTS:
                        return recent_ids
    return recent_ids


def micro_compact(messages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Layer 1: Micro compact - replace tool results with placeholders.

    Keeps the original messages intact but returns a compacted version
    where tool_result content is replaced with placeholders, except:
    1. Results from whitelisted tools (e.g., read_file)
    2. The N most recent tool results
    """
    tool_use_map = _get_tool_use_map(messages)
    recent_tool_ids = _get_recent_tool_result_ids(messages)

    compacted = []
    for msg in messages:
        # Handle both dict and object-style messages
        if isinstance(msg, dict):
            role = msg.get("role")
            content = msg.get("content")
        else:
            role = getattr(msg, "role", None)
            content = getattr(msg, "content", None)

        if role == "user" and isinstance(content, list):
            # Check if this is a tool result message
            has_tool_result = False
            for block in content:
                if isinstance(block, dict) and block.get("type") == "tool_result":
                    has_tool_result = True
                    break
                if hasattr(block, "type") and getattr(block, "type") == "tool_result":
                    has_tool_result = True
                    break

            if has_tool_result:
                new_content = []
                for block in content:
                    # Check if this tool result should be kept
                    keep_result = False
                    tool_use_id = None

                    if isinstance(block, dict) and block.get("type") == "tool_result":
                        tool_use_id = block.get("tool_use_id", "")
                    elif hasattr(block, "type") and getattr(block, "type") == "tool_result":
                        tool_use_id = getattr(block, "tool_use_id", "")

                    if tool_use_id:
                        tool_name = tool_use_map.get(tool_use_id, "")
                        # Keep if whitelisted or recent
                        if tool_name in TOOL_RESULT_WHITELIST:
                            keep_result = True
                        if tool_use_id in recent_tool_ids:
                            keep_result = True

                    if keep_result:
                        # Keep original content
                        if isinstance(block, dict):
                            new_content.append(block.copy())
                        else:
                            new_content.append(block)
                    else:
                        # Replace with placeholder
                        if isinstance(block, dict):
                            if block.get("type") == "tool_result":
                                new_content.append({
                                    "type": "tool_result",
                                    "tool_use_id": block.get("tool_use_id", ""),
                                    "content": "[tool result elided]"
                                })
                            else:
                                new_content.append(block.copy())
                        elif hasattr(block, "type"):
                            if getattr(block, "type") == "tool_result":
                                new_content.append({
                                    "type": "tool_result",
                                    "tool_use_id": getattr(block, "tool_use_id", ""),
                                    "content": "[tool result elided]"
                                })
                            else:
                                new_content.append(block)
                        else:
                            new_content.append(block)

                if isinstance(msg, dict):
                    compacted.append({"role": role, "content": new_content})
                else:
                    # For object-style messages, create a dict copy
                    compacted.append({"role": role, "content": new_content})
            else:
                if isinstance(msg, dict):
                    compacted.append(msg.copy())
                else:
                    # Convert object to dict for consistency
                    compacted.append({"role": role, "content": content})
        else:
            if isinstance(msg, dict):
                compacted.append(msg.copy())
            elif hasattr(msg, "role") and hasattr(msg, "content"):
                # Convert object to dict
                compacted.append({"role": role, "content": content})
            else:
                compacted.append(msg)

    return compacted


def _serialize_message(msg: Dict[str, Any]) -> Dict[str, Any]:
    """Serialize a message to JSON-serializable format."""
    content = msg.get("content")
    if isinstance(content, list):
        serializable_content = []
        for block in content:
            if hasattr(block, "__dict__"):
                # Handle Anthropic message blocks
                serializable_content.append(vars(block))
            else:
                serializable_content.append(block)
        return {"role": msg["role"], "content": serializable_content}
    return msg


def save_conversation(messages: List[Dict[str, Any]]) -> Path:
    """Save full conversation to disk with timestamp."""
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S_%f")
    filepath = CONVERSATIONS_DIR / f"conversation_{timestamp}.json"

    serializable = [_serialize_message(msg) for msg in messages]
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(serializable, f, ensure_ascii=False, indent=2)

    return filepath


def summarize_conversation(messages: List[Dict[str, Any]]) -> str:
    """Let LLM summarize the conversation history."""
    # Build a prompt for summarization
    conversation_text = []
    for msg in messages:
        text = _message_to_text(msg)
        conversation_text.append(text)

    conversation_str = "\n".join(conversation_text)

    system_prompt = """You are a conversation summarizer. Create a concise but comprehensive summary of the conversation below. Focus on:
1. What tasks were being performed
2. Key decisions made
3. Important context that should be preserved
4. Current state or pending items

Keep the summary under 1000 tokens."""

    summary_prompt = f"Summarize this conversation:\n\n{conversation_str}"

    response = client.messages.create(
        model=MODEL,
        system=system_prompt,
        messages=[{"role": "user", "content": summary_prompt}],
        max_tokens=2000
    )

    summary = ""
    for block in response.content:
        if hasattr(block, "text"):
            summary += block.text

    return summary


def full_compact(messages: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], Path]:
    """
    Layer 2/3: Full compact - save conversation to disk and replace with summary.

    Returns (compacted_messages, saved_filepath)
    """
    # Save full conversation
    filepath = save_conversation(messages)

    # Generate summary
    summary = summarize_conversation(messages)

    # Create compacted messages with summary
    compacted = [{
        "role": "user",
        "content": f"[Previous conversation summarized and saved to {filepath.name}]\n\nSummary:\n{summary}"
    }]

    return compacted, filepath


def check_and_compact(messages: List[Dict[str, Any]],
                     threshold: int = COMPACT_THRESHOLD,
                     force: bool = False) -> Tuple[List[Dict[str, Any]], bool, Optional[Path]]:
    """
    Check token count and perform full compact if needed.

    Returns (compacted_messages, did_compact, saved_filepath)
    """
    token_count = count_messages_tokens(messages)

    if force or token_count > threshold:
        compacted, filepath = full_compact(messages)
        return compacted, True, filepath

    return messages, False, None
