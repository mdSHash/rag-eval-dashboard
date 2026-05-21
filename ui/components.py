"""
Modern, polished UI components for the RAG Evaluation Dashboard.
Provides gauge charts, chunk previews, comparison tables, and evaluation result displays.
"""

from typing import List, Dict, Optional
from datetime import datetime

import streamlit as st
import plotly.graph_objects as go
import pandas as pd


def render_metric_gauge(label: str, score: float, description: str = "") -> None:
    """Plotly gauge chart for a metric score (0-100 scale)."""
    # Determine color based on score
    if score < 50:
        bar_color = "#ef4444"
    elif score < 75:
        bar_color = "#f59e0b"
    else:
        bar_color = "#10b981"

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        title={"text": label, "font": {"size": 16, "color": "#f1f5f9"}},
        number={"font": {"size": 36, "color": "#f1f5f9"}, "suffix": ""},
        gauge={
            "axis": {
                "range": [0, 100],
                "tickwidth": 1,
                "tickcolor": "#475569",
                "tickfont": {"color": "#94a3b8"},
            },
            "bar": {"color": bar_color, "thickness": 0.6},
            "bgcolor": "rgba(30, 41, 59, 0.5)",
            "borderwidth": 0,
            "steps": [
                {"range": [0, 50], "color": "rgba(239, 68, 68, 0.15)"},
                {"range": [50, 75], "color": "rgba(245, 158, 11, 0.15)"},
                {"range": [75, 100], "color": "rgba(16, 185, 129, 0.15)"},
            ],
            "threshold": {
                "line": {"color": "#8b5cf6", "width": 3},
                "thickness": 0.8,
                "value": score,
            },
        },
    ))

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": "#f1f5f9"},
        height=220,
        margin=dict(l=20, r=20, t=40, b=10),
    )

    st.plotly_chart(fig, use_container_width=True)

    if description:
        st.caption(description)


def render_chunk_preview(chunks: List[Dict], max_display: int = 5) -> None:
    """Display chunk previews with expandable sections."""
    st.subheader("📄 Document Chunks")

    if not chunks:
        st.info("No chunks to display. Upload a document and configure chunking to see results.")
        return

    display_count = min(max_display, len(chunks))
    st.markdown(f"Showing **{display_count}** of **{len(chunks)}** chunks")

    for i, chunk in enumerate(chunks[:max_display]):
        try:
            text = chunk.get("text") or chunk.get("content", "")
            token_count = chunk.get("tokens", len(text.split()))
            metadata = chunk.get("metadata", {})

            with st.expander(f"📝 Chunk {i + 1} — {token_count} tokens"):
                st.markdown(
                    f'<div class="chunk-card"><p>{text}</p></div>',
                    unsafe_allow_html=True,
                )
                if metadata:
                    st.markdown("**Metadata:**")
                    for key, value in metadata.items():
                        st.markdown(f"- `{key}`: {value}")
        except Exception:
            st.warning(f"Could not render chunk {i + 1}")


def render_retrieved_chunks(chunks: List[Dict]) -> None:
    """Display retrieved chunks with similarity scores."""
    st.subheader("🎯 Retrieved Context")

    if not chunks:
        st.info("No chunks retrieved")
        return

    for i, chunk in enumerate(chunks):
        try:
            score = chunk.get("similarity_score") or chunk.get("score", 0)
            text = chunk.get("text") or chunk.get("content", "")
            preview = text[:300] + ("..." if len(text) > 300 else "")

            # Determine badge class
            if score >= 0.75:
                badge_class = "score-badge score-badge-high"
            elif score >= 0.5:
                badge_class = "score-badge score-badge-medium"
            else:
                badge_class = "score-badge score-badge-low"

            with st.container():
                st.markdown(
                    f"""
                    <div class="result-card" style="margin-bottom: 0.75rem; padding: 1rem;">
                        <div style="display: flex; align-items: center; gap: 0.75rem; margin-bottom: 0.5rem;">
                            <span style="font-weight: 700; font-size: 1.1rem; color: #f1f5f9;">#{i + 1}</span>
                            <span class="{badge_class}">{score:.3f}</span>
                        </div>
                        <p style="color: #cbd5e1; margin: 0; font-size: 0.9rem; line-height: 1.5;">{preview}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        except Exception:
            st.warning(f"Could not render retrieved chunk {i + 1}")


def render_comparison_table(config1: Dict, config2: Dict, scores1: Dict, scores2: Dict) -> None:
    """Side-by-side comparison of two configurations."""
    st.subheader("⚖️ Configuration Comparison")

    col_a, col_b = st.columns(2)

    config_params = ["chunk_strategy", "chunk_size", "chunk_overlap", "embedding_model", "top_k"]

    with col_a:
        st.markdown("### 🅰️ Configuration A")
        for param in config_params:
            value = config1.get(param, "—")
            st.markdown(f"**{param}:** `{value}`")

    with col_b:
        st.markdown("### 🅱️ Configuration B")
        for param in config_params:
            value = config2.get(param, "—")
            st.markdown(f"**{param}:** `{value}`")

    st.divider()

    # Scores comparison
    metrics = ["faithfulness", "answer_relevancy", "context_precision"]
    rows = []

    a_wins = 0
    b_wins = 0

    for metric in metrics:
        s1 = scores1.get(metric, 0)
        s2 = scores2.get(metric, 0)

        if s1 > s2:
            winner = "🏆 Config A"
            a_wins += 1
        elif s2 > s1:
            winner = "🏆 Config B"
            b_wins += 1
        else:
            winner = "🤝 Tie"

        rows.append({
            "Metric": metric.replace("_", " ").title(),
            "Config A": f"{s1 * 100:.1f}%",
            "Config B": f"{s2 * 100:.1f}%",
            "Winner": winner,
        })

    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)

    st.divider()

    # Overall winner
    if a_wins > b_wins:
        st.markdown(
            '<div class="badge badge-success">🏆 Overall Winner: Configuration A</div>',
            unsafe_allow_html=True,
        )
    elif b_wins > a_wins:
        st.markdown(
            '<div class="badge badge-success">🏆 Overall Winner: Configuration B</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div class="badge badge-info">🤝 Overall Result: Tie</div>',
            unsafe_allow_html=True,
        )


def render_evaluation_results(scores: Dict, answer: str, retrieved_chunks: List[Dict]) -> None:
    """Full evaluation results display."""
    st.subheader("📊 Evaluation Results")

    # Metrics gauges
    col1, col2, col3 = st.columns(3)

    with col1:
        render_metric_gauge(
            "Faithfulness",
            scores.get("faithfulness", 0) * 100,
            "How factually consistent is the answer with the context",
        )

    with col2:
        render_metric_gauge(
            "Answer Relevancy",
            scores.get("answer_relevancy", 0) * 100,
            "How relevant is the answer to the question",
        )

    with col3:
        render_metric_gauge(
            "Context Precision",
            scores.get("context_precision", 0) * 100,
            "How precise is the retrieved context",
        )

    st.divider()

    # Answer section
    st.markdown("#### 💬 Generated Answer")
    st.markdown(
        f'<div class="answer-box">{answer}</div>',
        unsafe_allow_html=True,
    )

    st.divider()

    # Latency section
    latency_ms = scores.get("latency_ms", scores.get("latency", 0) * 1000)
    st.metric("⚡ Response Time", f"{latency_ms:.0f} ms")

    st.divider()

    # Retrieved chunks
    render_retrieved_chunks(retrieved_chunks)


def render_history_table(history: List[Dict]) -> Optional[pd.DataFrame]:
    """History table with download capability."""
    st.subheader("📈 Evaluation History")

    if not history:
        st.info("No evaluation history yet. Run an evaluation to see results here.")
        return None

    try:
        rows = []
        for entry in history:
            scores = entry.get("scores", entry)
            rows.append({
                "Timestamp": entry.get("timestamp", "—"),
                "Question": entry.get("question", "—"),
                "Faithfulness (%)": f"{scores.get('faithfulness', 0) * 100:.1f}",
                "Answer Relevancy (%)": f"{scores.get('answer_relevancy', 0) * 100:.1f}",
                "Context Precision (%)": f"{scores.get('context_precision', 0) * 100:.1f}",
                "Latency (ms)": f"{scores.get('latency_ms', scores.get('latency', 0) * 1000):.0f}",
            })

        df = pd.DataFrame(rows)
        st.dataframe(df, use_container_width=True, hide_index=True)

        csv = df.to_csv(index=False)
        st.download_button(
            "📥 Export as CSV",
            csv,
            f"rag_eval_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            "text/csv",
        )

        return df

    except Exception as e:
        st.error(f"Error rendering history: {e}")
        return None
