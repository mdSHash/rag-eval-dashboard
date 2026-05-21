"""
Embedding module for RAG Evaluation Dashboard.

This module provides a wrapper for Google Gemini embedding models to generate
vector embeddings from text chunks for semantic search and retrieval.
"""

from typing import List, Dict, Any, Optional
import time

import google.generativeai as genai
from google.api_core import exceptions as google_exceptions


# Model configurations with their dimensions
MODEL_CONFIGS = {
    "models/gemini-embedding-001": {
        "dimension": 3072,
        "description": "Gemini text embedding model for semantic search",
        "display_name": "Gemini Embedding 001"
    }
}


class EmbeddingModel:
    """
    Wrapper class for Google Gemini embedding models.
    
    Provides methods to generate embeddings for single texts or batches,
    with proper error handling and retry logic.
    """
    
    def __init__(self, model_name: str, api_key: str):
        """
        Initialize the Gemini embedding model.
        
        Args:
            model_name: Name of the Gemini embedding model to use
                       (e.g., 'models/embedding-001')
            api_key: Google Gemini API key for authentication
            
        Raises:
            ValueError: If model_name is not supported
        """
        if model_name not in MODEL_CONFIGS:
            available = ", ".join(MODEL_CONFIGS.keys())
            raise ValueError(
                f"Model '{model_name}' is not supported. "
                f"Available models: {available}"
            )
        
        # Configure Gemini API
        genai.configure(api_key=api_key)
        self.model_name = model_name
        self._dimension = MODEL_CONFIGS[model_name]["dimension"]
    
    def _call_with_retry(self, func, max_retries: int = 5, initial_delay: float = 4.0) -> Dict[str, Any]:
        """
        Call a Gemini API function with exponential backoff retry logic.

        Only retries on actual rate limit / quota exhaustion errors.
        Non-rate-limit errors are raised immediately without retrying.
        """
        last_exception = None
        for attempt in range(max_retries):
            try:
                return func()
            except google_exceptions.ResourceExhausted as e:
                last_exception = e
                if attempt == max_retries - 1:
                    raise  # Re-raise the original ResourceExhausted error
                delay = initial_delay * (2 ** attempt)
                time.sleep(delay)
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

    def embed_text(self, text: str, max_retries: int = 3, task_type: str = "retrieval_document") -> List[float]:
        """
        Generate embedding for a single text.
        
        Args:
            text: Input text to embed
            max_retries: Maximum number of retry attempts for rate limits
            task_type: Type of task - "retrieval_document" for documents,
                      "retrieval_query" for queries
            
        Returns:
            List of floats representing the embedding vector
            
        Raises:
            ValueError: If text is empty
            Exception: If API call fails after retries
        """
        if not text or not text.strip():
            raise ValueError("Text cannot be empty")
        
        try:
            result = self._call_with_retry(
                lambda: genai.embed_content(
                    model=self.model_name,
                    content=text,
                    task_type=task_type
                ),
                max_retries=max_retries
            )
            if not result or "embedding" not in result:
                raise Exception("Empty or invalid embedding response")
            return result["embedding"]
        except Exception as e:
            raise Exception(f"Gemini API error: {str(e)}") from e
    
    def embed_batch(
        self, 
        texts: List[str], 
        max_retries: int = 3,
        batch_size: int = 100,
        task_type: str = "retrieval_document"
    ) -> List[List[float]]:
        """
        Generate embeddings for multiple texts in batches.
        
        This method processes texts individually as Gemini's embed_content
        handles single texts. Batching is done to manage rate limits.
        
        Args:
            texts: List of input texts to embed
            max_retries: Maximum number of retry attempts for rate limits
            batch_size: Number of texts to process before pausing (for rate limiting)
            task_type: Type of task - "retrieval_document" for documents,
                      "retrieval_query" for queries
            
        Returns:
            List of embedding vectors, one for each input text
            
        Raises:
            ValueError: If texts list is empty or contains empty strings
            Exception: If API call fails after retries
        """
        if not texts:
            raise ValueError("Texts list cannot be empty")
        
        # Validate all texts
        for i, text in enumerate(texts):
            if not text or not text.strip():
                raise ValueError(f"Text at index {i} is empty")
        
        all_embeddings = []
        
        # Process texts with rate limiting consideration
        for i, text in enumerate(texts):
            try:
                result = self._call_with_retry(
                    lambda text=text: genai.embed_content(
                        model=self.model_name,
                        content=text,
                        task_type=task_type
                    ),
                    max_retries=max_retries
                )
                if not result or "embedding" not in result:
                    raise Exception("Empty or invalid embedding response")
                all_embeddings.append(result["embedding"])
            except Exception as e:
                raise Exception(
                    f"Gemini API error for text {i+1}/{len(texts)}: {str(e)}"
                ) from e
            
            # Add small delay between requests to avoid rate limits
            # Skip delay for the last item
            if i < len(texts) - 1 and (i + 1) % batch_size == 0:
                time.sleep(0.1)
        
        return all_embeddings
    
    def get_dimension(self) -> int:
        """
        Get the dimension of embeddings produced by this model.
        
        Returns:
            Integer representing the embedding dimension (768 for Gemini models)
        """
        return self._dimension


def get_available_models() -> List[Dict[str, Any]]:
    """
    Get list of available Gemini embedding models with their metadata.
    
    Returns:
        List of dictionaries containing model information:
        - name: Model identifier
        - display_name: Human-readable model name
        - dimension: Embedding vector dimension
        - description: Human-readable description
    """
    return [
        {
            "name": model_name,
            "display_name": config["display_name"],
            "dimension": config["dimension"],
            "description": config["description"]
        }
        for model_name, config in MODEL_CONFIGS.items()
    ]
