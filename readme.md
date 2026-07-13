# Local AI Chatbot (Ollama + Streamlit)

A fully offline, privately-hosted AI chatbot built with [Ollama](https://ollama.com) as the local LLM backend and [Streamlit](https://streamlit.io) as the web interface. No cloud API, no external dependency — everything runs on your own machine.

## Features

- Real-time streaming responses (token-by-token)
- Switch between two local models: `llama3.2` and `llama3.2:1b`
- Multi-chat sidebar — create, switch, and manage multiple conversations
- Auto-titled chats based on the first message
- Full conversational memory (model receives entire chat history as context)
- Stop button to interrupt generation mid-response, without losing the partial reply
- Reset button to clear the current chat

## Tech Stack

- Python
- Streamlit (frontend/UI)
- Ollama (local LLM inference server)
- Requests (HTTP calls to the Ollama REST API)

## Setup

1. Install [Ollama](https://ollama.com) and pull the models:
   ```bash
   ollama pull llama3.2
   ollama pull llama3.2:1b
   ```

2. Clone this repo and set up a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate      # Windows
   pip install -r requirements.txt
   ```

3. Run the app:
   ```bash
   streamlit run app.py
   ```

4. Open the local URL Streamlit gives you (usually `http://localhost:8501`).

## Notes

Ollama must be running in the background (it starts automatically after installation) and serving its API at `http://localhost:11434`.