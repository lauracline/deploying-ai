# Maple - Chatbot
**Repo Owner / Contact:** Laura Cline

## Content
* [Overview](#Overview)
* [Files](#Files)
* [How It Works](#How-It-Works)
* [Implementation Decisions](#implementation-decisions)
* [Environment Variables and Secrets](#environment-variables-and-secret)
* [How to Run](#how-to-run)
* [Persona and UX Choices](#persona-and-ux-choices)
* [References](#references)
* [Resources](#resources)
* [Folder Structure](#folder-structure)



## Overview

**Maple** is a Streamlit-based chat UI that combines a friendly librarian persona with small service integrations (OpenAI via an API Gateway Proxy, a WeatherStack weather adapter, a small local semantic search dataset, and a Web Search tool). It is designed to demo/reference implementation showing how to:

+ Route specific intents to lightweight services (weather, semantic dataset, web search)
+ Keep short-term converational memory and rolling summaries 
+ Apply lightweight guardrails (block specific topics and prompt-injection attempts)
+ Proxy calls to OpenAI through an API Gateway
+ Run inside Streamlit for a simple per-session experience. 

High-level behaviours and routing live in ***app.py***. 

## Files

+ ***app.py*** - Streamlit UI and routing logic. Handles session state, intent detection (weather / semantic / web search / default OpenAI), guardrail check, short-term mmeory lifecycle, and rending the chat UI. Contains the persona/system prompt used for the assistant. 
+ ***guardrails.py*** - Input validation and safety checks. Normalizes user text and rejects requests that matched restricted topics or prompt-injection patterns. Returns a refusal mesage when a block occurs. 
+ ***memory.py*** - Short-term memory implementation and summarization helper. Stores messages in a compact structure and implements <code>maybe_trim_and_summarize</code> to roll older turns into a summary when the conversation grows too large.
+ ***openai_service.py*** - Encapsulates OpenAI (Responses API) client creation and request logic. Configured to ue an API Gateway proxy endoing (via <code>base_url</code>) and an <code>x-api-key</code> header. Returns assistant text extracted safely from Responses output. 
+ ***semantic_service.py*** - Tiny semantic search over an in-repo list of "freedom" quotes. Embeds documents, normalizes vectors, computes cosine similarity, and formts hits for output. Uses the same API Gateway OpenAI Client configuration to compute embeddings. 
+ ***weatherstack_service.py*** - Adapter for WeatherStack current weather API. Wraps the HTTP call, parses the payload to a <code>WeatherSummary</code> dataclass, and returns a human-friendly text summary. Raises a custom <code>WeatherstackError</code> in failure cases. 
+ ***web_search_service.py*** - Small web search function that sends a user's query to OpenAI's (Responses API) Web Search tool. Returns the response based on top results. 


## How It Works (Request Flow)

1. **User Input**: Streamlit <code>st.chat_input</code> is the user interface and <code>app.py</code> receives the text.
2. **Guardrails**: <code>check_user_text</code> from ***guardrails.py*** is run. If it matches a restricted topic or a prompt-injection pattern, the assistant returns a refusal message immediatly. 
3. **Memory**: The user's mesage is appended to the in-session <code>MemoryState</code> (from ***memory.py***) and <code>maybe_trim_and_summarize</code> is called to compress older messages if needed. 
4. **Intent Routing**: Lightweight pattern detectors in ***app.py*** choose one of:
> * Weather Adapter: calls <code>get_current_weather_friendly_text</code> from ***weatherstack_service.py***
> * Semantic Query: calls <code>semantic_query</code> and <code>format_hits</code> from ***semantic_service.py***
> * Web-Search Routing: calls <code>perform_web_search</code> from ***web_search_service.py***
> * Default: build a <code>system_prompt</code> (persona and rolling summary) and call <code>generate_assistant_reply</code> from ***openai_service.py***
5. **Store Assistant Response**: Assistant reply is appended to memory and shown in UI. 

  

## Implementation Decisions

+ **Streamlit for UI (*app.py*):** Chosen for its simplicity, ability to make quick local demos, compatible with Python 3.9, and having built-in chat mesages blocks. It also supports per-session state which is suited for short-lived chat memory. 
+ **Local Semantic Dataet (*semantic_service.py*):** Kept tiny and in-process for the assignment demo (the embeddings are pre-computed at startup). This demonstrate how to plug a small semantic retrieval pipeline into a chat flow wihout requiring ChromaDB. Although I used a small dataset, this module may still increase start-up times. This is acceptable for this assignment, but should be fixed if this is deployed to a Production (rather than UAT) environment. 
+ **Guardrails (*guardrails.py*):** Uses simple regex-based checkss for restricted topics (and keywords closely related to the restricted topics) and common-prompt injection patterns. Regex is fast and transparent for this assignment, but nowhere near exhautive. If this was to be rolled out to Production, I would add a semantic embedding function to identify user queries that are semantically similiar to the restricted topics and prompt-injection patterns.
+ **Memory Summarizaton Pattern (*memory.py*)**: The app uses a rolling summary so the system prompt can include essential context without exceeding token limits. Summaries are created by calling the same <code>generate_assistant_reply</code> interface with a summarizer prompt. I choose to only save the last 8 user prompts verbatim. This is done for the assignment to keep things simple, but the context window would may need to be expanded depending on what our user requirements. 
+ **Weather Handling (*weatherstack_service.py*):** Sepearated into a small adapter that hides raw JSON and returns human-friendly text. I also choose to only limit it to 5 Canadian cities to keep the demo simple for this assignment. This make the UI more user friendly and avoids slow response times. 

## Environment Variables and .secrets
The app expects secrets to be loaded (we are using <code>dotenv</code> to load the <code>.secrets</code> file. You must provide:

+ <code>API_GATEWAY_KEY</code> - API key used as <code>x-api-key</code> that connects to OpenAI. This is used by ***open_ai_service.py***, ***semantic_service.py***, and ***web_search_service.py***. 
+ <code>WEATHERSTACK_API_KEY</code> - API key for WeatherStack used by ***weatherstack_service.py***.

**Note**: ***app.py*** in this copy loaded a <code>.secrets</code> path directly bia <code>load_dotenv(...)</code> pointing at a local path. Update that path to your environment. 

## How to Run (Local Demo)
1. Create and populate a <code>.secrets</code> file with the variables above. 
2. Install Streamlit (if you do not have it):

> py -m pip install streamlit

3. Run the app:

> py -m streamlit run assignment_chat/app.py

4. Open the Maple UI and have a chat. 

## Persona and UX Choices

+ The system prompt defines **Maple** a a friendly university librarian. The assistant uses British English spellings and a supportive, slightly academic tone. This is embedded as the <code>PERSONA</code> variable in ***app.py***.
+ The UI intentionally keeps responses concise and uses a single follow-up question limit in the persona (to avoid multi-question loops). This behaviour is enforced via the persona/system prompt sent to the model. 

## References

Files referenced in this README:

+ ***app.py*** - main app and routing 
+ ***guardrails.py*** - safety checks
+ ***memory.py*** - short-term memory and summarization
+ ***openai_service.py*** - OpenAI API gateway client
+ ***semantic_service.py*** - small semantic search dataset and embeddings
+ ***weatherstack_service.py*** - WeatherStack adapter
+ ***web_search_service.py*** - small web search tool



## Resources

### Python

+ [Python 101](https://python101.pythonlibrary.org/), by Mike Driscoll

### uv

+ uv's [documentation page](https://docs.astral.sh/uv/)

  - [Installation instructions](https://docs.astral.sh/uv/getting-started/installation/) for most popular operating systems. 
  - [First steps](https://docs.astral.sh/uv/getting-started/first-steps/) after installing uv
  - [Features](https://docs.astral.sh/uv/getting-started/features/)

+ [Managing Python Projects With uv: An All-in-One Solution](https://realpython.com/python-uv/), by Real Python

### Docker

+ [Getting Started](https://www.docker.com/get-started/) with Docker
+ Installation instructions:

  - [Mac](https://docs.docker.com/desktop/setup/install/mac-install/)
  - [Windows](https://docs.docker.com/desktop/setup/install/windows-install/)
  - [Linux](https://docs.docker.com/desktop/setup/install/linux/)
+ Docker Desktop [Documnetation](https://docs.docker.com/desktop/)
+ [What is Docker?](https://www.youtube.com/watch?v=Gjnup-PuquQ) on Youtube
+ A [playlist with tutorials about Docker](https://www.youtube.com/playlist?list=PLe4mIUXfbIqaYmsoFahYCbijPU4rjM38h) on YouTube

### Tools and API

+ [OpenAI Documentation](https://platform.openai.com/docs/concepts)
+ [OpenAI Platform](https://platform.openai.com/)
+ [OpenAI Cookbook](https://cookbook.openai.com/)
+ [Streamlit](https://docs.streamlit.io/)



## Folder Structure

```markdown
.
├── __pycache__
├── __init__.py
├── app_test.ipynb
├── app.py
├── guardrails_test.ipynb
├── guardrails.py
├── memory_test.ipynb
├── memory.py
├── openai_service_test.ipynb
├── openai_service.py
├── readme.md
├── semantic_service_test.ipynb
├── semantic_service.py
├── weatherstack_service_test.ipynb
├── weatherstack_service.py
├── web_search_service_test.ipynb
└── web_search_service.py
```
