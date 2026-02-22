"""
openai_service.py

This handles all OpenAI communication for the chatbot. This version is configured to use:
- API Gateway base_url
- x-api-key header (API_GATEWAY_KEY from .secrets)
- dotenv-loaded environment variables

"""

import os
from openai import OpenAI


def make_client() -> OpenAI:
    """
    Creates and returns an OpenAI client configured to use your AWS API Gateway proxy endpoint. 

    We do NOT use a normal OpenAI API key here. Instead:
    - base_url is your API Gateway endpoint
    - API key is passed via x-api-key header
    """

    return OpenAI(
        base_url = 'https://k7uffyg03f.execute-api.us-east-1.amazonaws.com/prod/openai/v1',
        api_key = 'any value',
        default_headers = {
            "x-api-key": os.getenv('API_GATEWAY_KEY')
            },
    )


def generate_assistant_reply(
        *,
        system_prompt: str,
        messages: list[dict],
        model: str = "gpt-4o-mini",
) -> str:
    """
    Sends a conversation to OpenAI and returns the assistant's reply. 
    
    Parameters
        system_prompt: str
            The system instruction (persona + rules).
        messages: list[dict]
            Converation history formatted for the Response API.
        model: str
            Model to use (default: gpt-40-mini for efficiency).
    
    Returns: str
        The assistant's reply as plain text. 
    """

    client = make_client()

    # Use the Responses API
    response = client.responses.create(
        model = model,
        input = [
            # System message (personality + guardrails)
            {
                "role": "system",
                "content": [{"type": "input_text", "text": system_prompt}],
            },
            # Conversation history
            *messages,
        ],
    )

    # Extract returned text safely
    text_parts = []

    for item in getattr(response, "output", []) or []:
        if getattr(item, "type", None) == "message":
            for content in getattr(item, "content", []) or []:
                # Support both SDK objects and plain dicts
                c_type = getattr(content, "type", None)
                c_text = getattr(content, "text", None)

                if c_type is None and isinstance(content, dict):
                    c_type = content.get("type")
                    c_text = content.get("text")

                if c_type in ("output_text", "text") and c_text:
                    text_parts.append(c_text)

    return "\n".join(text_parts).strip() or "(No response text returned.)"