"""Tests for constants module."""

import pytest
from constants import (
    EMBEDDING_MODEL,
    EMBEDDING_DIMENSION,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    TOP_K_RESULTS,
    GPT_MODEL,
    PINECONE_DOCS_INDEX,
    PINECONE_FAQS_INDEX,
)


class TestConstants:
    """Test suite for constants."""
    
    def test_embedding_constants(self):
        """Test embedding-related constants."""
        assert EMBEDDING_MODEL == "text-embedding-3-small"
        assert EMBEDDING_DIMENSION == 1536
        assert isinstance(EMBEDDING_DIMENSION, int)
    
    def test_chunking_constants(self):
        """Test text chunking constants."""
        assert CHUNK_SIZE == 500
        assert CHUNK_OVERLAP == 100
        assert isinstance(CHUNK_SIZE, int)
        assert isinstance(CHUNK_OVERLAP, int)
        assert CHUNK_OVERLAP < CHUNK_SIZE
    
    def test_retrieval_constants(self):
        """Test retrieval constants."""
        assert TOP_K_RESULTS == 5
        assert isinstance(TOP_K_RESULTS, int)
        assert TOP_K_RESULTS > 0
    
    def test_model_constants(self):
        """Test model constants."""
        assert GPT_MODEL == "gpt-4-turbo"
        assert isinstance(GPT_MODEL, str)
    
    def test_index_constants(self):
        """Test Pinecone index name constants."""
        assert PINECONE_DOCS_INDEX == "ontario-docs"
        assert PINECONE_FAQS_INDEX == "ontario-faqs"
        assert isinstance(PINECONE_DOCS_INDEX, str)
        assert isinstance(PINECONE_FAQS_INDEX, str)

