"""
web_search_service.py

This module provides a simple tool-triggered web search service. It returns summarized conversational results 
and is not using agentic or deep research. 

"""
from openai import OpenAI
import os

client = OpenAI(
    base_url='https://k7uffyg03f.execute-api.us-east-1.amazonaws.com/prod/openai/v1',
    api_key='any value',
    default_headers={"x-api-key": os.getenv('API_GATEWAY_KEY')}
)

def perform_web_search(query: str) -> str:
    """
    Performs a simple web search using the Responses API with the web_search tool.
    Returns a summarized conversational response and handles extraction robustly.
    """
    try:
        response = client.responses.create(
            model="gpt-5",
            tools=[{"type": "web_search"}],
            input=f"Provide a concise, friendly summary of this search: {query}"
        )

        # Robust extraction of output text (same pattern as openai_service.generate_assistant_reply)
        text_parts = []
        for item in getattr(response, "output", []) or []:
            if getattr(item, "type", None) == "message":
                for content in getattr(item, "content", []) or []:
                    c_type = getattr(content, "type", None)
                    c_text = getattr(content, "text", None)

                    if c_type is None and isinstance(content, dict):
                        c_type = content.get("type")
                        c_text = content.get("text")

                    if c_type in ("output_text", "text") and c_text:
                        text_parts.append(c_text)

        # Fallback to response.output_text if present (older helper field)
        if not text_parts:
            fallback = getattr(response, "output_text", None)
            if fallback:
                return fallback

        return "\n".join(text_parts).strip() or "(No response text returned.)"

    except Exception as e:
        # Consider logging exception details to your app logs for debugging
        return f"Sorry, I ran into an issue while searching the web: {str(e)}"