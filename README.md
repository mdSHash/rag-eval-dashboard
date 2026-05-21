# RAG Evaluation Dashboard

**Stop guessing if your RAG pipeline works. Start measuring it.**

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/streamlit-1.28.1-FF4B4B.svg)](https://streamlit.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A comprehensive evaluation dashboard for Retrieval-Augmented Generation (RAG) pipelines powered by Google Gemini that measures what matters: faithfulness, relevancy, precision, and speed.

---

## 📸 Screenshot

![Dashboard Screenshot](screenshot.png)

> **Note:** Screenshot coming soon - run the app to see it in action!

---

## 🎓 What is RAG Evaluation?

**Retrieval-Augmented Generation (RAG)** has become the go-to architecture for building LLM applications that need to answer questions about specific documents or knowledge bases. By combining semantic search with large language models, RAG systems can provide accurate, contextual answers grounded in your data. From customer support chatbots to internal knowledge assistants, RAG powers the next generation of AI applications.

**But here's the challenge:** How do you know if your RAG pipeline is actually working well? Traditional metrics like BLEU or ROUGE don't capture the nuances of RAG quality. Is your retrieval finding the right context? Is the generated answer faithful to that context? Is it actually answering the question? And is it fast enough for production use? Without proper evaluation, you're flying blind.

**The solution is comprehensive, multi-dimensional evaluation.** This dashboard implements four critical metrics that measure different aspects of RAG quality. By evaluating faithfulness, answer relevancy, context precision, and latency together, you get a complete picture of your pipeline's performance. This enables data-driven optimization: test different chunking strategies, compare embedding models, tune retrieval parameters, and measure the impact on real quality metrics.

---

## 📊 The 4 Evaluation Metrics

### 🎯 Faithfulness (0-100)
**What it measures:** Is the generated answer grounded in the retrieved context?

**Why it matters:** Prevents hallucinations and ensures factual accuracy. A high faithfulness score means your LLM is staying true to the source material rather than making things up.

**How it works:** Uses an LLM-as-judge approach where Gemini 2.0 Flash evaluates whether each statement in the answer is supported by the provided context chunks.

---

### 🎪 Answer Relevancy (0-100)
**What it measures:** Does the answer actually address the question?

**Why it matters:** Ensures the response is on-topic and useful to the user. Even a factually correct answer is useless if it doesn't answer what was asked.

**How it works:** Calculates cosine similarity between the question and answer embeddings. Higher similarity means the answer is semantically aligned with the question.

---

### 📍 Context Precision (0-100)
**What it measures:** Are the retrieved chunks actually relevant to the question?

**Why it matters:** Better retrieval leads to better answers. If your vector search is pulling irrelevant chunks, even the best LLM can't generate a good response.

**How it works:** LLM-as-judge evaluates each retrieved chunk's relevance to the question, then averages the scores. This tells you how well your retrieval system is performing.

---

### ⚡ Latency (0-100)
**What it measures:** How fast is the end-to-end response?

**Why it matters:** User experience depends on speed. A system that takes 10 seconds to respond won't work in production, no matter how accurate it is.

**How it works:** Measures the actual generation time in milliseconds and scales it to a 0-100 score (lower latency = higher score). Helps you optimize for real-world performance.

---

## ✨ Features

- 📄 **Multi-document upload** - Process multiple PDFs and text files simultaneously
- ✂️ **4 chunking strategies** - Fixed-size, Sentence-based, Recursive, and Semantic chunking
- 🔢 **2 embedding models** - Compare Google Gemini's text-embedding-004 and embedding-001
- 📊 **Real-time evaluation** - Beautiful gauge visualizations for all metrics
- ⚖️ **Side-by-side comparison** - Test different configurations and compare results
- 📈 **Results history** - Track all evaluations with CSV export capability
- 🎨 **Beautiful dark theme** - Professional UI with custom styling
- 🚀 **Production-ready code** - Type hints, error handling, and clean architecture

---

## 🚀 Setup Instructions

### Prerequisites

- Python 3.8 or higher
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/rag-eval-dashboard.git
cd rag-eval-dashboard

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

**Getting a Gemini API Key:**
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key and add it to your `.env` file

### Running the App

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

---

## 📖 Quick Start Guide

1. **Upload documents** - Use the sidebar to upload PDFs or text files (or try the samples in `sample_docs/`)
2. **Configure chunking** - Select your chunking strategy (Fixed-size, Sentence-based, Recursive, or Semantic)
3. **Set parameters** - Choose chunk size (256/512/1024 tokens) and overlap amount
4. **Select embedding model** - Pick from Google Gemini's two embedding models
5. **Process documents** - Click "Process Documents" to chunk and embed your files
6. **Enter a question** - Go to the Evaluation tab and ask a question about your documents
7. **View results** - See all four metrics with visual gauges and detailed breakdowns
8. **Compare configurations** - Use Comparison Mode to test different settings side-by-side
9. **Export results** - Download your evaluation history as CSV for further analysis

---

## 📁 Project Structure

```
rag-eval-dashboard/
├── app.py                 # Main Streamlit application
├── core/                  # Core RAG functionality
│   ├── chunker.py        # Document chunking strategies
│   ├── embedder.py       # Embedding model wrappers
│   ├── retriever.py      # Vector store and retrieval
│   ├── generator.py      # Answer generation
│   └── evaluator.py      # Evaluation metrics
├── ui/                    # UI components
│   ├── components.py     # Reusable UI elements
│   └── styles.py         # Custom CSS styling
├── sample_docs/          # Sample documents for testing
├── requirements.txt      # Python dependencies
├── .env.example         # Environment variables template
├── LICENSE              # MIT License
└── README.md            # This file
```

---

## 💭 Why I Built This

As I dove deeper into building RAG applications, I kept hitting the same wall: **I had no systematic way to know if my changes were actually improvements.** I'd tweak the chunk size, switch embedding models, or adjust retrieval parameters, but I was essentially guessing whether things got better or worse. The gap between building RAG systems and truly understanding their quality was frustrating.

This dashboard was born from that frustration. I wanted a tool that would let me measure what actually matters in a RAG pipeline - not just whether it returns an answer, but whether that answer is faithful, relevant, and fast. By implementing multiple evaluation metrics and making them visual and interactive, I could finally optimize my RAG systems with confidence. Building this taught me that good engineering isn't just about making things work; it's about making them measurably better.

---

## 🛠️ Technologies Used

- **Streamlit** - Interactive web application framework for rapid prototyping
- **Google Gemini API** - Two embedding models (text-embedding-004, embedding-001) and Gemini 2.0 Flash for generation
- **ChromaDB** - Fast in-memory vector database for semantic search
- **Plotly** - Interactive gauge charts and visualizations
- **Python 3.8+** - Core implementation with type hints and modern Python features
- **scikit-learn** - Cosine similarity calculations for relevancy metrics
- **tiktoken** - Accurate token counting for text processing

---

## 🤖 Models Used

### Embedding Models
- **Gemini Embedding 2** (`models/text-embedding-004`) - Latest, 768 dimensions
- **Gemini Embedding 1** (`models/embedding-001`) - Original, 768 dimensions

### Generation Model
- **Gemini 2.0 Flash** (`gemini-2.0-flash-exp`) - Fast, efficient text generation

### Evaluation Model
- **Gemini 2.0 Flash** (`gemini-2.0-flash-exp`) - Used for LLM-as-judge metrics

---

## 🔮 Future Enhancements

- **More embedding models** - Support for OpenAI, Cohere, HuggingFace, and local models
- **Custom evaluation metrics** - Let users define their own evaluation criteria
- **Batch evaluation mode** - Test multiple questions at once for comprehensive testing
- **Detailed PDF reports** - Export professional evaluation reports with charts
- **LangChain/LlamaIndex integration** - Work seamlessly with popular RAG frameworks
- **A/B testing framework** - Statistical comparison of different configurations
- **Cost tracking** - Monitor API costs across different configurations

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🤝 Contributing

Contributions are welcome! Whether it's bug fixes, new features, or documentation improvements, feel free to:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

Please open an issue first to discuss major changes.

---

## 📬 Contact

- **GitHub:** [@yourusername](https://github.com/yourusername)
- **LinkedIn:** [Your Name](https://linkedin.com/in/yourprofile)

---

<div align="center">

**Built with ❤️ for the RAG community**

If you find this project helpful, please consider giving it a ⭐️ on GitHub!

</div>