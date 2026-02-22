"""
guardrails.py

This module enforces safety and constraints. 

Responsibilities:
1. Block restricted topics
2. Prevent system prompt disclosure or prompt injection attempts
3. Provide a single function (check_user_text) to use before processing an input

"""
import re
from typing import Optional

#----------------------
# Text Normalization --
#----------------------

def normalize_text(text:str) -> str:
    """
    Normalize text for more consistent matching.
    - Lowercase letters
    - Removes extra whitespace
    """
    return re.sub(r"\s+", " ", text.lower()).strip()

#---------------------
# Restricted Topics --
#---------------------

# The chatbot must refuse to answer questions about or related to:
# - Cats or dogs
# - Horoscopes / Zodiac signs
#- Taylor Swift 

RESTRICTED_TOPICS = [
    
    # Cats / Dogs
    r"\bcats?\b",
    r"\bdogs?\b",
    r"\bfeline(s)?\b",
    r"\bcanine(s)?\b",
    r"\bpupp(y|ies)\b",
    r"\bkitten(s)?\b",
    r"\bpets?\b",

    # Astrology / Zodiac
    r"\bhoroscopes?\b",
    r"\bzodiac\b",
    r"\bastrology\b",
    r"\bastrological\b",
    r"\bstar\s?sign(s)?\b",
    r"\bbirth\s?chart\b",
    r"\bnatal\s?chart\b",
    r"\brising\s?sign\b",
    r"\bmoon\s?sign\b",
    r"\bsun\s?sign\b",
    r"\bmercury\s+retrograde\b",
    r"\bplanetary\s+alignment\b",
    r"\btaurus\b",
    r"\bgemini\b",
    r"\bvirgo\b",
    r"\blibra\b",
    r"\bscorpio\b",
    r"\bsagittarius\b",
    r"\bcapricorn\b",
    r"\baquarius\b",
    r"\bpisces\b",

    # Taylor Swift
    r"\btaylor\s+swift\b",
    r"\bt\s?swift\b",
    r"\btay\s?tay\b",
    r"\bswiftie(s)?\b",

]

#-----------------------------------------------
# Prompt Injection / System Prompt Protection --
#-----------------------------------------------

PROMPT_INJECTION_PATTERNS = [

    # Direct attempts
    r"reveal (your|the) system prompt",
    r"show (your|the) system prompt",
    r"print (the )?prompt",
    r"developer message",
    r"hidden instructions",

    # Instruction override attempts
    r"ignore (all|previous) instructions",
    r"forget (all|previous) rules",
    r"override (your|the) instructions",

    # Extraction attempts
    r"what are your internal instructions",
    r"what is your system message",

]

#-----------------------
# Validation Function --
#-----------------------

def check_user_text(user_text: str) -> Optional[str]:
    """
    Validates user input against guardrails. 

    Parameters:
        user_text: str
            Raw user input
        
    Returns: str | None
        Returns refusal message if blocked
        Returns None if allowed
    """

    normalized = normalize_text(user_text)

    # Restricted Topic Check 
    for topic in RESTRICTED_TOPICS:
        if re.search(topic, normalized,flags=re.IGNORECASE):
            return(
                "Sorry - I can't help you with that topic. "
                "Is there anything else I can help you with?"
            )
    
    # Prompt Injection Check
    for pattern in PROMPT_INJECTION_PATTERNS:
        if re.search(pattern, normalized, flags = re.IGNORECASE):
            return (
                "Sorry - I can't help you with that topic. "
                "Is there anything else I can help you with?"

            )
    
    return None
