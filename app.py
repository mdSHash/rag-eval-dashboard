"""
RAG Evaluation Dashboard - Main Application

This is the entry point for the RAG Evaluation Dashboard. Run with:
    streamlit run app.py

The dashboard provides a comprehensive interface for evaluating RAG pipelines
with multiple chunking strategies, embedding models, and evaluation metrics.
"""

import streamlit as st
import os
import time
from datetime import datetime
from typing import Dict, List, Optional
import io
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Core modules
from core.chunker import (
    FixedSizeChunker,
    SentenceChunker,
    RecursiveCharacterChunker,
    SemanticChunker,
    load_document,
    count_tokens
)
from core.embedder import EmbeddingModel, get_available_models
from core.retriever import VectorStore
from core.generator import RAGGenerator
from core.evaluator import RAGEvaluator

# UI components
from ui.styles import get_custom_css
from ui.components import (
    render_metric_gauge,
    render_chunk_preview,
    render_evaluation_results,
    render_comparison_table,
    render_history_table
)

# ==================== PAGE CONFIGURATION ====================
st.set_page_config(
    page_title="RAG Evaluation Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================== SESSION STATE INITIALIZATION ====================
def initialize_session_state():
    """Initialize all session state variables."""
    if 'chunks' not in st.session_state:
        st.session_state.chunks = []

    if 'vector_store' not in st.session_state:
        st.session_state.vector_store = None

    if 'embedder' not in st.session_state:
        st.session_state.embedder = None

    if 'history' not in st.session_state:
        st.session_state.history = []

    if 'documents_processed' not in st.session_state:
        st.session_state.documents_processed = False

    if 'generator' not in st.session_state:
        st.session_state.generator = None

    if 'evaluator' not in st.session_state:
        st.session_state.evaluator = None


# ==================== HELPER FUNCTIONS ====================
def check_api_key() -> bool:
    """
    Check if Gemini API key is available.

    Returns:
        bool: True if API key is set, False otherwise
    """
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        st.error(
            "⚠️ **Gemini API Key Not Found**\n\n"
            "Please set your GEMINI_API_KEY environment variable:\n"
            "1. Create a `.env` file in the project root\n"
            "2. Add: `GEMINI_API_KEY=your-api-key-here`\n"
            "3. Restart the application"
        )
        return False
    return True


def initialize_components(embedding_model: str) -> bool:
    """
    Initialize embedder, generator, and evaluator components with Gemini.

    Args:
        embedding_model: Name of the Gemini embedding model to use

    Returns:
        bool: True if initialization successful, False otherwise
    """
    try:
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            st.error("Gemini API key not found")
            return False

        # Initialize embedder
        st.session_state.embedder = EmbeddingModel(
            model_name=embedding_model,
            api_key=api_key
        )

        # Initialize generator
        st.session_state.generator = RAGGenerator(
            api_key=api_key,
            model="gemini-2.0-flash-exp"
        )

        # Initialize evaluator
        st.session_state.evaluator = RAGEvaluator(api_key=api_key)

        return True

    except Exception as e:
        st.error(f"Failed to initialize components: {str(e)}")
        return False


def process_documents(
    uploaded_files,
    chunk_strategy: str,
    chunk_size: int,
    overlap: int
) -> bool:
    """
    Process uploaded documents: load, chunk, embed, and store.

    Args:
        uploaded_files: List of uploaded file objects
        chunk_strategy: Chunking strategy name
        chunk_size: Target chunk size in tokens
        overlap: Overlap between chunks in tokens

    Returns:
        bool: True if processing successful, False otherwise
    """
    try:
        all_chunks = []

        # Process each uploaded file
        for uploaded_file in uploaded_files:
            # Save uploaded file temporarily
            temp_path = f"temp_{uploaded_file.name}"
            with open(temp_path, "wb") as f:
                f.write(uploaded_file.getbuffer())

            try:
                # Load document
                text = load_document(temp_path)

                # Select chunker based on strategy
                if chunk_strategy == "Fixed-size":
                    chunker = FixedSizeChunker()
                elif chunk_strategy == "Sentence-based":
                    chunker = SentenceChunker()
                elif chunk_strategy == "Recursive character":
                    chunker = RecursiveCharacterChunker()
                elif chunk_strategy == "Semantic":
                    chunker = SemanticChunker()
                else:
                    st.error(f"Unknown chunking strategy: {chunk_strategy}")
                    return False

                # Chunk the document
                chunks = chunker.chunk(text, chunk_size=chunk_size, overlap=overlap)

                # Add source file metadata with unique chunk IDs
                for idx, chunk in enumerate(chunks):
                    chunk['source_file'] = uploaded_file.name
                    chunk['chunk_id'] = f"{uploaded_file.name}_{idx}"

                all_chunks.extend(chunks)

            finally:
                # Clean up temp file
                if os.path.exists(temp_path):
                    os.remove(temp_path)

        if not all_chunks:
            st.error("No chunks were created from the uploaded documents.")
            return False

        # Store chunks in session state
        st.session_state.chunks = all_chunks

        # Generate embeddings for all chunks
        chunk_texts = [chunk['text'] for chunk in all_chunks]
        embeddings = st.session_state.embedder.embed_batch(chunk_texts)

        # Initialize vector store and add chunks
        st.session_state.vector_store = VectorStore(collection_name="rag_docs")
        st.session_state.vector_store.add_chunks(all_chunks, embeddings)

        st.session_state.documents_processed = True
        return True

    except Exception as e:
        st.error(f"Error processing documents: {str(e)}")
        return False


def run_evaluation(question: str, top_k: int) -> Optional[Dict]:
    """
    Run complete evaluation pipeline: embed, retrieve, generate, evaluate.

    Args:
        question: User's question
        top_k: Number of chunks to retrieve

    Returns:
        Dict: Evaluation results or None if failed
    """
    try:
        # Embed question
        question_embedding = st.session_state.embedder.embed_text(question)

        # Retrieve relevant chunks (local operation, no delay needed)
        retrieved = st.session_state.vector_store.retrieve(
            query_embedding=question_embedding,
            top_k=top_k
        )

        # Extract chunk texts for generation
        context_chunks = [chunk['text'] for chunk in retrieved]

        # Small delay between embedding and generation API calls
        time.sleep(1)

        # Generate answer
        generation_result = st.session_state.generator.generate_answer(
            question=question,
            context_chunks=context_chunks
        )

        # Delay between generation and evaluation to avoid rate limiting
        time.sleep(4)

        # Evaluate
        evaluation_scores = st.session_state.evaluator.evaluate_all(
            question=question,
            answer=generation_result['answer'],
            context_chunks=context_chunks,
            latency_ms=generation_result['latency_ms']
        )

        # Combine results
        result = {
            'question': question,
            'answer': generation_result['answer'],
            'retrieved_chunks': retrieved,
            'scores': evaluation_scores,
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        return result

    except Exception as e:
        import traceback
        traceback.print_exc()
        st.error(f"Error during evaluation: {str(e)}")
        return None


# ==================== MAIN APPLICATION ====================
def main():
    """Main application entry point."""

    # Initialize session state
    initialize_session_state()

    # Apply custom CSS
    st.markdown(get_custom_css(), unsafe_allow_html=True)

    # ==================== HEADER ====================
    st.markdown(
        """
        <div style="text-align: center; padding: 1.5rem 0 0.5rem 0;">
            <h1 style="
                background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #00C8B4 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
                font-size: 2.8rem;
                font-weight: 800;
                margin-bottom: 0.3rem;
                letter-spacing: -0.5px;
            ">📊 RAG Evaluation Dashboard</h1>
            <p style="
                font-size: 1.15rem;
                color: #B0B0B0;
                margin-bottom: 0.4rem;
                font-weight: 300;
            ">Evaluate and optimize your Retrieval-Augmented Generation pipeline</p>
            <p style="
                font-size: 0.95rem;
                color: #888;
                max-width: 700px;
                margin: 0 auto 1rem auto;
                line-height: 1.5;
            ">Upload documents, configure your pipeline with Google Gemini, and measure performance across
            <strong style="color:#00C8B4;">Faithfulness</strong>,
            <strong style="color:#667eea;">Answer Relevancy</strong>,
            <strong style="color:#764ba2;">Context Precision</strong>, and
            <strong style="color:#f5a623;">Latency</strong>.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    # ==================== SIDEBAR ====================
    with st.sidebar:
        st.markdown(
            """
            <div style="text-align: center; padding: 0.5rem 0 1rem 0;">
                <h2 style="margin-bottom: 0.2rem;">⚙️ Configuration</h2>
                <p style="font-size: 0.85rem; color: #999;">Configure your RAG pipeline settings</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        # Status indicator
        if st.session_state.documents_processed:
            st.success("✅ Documents Processed — Ready to evaluate")
        else:
            st.warning("⏳ Awaiting Documents — Upload files to begin")

        st.markdown("---")

        # ---- Document Upload Section ----
        st.markdown(
            """
            <p style="font-weight: 600; font-size: 1rem; margin-bottom: 0.2rem;">📄 Document Upload</p>
            <p style="font-size: 0.8rem; color: #999; margin-top: 0;">
                Upload PDF or TXT files for processing
            </p>
            """,
            unsafe_allow_html=True
        )
        uploaded_files = st.file_uploader(
            "Upload Documents",
            type=['pdf', 'txt'],
            accept_multiple_files=True,
            help="Select one or more PDF/TXT documents to process through the RAG pipeline",
            label_visibility="collapsed"
        )

        if uploaded_files:
            st.caption(f"📎 {len(uploaded_files)} file(s) selected")

        st.divider()

        # ---- Chunking Configuration ----
        st.markdown(
            """
            <p style="font-weight: 600; font-size: 1rem; margin-bottom: 0.2rem;">✂️ Chunking Strategy</p>
            <p style="font-size: 0.8rem; color: #999; margin-top: 0;">
                Control how documents are split into retrievable segments
            </p>
            """,
            unsafe_allow_html=True
        )

        chunk_strategy = st.selectbox(
            "Strategy",
            options=["Fixed-size", "Sentence-based", "Recursive character", "Semantic"],
            help="Choose how to split documents into chunks"
        )

        chunk_size = st.selectbox(
            "Chunk Size (tokens)",
            options=[256, 512, 1024],
            index=1,
            help="Target size for each chunk — larger chunks provide more context but reduce precision"
        )

        overlap = st.slider(
            "Overlap Tokens",
            min_value=0,
            max_value=100,
            value=50,
            step=10,
            help="Token overlap between adjacent chunks to preserve context continuity"
        )

        st.divider()

        # ---- Embedding & Retrieval Configuration ----
        st.markdown(
            """
            <p style="font-weight: 600; font-size: 1rem; margin-bottom: 0.2rem;">🔧 Embedding & Retrieval</p>
            <p style="font-size: 0.8rem; color: #999; margin-top: 0;">
                Select the embedding model and retrieval depth
            </p>
            """,
            unsafe_allow_html=True
        )

        embedding_model = st.selectbox(
            "Embedding Model",
            options=[
                "models/gemini-embedding-001"
            ],
            format_func=lambda x: "Gemini Embedding 001",
            help="Google Gemini embedding model for semantic vector representations"
        )

        top_k = st.select_slider(
            "Top-K Results",
            options=[3, 5, 10],
            value=5,
            help="Number of most relevant chunks to retrieve for answer generation"
        )

        st.divider()

        # ---- Generation Model ----
        st.markdown(
            """
            <p style="font-weight: 600; font-size: 1rem; margin-bottom: 0.2rem;">🤖 Generation Model</p>
            <p style="font-size: 0.8rem; color: #999; margin-top: 0;">
                LLM used for answer generation and evaluation
            </p>
            """,
            unsafe_allow_html=True
        )
        st.info("**gemini-2.0-flash-exp**\n\nOptimized for speed, cost, and quality")

        st.markdown("---")

        # ---- Process Documents Button ----
        if uploaded_files:
            st.markdown(
                '<p style="font-size: 0.85rem; color: #aaa; text-align: center;">Ready to process your documents</p>',
                unsafe_allow_html=True
            )
            process_btn = st.button("🚀 Process Documents", use_container_width=True, type="primary")
        else:
            st.markdown(
                '<p style="font-size: 0.85rem; color: #aaa; text-align: center;">Upload documents above to get started</p>',
                unsafe_allow_html=True
            )
            process_btn = False

    # ==================== API KEY CHECK ====================
    if not check_api_key():
        st.stop()

    # ==================== PROCESS DOCUMENTS HANDLER ====================
    if process_btn and uploaded_files:
        with st.spinner("🔄 Initializing components and processing documents..."):
            # Initialize components if needed
            if st.session_state.embedder is None:
                if not initialize_components(embedding_model):
                    st.stop()

            # Process documents
            if process_documents(uploaded_files, chunk_strategy, chunk_size, overlap):
                st.success(
                    f"✅ Successfully processed **{len(uploaded_files)}** document(s) "
                    f"into **{len(st.session_state.chunks)}** chunks!"
                )
                st.balloons()
            else:
                st.warning("⚠️ Document processing encountered issues. Check the error messages above.")

    # ==================== MAIN CONTENT TABS ====================
    tab1, tab2, tab3, tab4 = st.tabs([
        "📝 Documents",
        "🔍 Evaluate",
        "⚖️ Compare",
        "📊 History"
    ])

    # ==================== TAB 1: DOCUMENT PROCESSING ====================
    with tab1:
        st.markdown(
            """
            <h3 style="margin-bottom: 0.2rem;">📝 Document Processing</h3>
            <p style="color: #999; font-size: 0.9rem;">View your processed document chunks and statistics</p>
            """,
            unsafe_allow_html=True
        )

        if not st.session_state.documents_processed:
            st.markdown("---")
            st.info(
                "👈 **Get started by uploading documents in the sidebar.**\n\n"
                "Once uploaded, click **Process Documents** to:\n\n"
                "1. 📄 Load your documents (PDF or TXT)\n"
                "2. ✂️ Split them into chunks using your chosen strategy\n"
                "3. 🧬 Generate embeddings using Google Gemini\n"
                "4. 💾 Store vectors in the in-memory database for retrieval"
            )
        else:
            st.markdown("---")
            st.markdown(
                '<p style="color: #4CAF50; font-weight: 600; font-size: 0.95rem;">'
                '✅ Documents processed and indexed successfully</p>',
                unsafe_allow_html=True
            )

            # Statistics row
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric(
                    "Total Chunks",
                    len(st.session_state.chunks),
                    help="Total number of text chunks created from your documents"
                )
            with col2:
                avg_tokens = sum(
                    chunk['token_count'] for chunk in st.session_state.chunks
                ) / len(st.session_state.chunks)
                st.metric(
                    "Avg Tokens/Chunk",
                    f"{avg_tokens:.0f}",
                    help="Average number of tokens per chunk"
                )
            with col3:
                total_tokens = sum(
                    chunk['token_count'] for chunk in st.session_state.chunks
                )
                st.metric(
                    "Total Tokens",
                    total_tokens,
                    help="Total token count across all chunks"
                )

            st.divider()

            # Chunk preview
            if st.session_state.chunks:
                st.markdown("#### 🔎 Chunk Preview")
                render_chunk_preview(st.session_state.chunks, max_display=5)

    # ==================== TAB 2: EVALUATION ====================
    with tab2:
        st.markdown(
            """
            <h3 style="margin-bottom: 0.2rem;">🔍 RAG Pipeline Evaluation</h3>
            <p style="color: #999; font-size: 0.9rem;">Ask questions and evaluate retrieval + generation quality</p>
            """,
            unsafe_allow_html=True
        )

        if not st.session_state.documents_processed:
            st.markdown("---")
            st.warning(
                "⚠️ **Please process documents first.**\n\n"
                "Go to the sidebar, upload your documents, and click **Process Documents** before running evaluations."
            )
        else:
            # Initialize components if needed
            if st.session_state.embedder is None:
                with st.spinner("Initializing components..."):
                    if not initialize_components(embedding_model):
                        st.stop()

            st.markdown("---")

            # Question input
            question = st.text_input(
                "💬 Enter your question:",
                placeholder="e.g., What is the main topic of the documents?",
                help="Ask a question about your uploaded documents to evaluate the RAG pipeline"
            )

            # Evaluate button
            if st.button("🔍 Evaluate", use_container_width=True, type="primary"):
                if not question:
                    st.error("❌ Please enter a question before running evaluation.")
                else:
                    with st.spinner("🧠 Running evaluation pipeline — embedding → retrieving → generating → scoring..."):
                        result = run_evaluation(question, top_k)

                        if result:
                            # Display results
                            st.divider()
                            render_evaluation_results(
                                scores=result['scores'],
                                answer=result['answer'],
                                retrieved_chunks=result['retrieved_chunks']
                            )

                            # Add to history
                            history_entry = {
                                'timestamp': result['timestamp'],
                                'question': question,
                                'answer': result['answer'],
                                'faithfulness': result['scores']['faithfulness'],
                                'answer_relevancy': result['scores']['answer_relevancy'],
                                'context_precision': result['scores']['context_precision'],
                                'latency_ms': result['scores']['latency_ms']
                            }
                            st.session_state.history.append(history_entry)

    # ==================== TAB 3: COMPARISON MODE ====================
    with tab3:
        st.markdown(
            """
            <h3 style="margin-bottom: 0.2rem;">⚖️ Configuration Comparison</h3>
            <p style="color: #999; font-size: 0.9rem;">Compare two retrieval configurations side-by-side to find the optimal setup</p>
            """,
            unsafe_allow_html=True
        )

        if not st.session_state.documents_processed:
            st.markdown("---")
            st.warning(
                "⚠️ **Please process documents first.**\n\n"
                "Go to the sidebar, upload your documents, and click **Process Documents** before running comparisons."
            )
        else:
            st.markdown("---")
            st.markdown(
                '<p style="font-size: 0.9rem; color: #aaa;">'
                '🔬 Run the same question with different Top-K settings to compare retrieval quality and generation accuracy.</p>',
                unsafe_allow_html=True
            )

            # Shared question input
            comparison_question = st.text_input(
                "💬 Question for comparison:",
                placeholder="Enter a question to evaluate with both configurations",
                key="comparison_question",
                help="This question will be used for both Configuration A and Configuration B"
            )

            st.divider()

            # Two columns for configurations
            col1, col2 = st.columns(2)

            with col1:
                st.markdown("#### 🅰️ Configuration A")
                config_a_top_k = st.select_slider(
                    "Top-K",
                    options=[3, 5, 10],
                    value=3,
                    key="config_a_top_k",
                    help="Number of chunks to retrieve for Config A"
                )

                run_a = st.button("▶️ Run Config A", key="run_a", use_container_width=True)

            with col2:
                st.markdown("#### 🅱️ Configuration B")
                config_b_top_k = st.select_slider(
                    "Top-K",
                    options=[3, 5, 10],
                    value=10,
                    key="config_b_top_k",
                    help="Number of chunks to retrieve for Config B"
                )

                run_b = st.button("▶️ Run Config B", key="run_b", use_container_width=True)

            # Initialize comparison results in session state
            if 'comparison_results' not in st.session_state:
                st.session_state.comparison_results = {'a': None, 'b': None}

            # Run evaluations
            if run_a and comparison_question:
                with st.spinner("⏳ Running Configuration A..."):
                    if st.session_state.embedder is None:
                        initialize_components(embedding_model)
                    result = run_evaluation(comparison_question, config_a_top_k)
                    if result:
                        st.session_state.comparison_results['a'] = result  # type: ignore
                        st.success("✅ Configuration A complete!")

            if run_b and comparison_question:
                with st.spinner("⏳ Running Configuration B..."):
                    if st.session_state.embedder is None:
                        initialize_components(embedding_model)
                    result = run_evaluation(comparison_question, config_b_top_k)
                    if result:
                        st.session_state.comparison_results['b'] = result  # type: ignore
                        st.success("✅ Configuration B complete!")

            # Display comparison if both results available
            result_a = st.session_state.comparison_results.get('a')
            result_b = st.session_state.comparison_results.get('b')

            if result_a and result_b:
                st.divider()

                config_a = {
                    'chunk_strategy': chunk_strategy,
                    'chunk_size': chunk_size,
                    'chunk_overlap': overlap,
                    'embedding_model': embedding_model,
                    'top_k': config_a_top_k
                }

                config_b = {
                    'chunk_strategy': chunk_strategy,
                    'chunk_size': chunk_size,
                    'chunk_overlap': overlap,
                    'embedding_model': embedding_model,
                    'top_k': config_b_top_k
                }

                # Normalize scores to 0-100 scale for comparison
                scores_a = {
                    k: v if k == 'latency_ms' else v
                    for k, v in result_a['scores'].items()
                }
                scores_b = {
                    k: v if k == 'latency_ms' else v
                    for k, v in result_b['scores'].items()
                }

                render_comparison_table(config_a, config_b, scores_a, scores_b)

    # ==================== TAB 4: RESULTS HISTORY ====================
    with tab4:
        st.markdown(
            """
            <h3 style="margin-bottom: 0.2rem;">📊 Evaluation History</h3>
            <p style="color: #999; font-size: 0.9rem;">Track and export your evaluation results over time</p>
            """,
            unsafe_allow_html=True
        )

        if not st.session_state.history:
            st.markdown("---")
            st.info(
                "📭 **No evaluation history yet.**\n\n"
                "Run evaluations in the **Evaluate** tab to build your history. "
                "Results are tracked with timestamps, scores, and latency metrics."
            )
        else:
            st.markdown("---")

            # Display history table
            df = render_history_table(st.session_state.history)

            st.divider()

            # Action buttons
            col1, col2 = st.columns(2)
            with col1:
                if st.button("🗑️ Clear History", use_container_width=True):
                    st.session_state.history = []
                    st.rerun()

            with col2:
                if df is not None:
                    csv = df.to_csv(index=False)
                    st.download_button(
                        label="📥 Export CSV",
                        data=csv,
                        file_name=f"rag_evaluation_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv",
                        use_container_width=True
                    )

    # ==================== FOOTER ====================
    st.divider()
    st.markdown(
        """
        <div style="text-align: center; padding: 2rem 0 1rem 0; color: #888;">
            <p style="margin-bottom: 0.5rem; font-size: 1rem;">
                <strong style="color: #B0B0B0;">RAG Evaluation Dashboard</strong>
                <span style="margin: 0 0.5rem;">•</span>
                Built with ❤️ using Streamlit & Google Gemini
            </p>
            <p style="font-size: 0.88rem; margin-bottom: 0.8rem; color: #777;">
                Measure, compare, and optimize your RAG pipelines with confidence
            </p>
            <p style="font-size: 0.85rem;">
                <a href="https://github.com" target="_blank" style="color: #667eea; text-decoration: none; font-weight: 500;">
                    📚 Documentation
                </a>
                <span style="margin: 0 0.75rem; color: #555;">|</span>
                <a href="https://github.com" target="_blank" style="color: #667eea; text-decoration: none; font-weight: 500;">
                    💻 GitHub
                </a>
                <span style="margin: 0 0.75rem; color: #555;">|</span>
                <a href="https://github.com" target="_blank" style="color: #667eea; text-decoration: none; font-weight: 500;">
                    🐛 Report Issue
                </a>
            </p>
            <p style="font-size: 0.78rem; color: #666; margin-top: 0.8rem;">
                © 2024 RAG Eval Dashboard — All rights reserved
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )


# ==================== RUN APPLICATION ====================
if __name__ == "__main__":
    main()
