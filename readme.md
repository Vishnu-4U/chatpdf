# Chat with your PDF

Ask questions about a PDF and get answers from an AI that runs on your own computer.

## Features
- Upload a PDF and ask questions about it
- Answers mention page numbers
- Shows the text used for each answer
- No API key needed

## Built with
Python, Streamlit, pypdf, Ollama (Llama 3.2)

## Setup
1. Install [Python](https://www.python.org/downloads/) and [Ollama](https://ollama.com/download).
2. Download the model:
   ```
   ollama pull llama3.2
   ```
3. Install the libraries:
   ```
   pip install streamlit pypdf ollama
   ```

## Run
```
python -m streamlit run app.py
```
Then open http://localhost:8501

## How it works
1. The PDF is split into small pieces.
2. The pieces that best match your question are selected.
3. The AI answers using only those pieces.

## Limitations
- Scanned PDFs are not supported
- Search matches words, not meaning
- Each question is answered on its own

## Future improvements
- Chat history
- Smarter search using embeddings