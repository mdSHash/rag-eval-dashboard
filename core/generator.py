"""
RAG Answer Generation Module

This module provides the RAGGenerator class for generating answers using
retrieved context chunks and Google Gemini models.
"""

import time
from typing import Any, Dict, List

import google.generativeai as genai
from google.api_core import exceptions as google_exceptions


class RAGGenerator:
    """
    RAG answer generator that uses Google Gemini models to generate answers
    based on retrieved context chunks.
    """

    def __init__(self, api_key: str, model: str = "gemini-2.0-flash-exp"):
        """
        Initialize the RAG generator with Google Gemini.

        Args:
            api_key: Google Gemini API key
            model: Gemini model to use (default: gemini-2.0-flash-exp)
                   Available models:
                   - gemini-2.0-flash-exp (Gemini 2 Flash - fast, efficient)
                   - gemini-2.0-flash-lite (Gemini 2 Flash Lite - even faster)
                   - gemini-2.5-flash-lite (Gemini 2.5 Flash Lite)
        """
        genai.configure(api_key=api_key)
        self.model_name = model
        
        # Configure generation settings
        # Initialize the model with configuration
        self.model = genai.GenerativeModel(model_name=model)

    def _call_with_retry(self, func, max_retries: int = 5, initial_delay: float = 4.0):
        """Call Gemini with exponential backoff for rate limit errors only."""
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

    def generate_answer(self, question: str, context_chunks: List[str]) -> Dict:
        """
        Generate an answer to a question based on retrieved context chunks.

        Args:
            question: The user's question
            context_chunks: List of relevant text chunks retrieved from documents

        Returns:
            Dictionary containing:
                - answer: The generated answer
                - model: Model used for generation
                - prompt_tokens: Number of tokens in the prompt
                - completion_tokens: Number of tokens in the completion
                - latency_ms: Generation time in milliseconds

        Raises:
            Exception: If API call fails, response is blocked, or invalid
        """
        try:
            # Combine context chunks into a single context string
            context = "\n\n".join(context_chunks)

            # Construct the prompt with system instructions and context
            prompt = (
                f"You are a helpful assistant that answers questions based on the provided context. "
                f"Only use information from the context to answer.\n\n"
                f"Based on the following context, answer the question.\n\n"
                f"Context:\n{context}\n\n"
                f"Question: {question}\n\n"
                f"Answer:"
            )

            # Track latency
            start_time = time.time()

            # Call Gemini API with retry logic
            response = self._call_with_retry(
                lambda: self.model.generate_content(prompt),
                max_retries=5,
                initial_delay=4
            )

            # Calculate latency
            end_time = time.time()
            latency_ms = (end_time - start_time) * 1000

            # Check if response was blocked by safety filters
            if not response.text:
                # Check for safety ratings or blocked content
                if hasattr(response, 'prompt_feedback'):
                    feedback = response.prompt_feedback
                    if hasattr(feedback, 'block_reason'):
                        raise Exception(
                            f"Response blocked by safety filters: {feedback.block_reason}"
                        )
                raise Exception("Empty response received from Gemini API")

            # Extract answer
            answer = response.text.strip()

            # Extract token usage from usage_metadata
            prompt_tokens = 0
            completion_tokens = 0
            
            if hasattr(response, 'usage_metadata'):
                usage = getattr(response, "usage_metadata")
                prompt_tokens = getattr(usage, 'prompt_token_count', 0)
                completion_tokens = getattr(usage, 'candidates_token_count', 0)

            return {
                "answer": answer,
                "model": self.model_name,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "latency_ms": latency_ms
            }

        except Exception as e:
            # Re-raise with the actual error message so users can diagnose the issue
            raise Exception(f"Failed to generate answer: {str(e)}") from e
