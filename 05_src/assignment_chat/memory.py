"""
memory.py

Handles short-term memory for the chatbot. 

Responsibilities:
1. Store conversation turns
2. Store rolling summary of older conversations
3. Trim + summarize when conversation becomes too long

"""

from dataclasses import dataclass, field
from typing import List, Dict

#----------------
# Memory State --
#----------------

@dataclass
class MemoryState:
    """
    Stores conversation memory.py
    
    Summary: Rolling compresed summary of older messages. 
    Messages: Recent conversation turns in OpenAI message format. 
    """
    summary: str = ""
    messages: List[Dict] = field(default_factory=list)


#-------------------------
# Add Message to Memory --
#-------------------------

def add_user_message(state: MemoryState, text: str) -> None:
    state.messages.append(
        {
            "role": "user",
            "content": [{"type": "input_text", "text": text}]
        }
    )

def add_assistant_message(state: MemoryState, text: str) -> None:
    state.messages.append(
        {"role": "assistant", "content": [{"type": "output_text", "text": text}]}
    )

#------------------------------
# Estimate Conversation Size --
#------------------------------

def approx_char_budget(messages: List[Dict]) -> int:
    """
    Rough character count (for approximatating token usage).
    """
    total = 0
    for message in messages:
        for content in message.get("content", []):
            total += len(content.get("text", ""))
    return total


#-----------------------
# Build System Prompt --
#-----------------------

def build_system_prompt(persona: str, state: MemoryState) -> str:
    """
    Builds system prompt including rolling summary if avaliable. 
    """
    if state.summary.strip():
        return persona + "\n\nConversation summary:\n" + state.summary
    return persona


#-------------------------------------
# Memory Trimming and Summarization --
#-------------------------------------

def maybe_trim_and_summarize(
        state: MemoryState,
        summarizer_fn,
        max_chars: int = 12000,
        keep_last_n: int = 8,
) -> None:
    """
    If conversation exceeds max_chars:
        - Summarize older turns
        - Keep only last 'keep_last_n' turns
    
    summarizer_fn must match:
        generate_assistant_repy(system_prompt=..., messages=...)
    """
    if approx_char_budget(state.messages) <= max_chars:
        return
    
    if len(state.messages) <= keep_last_n:
        return
    
    older_messages = state.messages[:-keep_last_n]
    recent_messages = state.messages[-keep_last_n:]

    summarizer_prompt = (
        "Summarize this conversation into compact and concise bullet points."
        "Keep important facts, goals, and constraints."
        "Remove repetition."
    )

    summary_text = summarizer_fn(
        system_prompt = summarizer_prompt,
        messages = older_messages
    )

    if state.summary.strip():
        state.summary += "\n" + summary_text.strip()
    else:
        state.summary = summary_text.strip()
    
    state.messages = recent_messages