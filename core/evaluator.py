"""
RAG Evaluation Module

This module provides the RAGEvaluator class for evaluating RAG pipeline quality
using 4 key metrics: faithfulness, answer relevancy, context precision, and latency.
"""

import re
import time
from typing import Dict, List

import google.generativeai as genai
import numpy as np
from google.api_core import exceptions as google_exceptions
from sklearn.metrics.pairwise import cosine_similarity


class RAGEvaluator:
    """
    Comprehensive RAG evaluation system that measures pipeline quality using
    multiple metrics including LLM-as-judge and embedding-based approaches.
    """

    def __init__(self, api_key: str):
        """
        Initialize the RAG evaluator with Google Gemini.

        Args:
            api_key: Google Gemini API key for LLM-as-judge and embeddings
        """
        genai.configure(api_key=api_key)
        # Use gemini-2.0-flash for evaluation (stable model)
        self.model = genai.GenerativeModel("gemini-2.0-flash")
        # Embedding model for answer relevancy
        self.embedding_model_name = "models/gemini-embedding-001"

    def _call_with_retry(self, func, max_retries: int = 5, initial_delay: float = 4.0):
        """Call Gemini APIs with exponential backoff for rate-limit errors only."""
        last_exception = None
        for attempt in range(max_retries):
            try:
                return func()
            except google_exceptions.ResourceExhausted as e:
                last_exception = e
                if attempt == max_retries - 1:
                    raise  # Re-raise the original ResourceExhausted error
                time.sleep(initial_delay * (2 ** attempt))
            except Exception as e:
                last_exception = e
                error_msg = str(e).lower()
                is_rate_limit = (
                    'rate limit' in error_msg or
                    'resource exhausted' in error_msg or
                    '429' in error_msg or
                    'quota' in error_msg
                )
                if is_rate_limit and attempt < max_retries - 1:
                    delay = initial_delay * (2 ** attempt)
                    time.sleep(delay)
                    continue
                else:
                    # Not a rate limit error, or last retry — raise immediately
                    raise
        if last_exception is not None:
            raise last_exception
        raise RuntimeError("Gemini API call failed without a response")

    def _parse_score(self, response_text: str) -> float:
        """
        Parse a numeric score from LLM response text.

        Handles various formats like "85", "Score: 85", "85/100", "85.5", etc.

        Args:
            response_text: Raw text response from LLM

        Returns:
            Parsed score as float (0-100 range)
        """
        try:
            # Remove common prefixes and clean the text
            text = response_text.strip().lower()
            text = re.sub(r'^(score|rating|answer):\s*', '', text)
            
            # Extract first number found (handles formats like "85/100", "85.5", etc.)
            match = re.search(r'(\d+\.?\d*)', text)
            if match:
                score = float(match.group(1))
                # Ensure score is in 0-100 range
                return max(0.0, min(100.0, score))
            
            # If no number found, return 0
            return 0.0
        except Exception:
            return 0.0

    def _get_embedding(self, text: str, task_type: str = "retrieval_document") -> np.ndarray:
        """
        Get embedding vector for text using Gemini's embedding model.

        Args:
            text: Text to embed
            task_type: Task type for embedding ("retrieval_query" or "retrieval_document")

        Returns:
            Numpy array of embedding vector

        Raises:
            Exception: If embedding generation fails
        """
        try:
            result = self._call_with_retry(
                lambda: genai.embed_content(
                    model=self.embedding_model_name,
                    content=text,
                    task_type=task_type
                ),
                max_retries=5,
                initial_delay=4
            )
            if not result or 'embedding' not in result:
                raise Exception("Empty or invalid embedding response")
            return np.array(result['embedding'])
        except Exception as e:
            raise Exception(f"Failed to generate embedding: {str(e)}")

    def _call_llm_judge(self, prompt: str, max_retries: int = 5) -> str:
        """
        Call Gemini LLM for judging with retry logic.

        Args:
            prompt: Prompt to send to the LLM
            max_retries: Maximum number of retry attempts

        Returns:
            Response text from LLM (returns "50" as fallback on failure)

        Raises:
            Exception: If all retry attempts fail
        """
        try:
            response = self._call_with_retry(
                lambda: self.model.generate_content(prompt),
                max_retries=max_retries,
                initial_delay=4
            )

            if not response or not hasattr(response, 'text') or response.text is None:
                print("Warning: Empty or None response from Gemini judge")
                return "50"

            if not response.text:
                if hasattr(response, 'prompt_feedback'):
                    print(f"Warning: Response blocked by safety filters: {response.prompt_feedback}")
                else:
                    print("Warning: Empty response text from Gemini judge")
                return "50"

            return response.text
        except Exception as e:
            print(f"Error in LLM judge after retries: {e}")
            return "50"

    def evaluate_faithfulness(self, answer: str, context_chunks: List[str]) -> float:
        """
        Evaluate if the answer is grounded in the provided context using LLM-as-judge.

        Args:
            answer: Generated answer to evaluate
            context_chunks: Context chunks used to generate the answer

        Returns:
            Faithfulness score (0-100): Higher means answer is better supported by context

        Raises:
            Exception: If evaluation fails
        """
        try:
            context = "\n\n".join(context_chunks)
            
            prompt = (
                f"Rate from 0 to 100: Is this answer fully supported by the context? "
                f"Provide only a numeric score between 0 and 100.\n\n"
                f"Answer: {answer}\n\n"
                f"Context: {context}\n\n"
                f"Score:"
            )

            score_text = self._call_llm_judge(prompt)
            return self._parse_score(score_text)

        except Exception as e:
            # Return fallback score on error
            print(f"Warning: Faithfulness evaluation failed: {str(e)}")
            return 50.0  # Neutral fallback score

    def evaluate_answer_relevancy(self, question: str, answer: str) -> float:
        """
        Evaluate how relevant the answer is to the question using cosine similarity
        of embeddings.

        Args:
            question: Original question
            answer: Generated answer

        Returns:
            Answer relevancy score (0-100): Higher means answer better addresses question

        Raises:
            Exception: If evaluation fails
        """
        try:
            # Get embeddings for question and answer
            question_embedding = self._get_embedding(question, task_type="retrieval_query")
            time.sleep(0.3)  # Add delay between embedding API calls
            answer_embedding = self._get_embedding(answer, task_type="retrieval_document")

            # Validate embeddings are not None or empty
            if question_embedding is None or len(question_embedding) == 0:
                print("Warning: Failed to get valid question embedding")
                return 50.0
            
            if answer_embedding is None or len(answer_embedding) == 0:
                print("Warning: Failed to get valid answer embedding")
                return 50.0

            # Reshape for cosine_similarity (expects 2D arrays)
            question_embedding = question_embedding.reshape(1, -1)
            answer_embedding = answer_embedding.reshape(1, -1)

            # Calculate cosine similarity
            similarity = cosine_similarity(question_embedding, answer_embedding)[0][0]

            # Convert similarity to 0-100 scale
            # Cosine similarity is typically in [0, 1] for text embeddings
            score = max(0.0, min(100.0, similarity * 100))

            return score

        except Exception as e:
            # Return fallback score on error
            print(f"Warning: Answer relevancy evaluation failed: {str(e)}")
            return 50.0  # Neutral fallback score

    def evaluate_context_precision(self, question: str, context_chunks: List[str]) -> float:
        """
        Evaluate how relevant the retrieved context chunks are to the question
        using LLM-as-judge.

        Args:
            question: Original question
            context_chunks: Retrieved context chunks to evaluate

        Returns:
            Context precision score (0-100): Higher means retrieved chunks are more relevant

        Raises:
            Exception: If evaluation fails
        """
        try:
            if not context_chunks:
                return 0.0

            scores = []
            
            for chunk in context_chunks:
                try:
                    prompt = (
                        f"Rate from 0 to 100: Is this context relevant to answering the question? "
                        f"Provide only a numeric score between 0 and 100.\n\n"
                        f"Question: {question}\n\n"
                        f"Context: {chunk}\n\n"
                        f"Score:"
                    )

                    score_text = self._call_llm_judge(prompt)
                    score = self._parse_score(score_text)
                    scores.append(score)
                    time.sleep(0.5)  # Add delay after successful chunk evaluation
                    
                except Exception as chunk_error:
                    print(f"Warning: Failed to evaluate chunk: {str(chunk_error)}")
                    # Use neutral score for failed chunks
                    scores.append(50.0)

            # Return average score across all chunks
            if scores:
                return sum(scores) / len(scores)
            return 0.0

        except Exception as e:
            # Return fallback score on error
            print(f"Warning: Context precision evaluation failed: {str(e)}")
            return 50.0  # Neutral fallback score

    def evaluate_all(
        self,
        question: str,
        answer: str,
        context_chunks: List[str],
        latency_ms: float
    ) -> Dict:
        """
        Run all evaluation metrics and return comprehensive results.

        Args:
            question: Original question
            answer: Generated answer
            context_chunks: Retrieved context chunks
            latency_ms: Generation latency in milliseconds

        Returns:
            Dictionary containing all metric scores:
                - faithfulness: 0-100 score
                - answer_relevancy: 0-100 score
                - context_precision: 0-100 score
                - latency: 0-100 scaled score
                - latency_ms: Raw latency in milliseconds

        Raises:
            Exception: If any evaluation fails
        """
        try:
            # Evaluate all metrics with delays between API calls to prevent rate limiting
            faithfulness = self.evaluate_faithfulness(answer, context_chunks)
            time.sleep(4)  # Add 4 second delay after faithfulness

            answer_relevancy = self.evaluate_answer_relevancy(question, answer)
            time.sleep(4)  # Add 4 second delay after answer relevancy

            context_precision = self.evaluate_context_precision(question, context_chunks)
            time.sleep(4)  # Add 4 second delay after context precision
            
            # Scale latency to 0-100 (lower latency = higher score)
            # Formula: max(0, 100 - (latency_ms / 50))
            # This gives 100 for 0ms, 0 for 5000ms+
            latency_score = max(0.0, 100.0 - (latency_ms / 50.0))

            return {
                "faithfulness": faithfulness,
                "answer_relevancy": answer_relevancy,
                "context_precision": context_precision,
                "latency": latency_score,
                "latency_ms": latency_ms
            }

        except Exception as e:
            raise Exception(f"Failed to evaluate all metrics: {str(e)}")
