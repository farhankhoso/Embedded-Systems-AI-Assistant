# RAG Microcontroller Support Chatbot

A Retrieval-Augmented Generation (RAG) support chatbot for microcontroller and embedded systems. It answers questions about hardware issues, GPIO, sensors, power, and communication protocols (I2C, SPI, UART) by retrieving relevant context from two knowledge sources and generating responses with Qwen3-32B via Groq.

![App screenshot](data/app.png)

## Architecture

```
User question
     │
     ▼
Merged Retriever (top-k from each store)
  ├── ChromaDB · faq        (FAQ entries from CSV)
  └── ChromaDB · guides     (PDF manual chunks)
     │
     ▼
ChatPromptTemplate → Qwen3-32B (Groq) → Answer
```

**Embedding model:** `sentence-transformers/all-MiniLM-L6-v2` (runs locally via HuggingFace)  
**LLM:** `qwen/qwen3-32b` served by [Groq](https://groq.com)

## Project Structure

```
rag-microcontroller-chatbot/
├── app.py              # Streamlit web UI
├── main.py             # CLI entry point
├── rag_chain.py        # Builds the LangChain RAG chain
├── retriever.py        # Merges the two Chroma retrievers
├── ingest_faq.py       # Loads data/faq.csv → Chroma 'faq' collection
├── ingest_pdf.py       # Loads data/Microcontroller_manual.pdf → Chroma 'guides' collection
├── data/
│   ├── faq.csv                     # FAQ question/answer pairs
│   └── Microcontroller_manual.pdf  # Microcontroller reference manual (chunked at ingest)
├── chroma_store/       # Persisted Chroma vector database (created at ingest)
├── pyproject.toml
├── uv.lock
└── .env.example
```

## Prerequisites

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) (recommended) or pip
- A [Groq API key](https://console.groq.com)
- A [HuggingFace token](https://huggingface.co/settings/tokens) (for downloading the embedding model)

## Setup

**1. Clone and install dependencies**

```bash
git clone https://github.com/farhankhoso/Embedded-Systems-AI-Assistant
cd Embedded-Systems-AI-Assistant
uv sync                        # or: pip install -r requirements.txt
```

**2. Configure environment variables**

```bash
cp .env.example .env
```

Edit `.env` and fill in your keys:

```
GROQ_API_KEY=your_groq_api_key_here
HF_TOKEN=your_huggingface_token_here
```

**3. Ingest data into Chroma**

Run the ingestion scripts once to build the vector store:

```bash
python ingest_faq.py
python ingest_pdf.py
```

Each script embeds the source data and persists it to `chroma_store/`. Re-run a script only when its source data changes.

## Running the App

**Streamlit web UI**

```bash
streamlit run app.py
```

Opens at `http://localhost:8501`. The sidebar has one-click sample questions and a button to clear the conversation history.

**CLI**

```bash
python main.py
```

Interactive prompt — type a question and press Enter. Type `quit` to exit.

## Data Sources

| Collection | Source file | Granularity |
|---|---|---|
| `faq` | `data/faq.csv` | 1 document per FAQ row |
| `guides` | `data/Microcontroller_manual.pdf` | Chunks of 600 chars with 100-char overlap |

The retriever fetches the top 3 results from each collection (6 context documents total) for every query.
