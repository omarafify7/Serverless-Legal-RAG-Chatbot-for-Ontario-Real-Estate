"""Pytest configuration and fixtures for testing."""

import pytest
from unittest.mock import Mock, MagicMock
import numpy as np


@pytest.fixture
def mock_openai_client():
    """Mock OpenAI client."""
    client = Mock()
    
    # Mock embeddings response
    embedding_response = Mock()
    embedding_response.data = [Mock(embedding=[0.1] * 1536)]
    client.embeddings.create.return_value = embedding_response
    
    # Mock chat completions response
    completion_response = Mock()
    completion_response.choices = [
        Mock(message=Mock(content="This is a test response"))
    ]
    client.chat.completions.create.return_value = completion_response
    
    return client


@pytest.fixture
def mock_pinecone_index():
    """Mock Pinecone index."""
    index = Mock()
    
    # Mock query response
    index.query.return_value = {
        "matches": [
            {
                "id": "doc1_chunk_0",
                "score": 0.95,
                "metadata": {"text": "Sample document chunk 1", "source": "doc1.pdf"}
            },
            {
                "id": "doc2_chunk_0",
                "score": 0.87,
                "metadata": {"text": "Sample document chunk 2", "source": "doc2.pdf"}
            }
        ]
    }
    
    # Mock upsert
    index.upsert.return_value = {"upserted_count": 1}
    
    return index


@pytest.fixture
def mock_s3_client():
    """Mock boto3 S3 client."""
    s3 = Mock()
    
    # Mock list_objects_v2
    s3.list_objects_v2.return_value = {
        "Contents": [
            {"Key": "raw_docs/test1.pdf"},
            {"Key": "raw_docs/test2.docx"}
        ],
        "IsTruncated": False
    }
    
    # Mock get_object
    s3.get_object.return_value = {
        "Body": Mock(read=Mock(return_value=b"Mock file content"))
    }
    
    # Mock put_object
    s3.put_object.return_value = {"ETag": "mock-etag"}
    
    return s3


@pytest.fixture
def sample_pdf_bytes():
    """Sample PDF bytes for testing."""
    # Simple PDF structure (minimal valid PDF)
    return b"%PDF-1.4\n1 0 obj\n<<\n/Type /Catalog\n/Pages 2 0 R\n>>\nendobj\n%%EOF"


@pytest.fixture
def sample_text_chunks():
    """Sample text chunks for testing."""
    return [
        "This is the first chunk of text about real estate.",
        "This is the second chunk discussing property law.",
        "This is the third chunk about closing procedures."
    ]


@pytest.fixture
def sample_embeddings():
    """Sample embeddings for testing."""
    return np.array([[0.1] * 1536, [0.2] * 1536, [0.3] * 1536])


@pytest.fixture
def sample_lambda_event():
    """Sample Lambda event for testing."""
    return {
        "body": '{"message": "What are the closing requirements?", "session_id": "test-123"}',
        "headers": {"Content-Type": "application/json"}
    }


@pytest.fixture
def sample_chat_history():
    """Sample chat history for testing."""
    return [
        {"role": "system", "content": "You are a legal assistant specializing in real estate documents."},
        {"role": "user", "content": "What documents do I need?"},
        {"role": "assistant", "content": "You will need the following documents..."}
    ]

