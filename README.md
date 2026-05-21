[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28-FF4B4B.svg?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Last Commit](https://img.shields.io/github/last-commit/mdSHash/rag-eval-dashboard)](https://github.com/mdSHash/rag-eval-dashboard)

# RAG Evaluation Dashboard

**Measure, compare, and optimize Retrieval-Augmented Generation pipelines through an interactive Streamlit interface powered by Google Gemini.**

![Demo](./assets/demo.png)
<!-- TODO: Add screenshot -->

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Environment Variables](#environment-variables)
  - [Running Locally](#running-locally)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Configuration](#configuration)
- [Deployment](#deployment)
- [Contributing](#contributing)
- [License](#license)
- [Author / Contact](#author--contact)

---

## Overview

RAG Evaluation Dashboard (RED) is a self-contained tool for evaluating the quality of RAG pipelines end-to-end. It lets you upload documents, chunk them with different strategies, embed them via Google Gemini, retrieve relevant context, generate answers, and score the results across multiple metrics — all from a single browser tab.

The target audience is ML engineers and applied researchers who need fast, repeatable feedback loops while tuning chunking parameters, embedding models, or retrieval depth. Instead of writing one-off scripts, RED provides a visual workflow with exportable history.

---

## Features

- **Multiple chunking strategies** — fixed-size, sentence-based, recursive character, and semantic splitting with configurable size and overlap
- **Google Gemini integration** — embeddings via `gemini-embedding-001` and generation via `gemini-2.0-flash-exp` in a single API key
- **In-memory vector store** — ChromaDB ephemeral instance with cosine similarity for zero-config retrieval
- **Four evaluation metrics** — faithfulness (LLM-as-judge), answer relevancy (embedding cosine similarity), context precision, and latency
- **Side-by-side comparison** — run the same question against two Top-K configurations and see which wins
- **Evaluation history** — timestamped results table with CSV export
- **Dark-themed UI** — premium glass-morphism design with Plotly gauge charts and responsive layout
- **PDF and TXT support** — upload and process multi-page PDFs or plain text files
- **Rate-limit resilience** — exponential backoff retry logic on all Gemini API calls
- **Configurable retrieval depth** — Top-K slider (3, 5, or 10 chunks) to balance precision and recall

---

## Tech Stack

| Layer            | Technology                        | Purpose                                  |
| ---------------- | --------------------------------- | ---------------------------------------- |
| Language         | Python 3.9+                       | Runtime                                  |
| Framework        | Streamlit 1.28                    | Web UI and application server            |
| LLM / Embeddings | Google Generative AI (Gemini)    | Answer generation and vector embeddings  |
| Vector Database  | ChromaDB 0.4                      | In-memory document storage and retrieval |
| Tokenization     | tiktoken                          | Token counting (cl100k_base encoding)    |
| Visualization    | Plotly 5.18                       | Gauge charts and metric displays         |
| Data Processing  | pandas, NumPy                     | Tabular data and numerical operations    |
| ML Utilities     | scikit-learn                      | Cosine similarity for evaluation         |
| PDF Parsing      | PyPDF2                            | Text extraction from PDF documents       |
| Config           | python-dotenv                     | Environment variable management          |

---

## Getting Started

### Prerequisites

- Python 3.9 or higher
- A Google Gemini API key ([get one here](https://aistudio.google.com/app/apikey))
- pip (or any Python package manager)

### Installation

1. Clone the repository:

```bash
git clone https://github.com/mdSHash/rag-eval-dashboard.git
cd rag-eval-dashboard
```

2. Create and activate a virtual environment:

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Create your environment file:

```bash
cp .env.example .env
```

5. Open `.env` and add your Gemini API key.

### Environment Variables

| Variable         | Description                                      | Required | Example                        |
| ---------------- | ------------------------------------------------ | -------- | ------------------------------ |
| `GEMINI_API_KEY` | Google Gemini API key for embeddings and generation | Yes      | `AIzaSy...your-key-here`       |

### Running Locally

```bash
streamlit run app.py
```

The dashboard opens at `http://localhost:8501` by default.

---

## Usage

**Basic evaluation workflow:**

1. Upload one or more PDF/TXT files via the sidebar.
2. Select a chunking strategy (e.g., Recursive character, 512 tokens, 50 overlap).
3. Click **Process Documents** — the app chunks, embeds, and indexes your files.
4. Switch to the **Evaluate** tab, type a question, and click **Evaluate**.
5. Review faithfulness, answer relevancy, context precision, and latency scores.

**Comparing configurations:**

1. Process your documents with the desired chunking settings.
2. Open the **Compare** tab and enter a question.
3. Set different Top-K values for Configuration A and B.
4. Run both and inspect the side-by-side winner table.

**Exporting results:**

1. Run several evaluations across different questions.
2. Open the **History** tab to see all timestamped results.
3. Click **Export CSV** to download the full evaluation log.

---

## Project Structure

```text
rag-eval-dashboard/
├── app.py                  # Streamlit entry point — page config, sidebar, tabs
├── requirements.txt        # Pinned Python dependencies
├── .env.example            # Template for environment variables
├── LICENSE                 # MIT license
├── README.md               # This file
├── core/
│   ├── __init__.py         # Package metadata (version)
│   ├── chunker.py          # Chunking strategies (Fixed, Sentence, Recursive, Semantic)
│   ├── embedder.py         # Gemini embedding wrapper with retry logic
│   ├── evaluator.py        # RAG evaluation metrics (faithfulness, relevancy, precision)
│   ├── generator.py        # Gemini answer generation with latency tracking
│   └── retriever.py        # ChromaDB vector store (add, retrieve, clear)
├── ui/
│   ├── __init__.py         # UI package
│   ├── components.py       # Plotly gauges, chunk previews, comparison tables
│   └── styles.py           # Custom CSS (dark theme, glass-morphism, design tokens)
└── sample_docs/
    ├── README.md           # Sample documents description
    ├── sample1.txt         # Example document for testing
    └── sample2.txt         # Example document for testing
```

---

## Configuration

All runtime configuration is handled through the sidebar UI:

| Parameter         | Options                                              | Default |
| ----------------- | ---------------------------------------------------- | ------- |
| Chunking Strategy | Fixed-size, Sentence-based, Recursive character, Semantic | —       |
| Chunk Size        | 256, 512, 1024 tokens                                | 512     |
| Overlap           | 0–100 tokens (step 10)                               | 50      |
| Embedding Model   | `models/gemini-embedding-001`                        | —       |
| Top-K Results     | 3, 5, 10                                             | 5       |
| Generation Model  | `gemini-2.0-flash-exp` (fixed)                       | —       |

Environment-level configuration lives in `.env`. No additional config files are required.

---

## Deployment

**Streamlit Community Cloud:**

1. Push the repo to GitHub.
2. Connect the repo at [share.streamlit.io](https://share.streamlit.io).
3. Add `GEMINI_API_KEY` in the app's Secrets settings.
4. Deploy — Streamlit handles the rest.

**Docker:**

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

```bash
docker build -t rag-eval-dashboard .
docker run -p 8501:8501 --env-file .env rag-eval-dashboard
```

**Render / Railway:**

Set the start command to `streamlit run app.py --server.port=$PORT --server.address=0.0.0.0` and add `GEMINI_API_KEY` as an environment variable in the platform dashboard.

---

## Contributing

1. Fork the repository.
2. Create a feature branch: `git checkout -b feat/your-feature`.
3. Commit your changes with clear messages.
4. Push to your fork and open a Pull Request against `main`.
5. Ensure the app runs locally without errors before submitting.

Bug reports and feature requests are welcome via GitHub Issues.

---

## License

This project is licensed under the MIT License. See the [LICENSE](./LICENSE) file for details.

---

## Author / Contact

Built and maintained by [mdSHash](https://github.com/mdSHash).
