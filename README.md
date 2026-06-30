# YouTube Transcript Agent

A Streamlit-based AI assistant that analyzes YouTube videos, generates summaries, stores transcripts, and lets you chat with the video content using a RAG-style workflow.

## Features

- Paste any YouTube video URL
- Extract transcript and generate a summary
- Save transcript and summary as text files
- Ask questions about the video content
- Browse quick actions and download generated outputs
- Use a simple chat history experience in the web app

## Project Structure

- `app.py` - Main Streamlit application
- `agent/` - ReAct agent setup
- `graph/` - LangGraph workflow and nodes
- `rag/` - Retrieval and question-answering logic
- `tools/` - Web search and RAG tools
- `utils/` - Helper utilities
- `outputs/` - Generated transcripts and summaries

## Requirements

Install the required Python packages:

```bash
pip install -r requirements.txt
```

## Environment Setup

Create a `.env` file in the project root and add your API configuration:

```env
OPENAI_API_KEY=your_openai_api_key
MODEL_NAME=gpt-4o-mini
BASE_URL=https://api.openai.com/v1
```

If you use a different provider or model endpoint, update the values accordingly.

## Run the App

```bash
streamlit run app.py
```

Then open the local URL shown in the terminal.

## Usage

1. Open the app in your browser.
2. Paste a YouTube URL.
3. Click the process button to generate a summary and transcript.
4. Use the chat section to ask questions about the video.
5. Download the generated transcript and summary from the download area.

## Notes

- The app uses LangGraph, LangChain, FAISS, and Streamlit.
- Generated outputs are stored under the `outputs/` folder.
- Make sure your API key is valid before running the app.

## License

This project is for educational and personal use.
