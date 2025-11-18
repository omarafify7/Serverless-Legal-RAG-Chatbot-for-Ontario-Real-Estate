"""
Constants for the RAG chatbot database operations.

This module defines all magic numbers and configuration constants used
throughout the document processing and vector search pipeline.
"""

# Embedding Configuration
EMBEDDING_MODEL = "text-embedding-3-small"
EMBEDDING_DIMENSION = 1536  # Dimension for text-embedding-3-small

# Text Chunking Configuration
CHUNK_SIZE = 500  # Characters per chunk
CHUNK_OVERLAP = 100  # Character overlap between chunks
CHUNK_SEPARATORS = ["\n\n", "\n", " "]  # Hierarchical separators for text splitting

# Retrieval Configuration
TOP_K_RESULTS = 5  # Number of results to retrieve from vector search
TOP_K_FAQs = 5  # Number of FAQ results
TOP_K_DOCS = 5  # Number of document results

# Model Configuration
GPT_MODEL = "gpt-4-turbo"
GPT_TEMPERATURE = 0.2  # Lower temperature for more deterministic responses

# S3 Configuration
S3_RAW_DOCS_PREFIX = "raw_docs/"
S3_HISTORY_PREFIX = "ChatBot_History/"

# Pinecone Index Names
PINECONE_DOCS_INDEX = "ontario-docs"
PINECONE_FAQS_INDEX = "ontario-faqs"

# Batch Processing
PINECONE_UPSERT_BATCH_SIZE = 100  # Number of vectors to upsert at once

# Encoding
TEXT_ENCODING = "cl100k_base"  # tiktoken encoding for GPT-4

