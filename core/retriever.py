"""
Retrieval module for RAG Evaluation Dashboard.

This module provides a ChromaDB-based vector store for storing and retrieving
document chunks based on semantic similarity.
"""

import os
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings

# Disable ChromaDB telemetry to prevent posthog version incompatibility errors
os.environ["ANONYMIZED_TELEMETRY"] = "False"
Settings.anonymized_telemetry = False


class VectorStore:
    """
    ChromaDB-based vector store for document retrieval.
    
    Provides methods to store document chunks with embeddings and retrieve
    the most similar chunks based on query embeddings.
    """
    
    def __init__(self, collection_name: str = "rag_docs"):
        """
        Initialize the vector store with an in-memory ChromaDB instance.
        
        Args:
            collection_name: Name of the collection to use for storing documents
        """
        self.collection_name = collection_name
        
        # Initialize ChromaDB in-memory (ephemeral)
        self.client = chromadb.Client(Settings(
            anonymized_telemetry=False,
            allow_reset=True,
            is_persistent=False
        ))
        
        # Create or get collection
        try:
            self.collection = self.client.create_collection(
                name=collection_name,
                metadata={"hnsw:space": "cosine"}  # Use cosine similarity
            )
        except Exception:
            # Collection might already exist, get it
            self.collection = self.client.get_collection(name=collection_name)
    
    def add_chunks(
        self,
        chunks: List[Dict],
        embeddings: List[List[float]],
        metadata: Optional[List[Dict]] = None,
        clear_existing: bool = True
    ) -> None:
        """
        Add document chunks with their embeddings to the vector store.
        
        Args:
            chunks: List of chunk dictionaries containing at least 'text' and 'chunk_id'
            embeddings: List of embedding vectors corresponding to each chunk
            metadata: Optional list of metadata dictionaries for each chunk
            clear_existing: If True, clear the collection before adding new chunks (default: True)
            
        Raises:
            ValueError: If chunks and embeddings have different lengths
            Exception: If ChromaDB operation fails
        """
        if len(chunks) != len(embeddings):
            raise ValueError(
                f"Number of chunks ({len(chunks)}) must match "
                f"number of embeddings ({len(embeddings)})"
            )
        
        if metadata is not None and len(metadata) != len(chunks):
            raise ValueError(
                f"Number of metadata entries ({len(metadata)}) must match "
                f"number of chunks ({len(chunks)})"
            )
        
        # Clear existing documents to prevent duplicate ID errors
        if clear_existing:
            try:
                self.clear()
            except Exception as e:
                # If clear fails, log but continue (collection might be empty)
                pass
        
        # Prepare data for ChromaDB
        ids = []
        documents = []
        metadatas = []
        
        for i, chunk in enumerate(chunks):
            # Validate chunk structure
            if 'text' not in chunk:
                raise ValueError(f"Chunk at index {i} missing 'text' field")
            if 'chunk_id' not in chunk:
                raise ValueError(f"Chunk at index {i} missing 'chunk_id' field")
            
            # Use chunk_id as the document ID
            chunk_id = str(chunk['chunk_id'])
            ids.append(chunk_id)
            documents.append(chunk['text'])
            
            # Prepare metadata
            chunk_metadata = {
                'chunk_id': chunk_id,
                'token_count': chunk.get('token_count', 0),
                'char_count': chunk.get('char_count', 0)
            }
            
            # Add any additional metadata from the chunk
            for key, value in chunk.items():
                if key not in ['text', 'chunk_id', 'token_count', 'char_count']:
                    # ChromaDB metadata values must be strings, ints, floats, or bools
                    if isinstance(value, (str, int, float, bool)):
                        chunk_metadata[key] = value
            
            # Add user-provided metadata if available
            if metadata and i < len(metadata):
                for key, value in metadata[i].items():
                    if isinstance(value, (str, int, float, bool)):
                        chunk_metadata[key] = value
            
            metadatas.append(chunk_metadata)
        
        try:
            # Add to ChromaDB collection
            self.collection.add(
                ids=ids,
                embeddings=embeddings,  # type: ignore
                documents=documents,
                metadatas=metadatas
            )
        except Exception as e:
            raise Exception(f"Failed to add chunks to vector store: {str(e)}") from e
    
    def retrieve(
        self,
        query_embedding: List[float],
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Retrieve the most similar chunks to a query embedding.
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of top results to return
            
        Returns:
            List of dictionaries containing:
            - text: Original chunk text
            - similarity_score: Similarity score (0-1, higher is more similar)
            - metadata: Chunk metadata (chunk_id, token_count, etc.)
            
        Raises:
            ValueError: If query_embedding is empty or top_k is invalid
            Exception: If ChromaDB query fails
        """
        if not query_embedding:
            raise ValueError("Query embedding cannot be empty")
        
        if top_k <= 0:
            raise ValueError(f"top_k must be positive, got {top_k}")
        
        try:
            # Query ChromaDB
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=min(top_k, self.collection.count())
            )
            
            # Format results
            retrieved_chunks = []
            
            if results['ids'] and len(results['ids'][0]) > 0:
                for i in range(len(results['ids'][0])):
                    # ChromaDB returns distances, convert to similarity scores
                    # For cosine distance: similarity = 1 - distance
                    distance = results['distances'][0][i]  # type: ignore
                    similarity_score = 1.0 - distance
                    
                    # Ensure similarity is in [0, 1] range
                    similarity_score = max(0.0, min(1.0, similarity_score))
                    
                    chunk_data = {
                        'text': results['documents'][0][i],  # type: ignore
                        'similarity_score': similarity_score,
                        'metadata': results['metadatas'][0][i] if results['metadatas'] else {}
                    }
                    
                    retrieved_chunks.append(chunk_data)
            
            # Results are already sorted by similarity (highest first) from ChromaDB
            return retrieved_chunks
            
        except Exception as e:
            raise Exception(f"Failed to retrieve chunks: {str(e)}") from e
    
    def clear(self) -> None:
        """
        Clear all documents from the collection.
        
        Raises:
            Exception: If ChromaDB operation fails
        """
        try:
            # Delete the collection and recreate it
            self.client.delete_collection(name=self.collection_name)
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
        except Exception as e:
            raise Exception(f"Failed to clear vector store: {str(e)}") from e
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the vector store collection.
        
        Returns:
            Dictionary containing:
            - count: Number of documents in the collection
            - collection_name: Name of the collection
            
        Raises:
            Exception: If ChromaDB operation fails
        """
        try:
            count = self.collection.count()
            return {
                'count': count,
                'collection_name': self.collection_name
            }
        except Exception as e:
            raise Exception(f"Failed to get vector store stats: {str(e)}") from e
