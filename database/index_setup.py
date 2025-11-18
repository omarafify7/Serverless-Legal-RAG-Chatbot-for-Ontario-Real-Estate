"""
This document outlines the code required to create the ontario-faqs
and the ontario-docs indexes.

This should only be run once when creating each index. Running it 
otherwise will lead to previous indexes being overwritten and deleted.

The creation of this document is only for reproducability purposes.
""" 


import os
from dotenv import load_dotenv  # Ensure you have python-dotenv installed
from pinecone import Pinecone, ServerlessSpec

# Load environment variables
load_dotenv()

# Retrieve API Key
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")

if not PINECONE_API_KEY:
    raise ValueError("PINECONE_API_KEY is not set. Please check your .env file.")

# ontario-docs index creation
pc_docs = Pinecone(api_key=PINECONE_API_KEY)

pc_docs.create_index(
    name="ontario-docs",
    vector_type="dense",
    dimension=1536,
    metric="cosine",
    spec=ServerlessSpec(
        cloud="aws",
        region="us-east-1"
    ),
    deletion_protection="disabled",  # Must be disabled if you want to delete an index
    tags={"environment": "development"}
)

# ontario-faqs index creation
pc_faq = Pinecone(api_key=PINECONE_API_KEY)

pc_faq.create_index(
    name="ontario-faqs",
    vector_type="dense",
    dimension=1536,
    metric="cosine",
    spec=ServerlessSpec(
        cloud="aws",
        region="us-east-1"
    ),
    deletion_protection="disabled",
    tags={"environment": "development"}
)
