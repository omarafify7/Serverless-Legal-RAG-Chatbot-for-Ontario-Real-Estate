"""
Document Loader for RAG Chatbot

This module handles loading documents from AWS S3, extracting text from PDF/DOCX files,
chunking the text, generating embeddings, and storing them in Pinecone vector database.
"""

import os
from typing import List, Dict, Any, Tuple
import boto3
import pdfplumber
from pinecone import Pinecone
from openai import OpenAI
from io import BytesIO
from docx import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
import tiktoken
from dotenv import load_dotenv
from constants import (
    EMBEDDING_MODEL,
    EMBEDDING_DIMENSION,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    S3_RAW_DOCS_PREFIX,
    PINECONE_UPSERT_BATCH_SIZE,
    TEXT_ENCODING,
)

# --- LOAD ENVIRONMENT VARIABLES ---
load_dotenv()

# --- CONFIGURATION ---
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME", "legal-docs")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
# Use constants from constants.py
MODEL_NAME = EMBEDDING_MODEL
VECTOR_DIM = EMBEDDING_DIMENSION
S3_PREFIX = S3_RAW_DOCS_PREFIX

# Validate required environment variables
required_vars = {
    "S3_BUCKET_NAME": S3_BUCKET_NAME,
    "PINECONE_API_KEY": PINECONE_API_KEY,
    "OPENAI_API_KEY": OPENAI_API_KEY,
}
missing_vars = [k for k, v in required_vars.items() if not v]
if missing_vars:
    raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")

# --- AWS S3 CLIENT ---
s3 = boto3.client(
    "s3",
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    region_name=AWS_REGION
)

# --- INITIALIZE PINECONE ---
pc = Pinecone(api_key=PINECONE_API_KEY)
index = pc.Index(PINECONE_INDEX_NAME)

# --- INITIALIZE OPENAI CLIENT ---
client = OpenAI(api_key=OPENAI_API_KEY)

# --- FUNCTION TO SANITIZE VECTOR IDs ---
def sanitize_id(id_str: str) -> str:
    """
    Replace non-ASCII characters with underscores to ensure Pinecone-compatible IDs.
    
    Args:
        id_str: String to sanitize
        
    Returns:
        Sanitized string with only ASCII characters
    """
    return ''.join(c if c.isascii() else '_' for c in id_str)

# --- FUNCTION TO EXTRACT TEXT FROM PDF ---
def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """
    Extract text from a PDF file.
    
    Args:
        pdf_bytes: PDF file content as bytes
        
    Returns:
        Extracted text from all pages
    """
    text = ""
    try:
        with pdfplumber.open(BytesIO(pdf_bytes)) as pdf:
            for page in pdf.pages:
                text += page.extract_text() + "\n" if page.extract_text() else ""
    except Exception as e:
        print(f"Error extracting text from PDF: {e}")
    return text.strip()

# --- FUNCTION TO EXTRACT TEXT FROM DOCX ---
def extract_text_from_docx(doc_bytes: bytes) -> str:
    """
    Extract text from a DOCX file.
    
    Args:
        doc_bytes: DOCX file content as bytes
        
    Returns:
        Extracted text from all paragraphs
    """
    try:
        doc = Document(BytesIO(doc_bytes))
        return "\n".join([para.text for para in doc.paragraphs if para.text.strip()])
    except Exception as e:
        print(f"Error extracting text from DOCX: {e}")
        return ""

# --- FUNCTION TO LOAD FILES FROM S3 & EXTRACT TEXT ---
def load_text_from_s3() -> List[Dict[str, str]]:
    """
    Load and extract text from all PDF/DOCX files in S3 bucket.
    
    Returns:
        List of dictionaries containing file_name and extracted text
    """
    extracted_data: List[Dict[str, str]] = []
    continuation_token: Any = None
    while True:
        try:
            list_args = {"Bucket": S3_BUCKET_NAME, "Prefix": S3_PREFIX}
            if continuation_token:
                list_args["ContinuationToken"] = continuation_token
            response = s3.list_objects_v2(**list_args)
            
            objects = response.get("Contents", [])
            if not objects and continuation_token is None:
                print(f"No files found in S3 bucket under '{S3_PREFIX}'.")
                return extracted_data
            
            for obj in objects:
                file_key = obj["Key"]
                if file_key.endswith('/'):
                    print(f"Skipping unsupported file type: {file_key}")
                    continue
                file_ext = file_key.split(".")[-1].lower()
                if file_ext not in ["pdf", "docx"]:
                    print(f"Skipping unsupported file type: {file_key}")
                    continue
                
                response = s3.get_object(Bucket=S3_BUCKET_NAME, Key=file_key)
                file_bytes = response["Body"].read()
                text = (
                    extract_text_from_pdf(file_bytes) if file_ext == "pdf"
                    else extract_text_from_docx(file_bytes)
                )
                if text:
                    extracted_data.append({"file_name": file_key, "text": text})
            
            if not response.get("IsTruncated"):
                break
            continuation_token = response.get("NextContinuationToken")
        
        except Exception as e:
            print(f"Error accessing S3: {e}")
            break
    
    return extracted_data

# --- FUNCTION TO CHUNK TEXT ---
def chunk_text(text: str) -> List[str]:
    """
    Split text into smaller chunks using RecursiveCharacterTextSplitter.
    
    Args:
        text: Text to be chunked
        
    Returns:
        List of text chunks
    """
    encoding = tiktoken.get_encoding(TEXT_ENCODING)
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=lambda t: len(encoding.encode(t)),
        separators=["\n\n", "\n", " "]
    )
    return text_splitter.split_text(text)

# --- FUNCTION TO PROCESS AND STORE EMBEDDINGS ---
def process_and_store_embeddings() -> None:
    """
    Process documents from S3, generate embeddings, and store in Pinecone.
    
    This function orchestrates the entire pipeline:
    1. Load documents from S3
    2. Chunk each document
    3. Generate embeddings for each chunk
    4. Upsert to Pinecone in batches
    """
    documents = load_text_from_s3()
    if not documents:
        print("No documents extracted. Skipping embedding process.")
        return

    for doc in documents:
        file_name = doc["file_name"]
        text_chunks = chunk_text(doc["text"])
        vectors_to_upsert = []

        # Generate embeddings and prepare vectors
        for idx, chunk in enumerate(text_chunks):
            try:
                response = client.embeddings.create(input=chunk, model=MODEL_NAME)
                embedding = response.data[0].embedding
                sanitized_file_name = sanitize_id(file_name)
                pinecone_id = f"{sanitized_file_name}_chunk_{idx}"
                metadata = {"source": file_name, "text": chunk}
                vectors_to_upsert.append((pinecone_id, embedding, metadata))
            except Exception as e:
                print(f"Error generating embedding for {file_name}, chunk {idx}: {e}")
                continue

        # Upsert vectors in batches
        if vectors_to_upsert:
            batch_size = PINECONE_UPSERT_BATCH_SIZE
            for i in range(0, len(vectors_to_upsert), batch_size):
                batch = vectors_to_upsert[i:i + batch_size]
                try:
                    index.upsert(vectors=batch)
                except Exception as e:
                    print(f"Error upserting batch {i // batch_size + 1} for {file_name}: {e}")
            print(f"Attempted to upload {len(vectors_to_upsert)} chunks for {file_name} to Pinecone.")

# --- RUN SCRIPT ---
if __name__ == "__main__":
    process_and_store_embeddings()
    print("All documents processed and stored in Pinecone.")