"""
Document Chunking System for RAG Evaluation Dashboard

This module provides various chunking strategies for splitting documents into
smaller, manageable pieces for retrieval-augmented generation (RAG) systems.

Example usage:
    ```python
    from core.chunker import FixedSizeChunker, load_document
    
    # Load a document
    text = load_document("path/to/document.pdf")
    
    # Create a chunker and split the document
    chunker = FixedSizeChunker()
    chunks = chunker.chunk(text, chunk_size=512, overlap=50)
    
    # Access chunk information
    for chunk in chunks:
        print(f"Text: {chunk['text'][:50]}...")
        print(f"Tokens: {chunk['token_count']}")
        print(f"Position: {chunk['start_idx']}-{chunk['end_idx']}")
    ```
"""

from abc import ABC, abstractmethod
from typing import List, Dict
import re
import tiktoken
import PyPDF2
import numpy as np
import google.generativeai as genai
import os


def count_tokens(text: str) -> int:
    """
    Count the number of tokens in a text string using tiktoken.
    
    Uses the cl100k_base encoding (used by GPT-4 and GPT-3.5-turbo).
    
    Args:
        text: The input text to tokenize
        
    Returns:
        The number of tokens in the text
        
    Raises:
        ValueError: If text is None or encoding fails
    """
    if text is None:
        raise ValueError("Text cannot be None")
    
    try:
        encoding = tiktoken.get_encoding("cl100k_base")
        tokens = encoding.encode(text)
        return len(tokens)
    except Exception as e:
        raise ValueError(f"Failed to count tokens: {str(e)}")


def load_document(file_path: str) -> str:
    """
    Load a document from a file path.
    
    Supports PDF and TXT files. For PDFs, extracts text from all pages.
    
    Args:
        file_path: Path to the document file
        
    Returns:
        The extracted text content
        
    Raises:
        FileNotFoundError: If the file doesn't exist
        ValueError: If the file format is unsupported or reading fails
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    file_extension = os.path.splitext(file_path)[1].lower()
    
    try:
        if file_extension == '.pdf':
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text_parts = []
                for page in pdf_reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
                
                if not text_parts:
                    raise ValueError("No text could be extracted from PDF")
                
                return '\n'.join(text_parts)
        
        elif file_extension == '.txt':
            with open(file_path, 'r', encoding='utf-8') as file:
                text = file.read()
                if not text:
                    raise ValueError("Text file is empty")
                return text
        
        else:
            raise ValueError(f"Unsupported file format: {file_extension}. Only .pdf and .txt are supported.")
    
    except Exception as e:
        if isinstance(e, (FileNotFoundError, ValueError)):
            raise
        raise ValueError(f"Failed to load document: {str(e)}")


class BaseChunker(ABC):
    """
    Abstract base class for document chunking strategies.
    
    All chunker implementations must inherit from this class and implement
    the chunk() method.
    """
    
    @abstractmethod
    def chunk(self, text: str, chunk_size: int, overlap: int = 0) -> List[Dict]:
        """
        Split text into chunks according to the strategy.
        
        Args:
            text: The input text to chunk
            chunk_size: Target size for each chunk (in tokens)
            overlap: Number of tokens to overlap between consecutive chunks
            
        Returns:
            List of chunk dictionaries, each containing:
                - text: The chunk text
                - token_count: Number of tokens in the chunk
                - start_idx: Starting character index in original text
                - end_idx: Ending character index in original text
                
        Raises:
            ValueError: If parameters are invalid
        """
        pass


class FixedSizeChunker(BaseChunker):
    """
    Split text into fixed-size chunks based on token count.
    
    This is the simplest chunking strategy. It splits text into chunks of
    approximately equal token count, with optional overlap between chunks.
    
    Example:
        ```python
        chunker = FixedSizeChunker()
        chunks = chunker.chunk(text, chunk_size=512, overlap=50)
        ```
    """
    
    def chunk(self, text: str, chunk_size: int, overlap: int = 0) -> List[Dict]:
        """
        Split text into fixed-size chunks.
        
        Args:
            text: The input text to chunk
            chunk_size: Target number of tokens per chunk
            overlap: Number of tokens to overlap between chunks
            
        Returns:
            List of chunk dictionaries
            
        Raises:
            ValueError: If chunk_size <= 0, overlap < 0, or overlap >= chunk_size
        """
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")
        if overlap < 0:
            raise ValueError("overlap cannot be negative")
        if overlap >= chunk_size:
            raise ValueError("overlap must be less than chunk_size")
        if not text or not text.strip():
            return []
        
        encoding = tiktoken.get_encoding("cl100k_base")
        tokens = encoding.encode(text)
        chunks = []
        
        start_token_idx = 0
        while start_token_idx < len(tokens):
            # Get chunk tokens
            end_token_idx = min(start_token_idx + chunk_size, len(tokens))
            chunk_tokens = tokens[start_token_idx:end_token_idx]
            
            # Decode back to text
            chunk_text = encoding.decode(chunk_tokens)
            
            # Find character positions in original text
            # Decode all tokens up to start and end to get character positions
            start_char_idx = len(encoding.decode(tokens[:start_token_idx])) if start_token_idx > 0 else 0
            end_char_idx = len(encoding.decode(tokens[:end_token_idx]))
            
            chunks.append({
                'text': chunk_text,
                'token_count': len(chunk_tokens),
                'start_idx': start_char_idx,
                'end_idx': end_char_idx
            })
            
            # Move to next chunk with overlap
            start_token_idx += chunk_size - overlap
        
        return chunks


class SentenceChunker(BaseChunker):
    """
    Split text into chunks at sentence boundaries.
    
    This strategy respects sentence boundaries, ensuring chunks don't break
    in the middle of sentences. It accumulates sentences until the target
    chunk size is reached.
    
    Example:
        ```python
        chunker = SentenceChunker()
        chunks = chunker.chunk(text, chunk_size=512, overlap=50)
        ```
    """
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """
        Split text into sentences using simple boundary detection.
        
        Args:
            text: Input text
            
        Returns:
            List of sentences
        """
        # Simple sentence boundary detection
        # Split on .!? followed by whitespace or end of string
        sentence_pattern = r'(?<=[.!?])\s+(?=[A-Z])|(?<=[.!?])$'
        sentences = re.split(sentence_pattern, text)
        
        # Clean up and filter empty sentences
        sentences = [s.strip() for s in sentences if s.strip()]
        
        return sentences
    
    def chunk(self, text: str, chunk_size: int, overlap: int = 0) -> List[Dict]:
        """
        Split text into chunks at sentence boundaries.
        
        Args:
            text: The input text to chunk
            chunk_size: Target number of tokens per chunk
            overlap: Number of tokens to overlap between chunks
            
        Returns:
            List of chunk dictionaries
            
        Raises:
            ValueError: If chunk_size <= 0, overlap < 0, or overlap >= chunk_size
        """
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")
        if overlap < 0:
            raise ValueError("overlap cannot be negative")
        if overlap >= chunk_size:
            raise ValueError("overlap must be less than chunk_size")
        if not text or not text.strip():
            return []
        
        sentences = self._split_into_sentences(text)
        if not sentences:
            return []
        
        chunks = []
        current_chunk_sentences = []
        current_token_count = 0
        overlap_sentences = []
        
        for sentence in sentences:
            sentence_tokens = count_tokens(sentence)
            
            # If single sentence exceeds chunk_size, split it with FixedSizeChunker
            if sentence_tokens > chunk_size:
                # First, flush current chunk if any
                if current_chunk_sentences:
                    chunk_text = ' '.join(current_chunk_sentences)
                    start_idx = text.find(current_chunk_sentences[0])
                    end_idx = start_idx + len(chunk_text)
                    
                    chunks.append({
                        'text': chunk_text,
                        'token_count': current_token_count,
                        'start_idx': start_idx,
                        'end_idx': end_idx
                    })
                    current_chunk_sentences = []
                    current_token_count = 0
                
                # Split long sentence
                fixed_chunker = FixedSizeChunker()
                sentence_chunks = fixed_chunker.chunk(sentence, chunk_size, overlap)
                chunks.extend(sentence_chunks)
                overlap_sentences = []
                continue
            
            # Check if adding this sentence would exceed chunk_size
            if current_token_count + sentence_tokens > chunk_size and current_chunk_sentences:
                # Create chunk from accumulated sentences
                chunk_text = ' '.join(current_chunk_sentences)
                start_idx = text.find(current_chunk_sentences[0])
                end_idx = start_idx + len(chunk_text)
                
                chunks.append({
                    'text': chunk_text,
                    'token_count': current_token_count,
                    'start_idx': start_idx,
                    'end_idx': end_idx
                })
                
                # Handle overlap: keep last few sentences for next chunk
                if overlap > 0:
                    overlap_sentences = []
                    overlap_token_count = 0
                    for sent in reversed(current_chunk_sentences):
                        sent_tokens = count_tokens(sent)
                        if overlap_token_count + sent_tokens <= overlap:
                            overlap_sentences.insert(0, sent)
                            overlap_token_count += sent_tokens
                        else:
                            break
                    
                    current_chunk_sentences = overlap_sentences.copy()
                    current_token_count = overlap_token_count
                else:
                    current_chunk_sentences = []
                    current_token_count = 0
            
            # Add sentence to current chunk
            current_chunk_sentences.append(sentence)
            current_token_count += sentence_tokens
        
        # Add final chunk if any sentences remain
        if current_chunk_sentences:
            chunk_text = ' '.join(current_chunk_sentences)
            start_idx = text.find(current_chunk_sentences[0])
            end_idx = start_idx + len(chunk_text)
            
            chunks.append({
                'text': chunk_text,
                'token_count': current_token_count,
                'start_idx': start_idx,
                'end_idx': end_idx
            })
        
        return chunks


class RecursiveCharacterChunker(BaseChunker):
    """
    Split text recursively using a hierarchy of separators.
    
    This strategy tries to split text at natural boundaries in order of preference:
    1. Paragraphs (double newlines)
    2. Single newlines
    3. Sentences
    4. Words (spaces)
    5. Characters
    
    This maintains document structure better than fixed-size chunking.
    
    Example:
        ```python
        chunker = RecursiveCharacterChunker()
        chunks = chunker.chunk(text, chunk_size=512, overlap=50)
        ```
    """
    
    def __init__(self):
        """Initialize with default separator hierarchy."""
        self.separators = ['\n\n', '\n', '. ', ' ', '']
    
    def _split_text_recursive(self, text: str, chunk_size: int, overlap: int, 
                             separator_idx: int = 0) -> List[str]:
        """
        Recursively split text using separators.
        
        Args:
            text: Text to split
            chunk_size: Target chunk size in tokens
            overlap: Overlap in tokens
            separator_idx: Current separator index in hierarchy
            
        Returns:
            List of text chunks
        """
        if separator_idx >= len(self.separators):
            # Base case: no more separators, return as is
            return [text] if text else []
        
        separator = self.separators[separator_idx]
        splits = text.split(separator) if separator else list(text)
        
        # Filter empty splits
        splits = [s for s in splits if s.strip()]
        
        if not splits:
            return []
        
        # Merge splits into chunks
        chunks = []
        current_chunk = []
        current_tokens = 0
        
        for split in splits:
            split_tokens = count_tokens(split)
            
            # If single split is too large, recurse with next separator
            if split_tokens > chunk_size:
                # First, save current chunk if any
                if current_chunk:
                    chunk_text = separator.join(current_chunk)
                    chunks.append(chunk_text)
                    current_chunk = []
                    current_tokens = 0
                
                # Recurse on large split
                sub_chunks = self._split_text_recursive(split, chunk_size, overlap, separator_idx + 1)
                chunks.extend(sub_chunks)
                continue
            
            # Check if adding this split would exceed chunk_size
            if current_tokens + split_tokens > chunk_size and current_chunk:
                # Save current chunk
                chunk_text = separator.join(current_chunk)
                chunks.append(chunk_text)
                
                # Handle overlap
                if overlap > 0:
                    overlap_parts = []
                    overlap_tokens = 0
                    for part in reversed(current_chunk):
                        part_tokens = count_tokens(part)
                        if overlap_tokens + part_tokens <= overlap:
                            overlap_parts.insert(0, part)
                            overlap_tokens += part_tokens
                        else:
                            break
                    current_chunk = overlap_parts
                    current_tokens = overlap_tokens
                else:
                    current_chunk = []
                    current_tokens = 0
            
            # Add split to current chunk
            current_chunk.append(split)
            current_tokens += split_tokens
        
        # Add final chunk
        if current_chunk:
            chunk_text = separator.join(current_chunk)
            chunks.append(chunk_text)
        
        return chunks
    
    def chunk(self, text: str, chunk_size: int, overlap: int = 0) -> List[Dict]:
        """
        Split text recursively at natural boundaries.
        
        Args:
            text: The input text to chunk
            chunk_size: Target number of tokens per chunk
            overlap: Number of tokens to overlap between chunks
            
        Returns:
            List of chunk dictionaries
            
        Raises:
            ValueError: If chunk_size <= 0, overlap < 0, or overlap >= chunk_size
        """
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")
        if overlap < 0:
            raise ValueError("overlap cannot be negative")
        if overlap >= chunk_size:
            raise ValueError("overlap must be less than chunk_size")
        if not text or not text.strip():
            return []
        
        # Get text chunks
        text_chunks = self._split_text_recursive(text, chunk_size, overlap)
        
        # Convert to chunk dictionaries with metadata
        chunks = []
        current_pos = 0
        
        for chunk_text in text_chunks:
            # Find chunk position in original text
            start_idx = text.find(chunk_text, current_pos)
            if start_idx == -1:
                # Fallback: use current position
                start_idx = current_pos
            
            end_idx = start_idx + len(chunk_text)
            token_count = count_tokens(chunk_text)
            
            chunks.append({
                'text': chunk_text,
                'token_count': token_count,
                'start_idx': start_idx,
                'end_idx': end_idx
            })
            
            current_pos = end_idx
        
        return chunks


class SemanticChunker(BaseChunker):
    """
    Split text based on semantic similarity between sentences.
    
    This strategy uses sentence embeddings to group semantically similar
    sentences together. It splits when the similarity between consecutive
    sentences drops below a threshold.
    
    Requires Gemini API key in environment variable GEMINI_API_KEY.
    
    Example:
        ```python
        chunker = SemanticChunker(similarity_threshold=0.7)
        chunks = chunker.chunk(text, chunk_size=512, overlap=50)
        ```
    """
    
    def __init__(self, similarity_threshold: float = 0.75):
        """
        Initialize semantic chunker with Gemini embeddings.
        
        Args:
            similarity_threshold: Cosine similarity threshold for splitting (0-1)
                Lower values create more splits (smaller chunks)
                Higher values create fewer splits (larger chunks)
                
        Raises:
            ValueError: If similarity_threshold is not between 0 and 1
        """
        if not 0 <= similarity_threshold <= 1:
            raise ValueError("similarity_threshold must be between 0 and 1")
        
        self.similarity_threshold = similarity_threshold
        api_key = os.getenv("GEMINI_API_KEY")
        if api_key:
            genai.configure(api_key=api_key)
        self.embedding_model = "models/gemini-embedding-001"
    
    def _get_sentence_embedding(self, sentence: str) -> np.ndarray:
        """
        Get embedding for a sentence using Gemini.
        
        Args:
            sentence: Text string to embed
            
        Returns:
            Numpy array of embedding vector
        """
        try:
            result = genai.embed_content(
                model=self.embedding_model,
                content=sentence,
                task_type="retrieval_document"
            )
            return np.array(result['embedding'])
        except Exception as e:
            print(f"Warning: Failed to get embedding for sentence: {e}")
            # Return zero vector as fallback
            return np.zeros(3072)  # Gemini embeddings are 3072-dimensional
    
    def _get_embeddings(self, texts: List[str]) -> np.ndarray:
        """
        Get embeddings for a list of texts.
        
        Args:
            texts: List of text strings
            
        Returns:
            Numpy array of embeddings (shape: [len(texts), embedding_dim])
            
        Raises:
            ValueError: If API call fails
        """
        embeddings = []
        for text in texts:
            embedding = self._get_sentence_embedding(text)
            embeddings.append(embedding)
        return np.array(embeddings)
    
    def _cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """
        Calculate cosine similarity between two vectors.
        
        Args:
            vec1: First vector
            vec2: Second vector
            
        Returns:
            Cosine similarity (0-1)
        """
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences."""
        sentence_pattern = r'(?<=[.!?])\s+(?=[A-Z])|(?<=[.!?])$'
        sentences = re.split(sentence_pattern, text)
        sentences = [s.strip() for s in sentences if s.strip()]
        return sentences
    
    def chunk(self, text: str, chunk_size: int, overlap: int = 0) -> List[Dict]:
        """
        Split text based on semantic similarity.
        
        Args:
            text: The input text to chunk
            chunk_size: Target number of tokens per chunk (soft limit)
            overlap: Number of tokens to overlap between chunks
            
        Returns:
            List of chunk dictionaries
            
        Raises:
            ValueError: If chunk_size <= 0, overlap < 0, overlap >= chunk_size,
                       or API call fails
        """
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")
        if overlap < 0:
            raise ValueError("overlap cannot be negative")
        if overlap >= chunk_size:
            raise ValueError("overlap must be less than chunk_size")
        if not text or not text.strip():
            return []
        
        # Split into sentences
        sentences = self._split_into_sentences(text)
        if not sentences:
            return []
        
        if len(sentences) == 1:
            # Single sentence, return as one chunk
            return [{
                'text': sentences[0],
                'token_count': count_tokens(sentences[0]),
                'start_idx': 0,
                'end_idx': len(sentences[0])
            }]
        
        # Get embeddings for all sentences
        embeddings = self._get_embeddings(sentences)
        
        # Find split points based on similarity
        split_indices = []
        for i in range(len(sentences) - 1):
            similarity = self._cosine_similarity(embeddings[i], embeddings[i + 1])
            if similarity < self.similarity_threshold:
                split_indices.append(i + 1)
        
        # Create chunks from split points
        chunks = []
        start_sent_idx = 0
        
        for split_idx in split_indices + [len(sentences)]:
            chunk_sentences = sentences[start_sent_idx:split_idx]
            chunk_text = ' '.join(chunk_sentences)
            chunk_tokens = count_tokens(chunk_text)
            
            # If chunk exceeds chunk_size significantly, split it further
            if chunk_tokens > chunk_size * 1.5:
                # Use sentence chunker as fallback
                sentence_chunker = SentenceChunker()
                sub_chunks = sentence_chunker.chunk(chunk_text, chunk_size, overlap)
                chunks.extend(sub_chunks)
            else:
                # Find position in original text
                start_idx = text.find(chunk_sentences[0])
                if start_idx == -1:
                    start_idx = 0
                end_idx = start_idx + len(chunk_text)
                
                chunks.append({
                    'text': chunk_text,
                    'token_count': chunk_tokens,
                    'start_idx': start_idx,
                    'end_idx': end_idx
                })
            
            start_sent_idx = split_idx
        
        # Apply overlap if requested
        if overlap > 0 and len(chunks) > 1:
            overlapped_chunks = []
            for i, chunk in enumerate(chunks):
                if i == 0:
                    overlapped_chunks.append(chunk)
                else:
                    # Get overlap text from previous chunk
                    prev_chunk = chunks[i - 1]
                    prev_sentences = self._split_into_sentences(prev_chunk['text'])
                    
                    overlap_sentences = []
                    overlap_tokens = 0
                    for sent in reversed(prev_sentences):
                        sent_tokens = count_tokens(sent)
                        if overlap_tokens + sent_tokens <= overlap:
                            overlap_sentences.insert(0, sent)
                            overlap_tokens += sent_tokens
                        else:
                            break
                    
                    if overlap_sentences:
                        # Prepend overlap to current chunk
                        overlap_text = ' '.join(overlap_sentences)
                        new_text = overlap_text + ' ' + chunk['text']
                        new_start = text.find(overlap_sentences[0])
                        
                        overlapped_chunks.append({
                            'text': new_text,
                            'token_count': count_tokens(new_text),
                            'start_idx': new_start if new_start != -1 else chunk['start_idx'],
                            'end_idx': chunk['end_idx']
                        })
                    else:
                        overlapped_chunks.append(chunk)
            
            chunks = overlapped_chunks
        
        return chunks
