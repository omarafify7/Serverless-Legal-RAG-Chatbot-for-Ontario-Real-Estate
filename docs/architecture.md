# System Architecture

## Overview

The Legal RAG Chatbot is a full-stack Retrieval-Augmented Generation (RAG) system designed to answer questions about Ontario real estate legal documents. The system uses OpenAI embeddings and GPT-4 for generation, Pinecone for vector storage, and AWS Lambda for serverless backend processing.

## Architecture Diagram

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI[React/TypeScript UI]
        API_CLIENT[API Service]
    end
    
    subgraph "API Gateway"
        APIGW[AWS API Gateway]
    end
    
    subgraph "Backend Services"
        LAMBDA[AWS Lambda<br/>lambda_function.py]
    end
    
    subgraph "AI/ML Services"
        OPENAI[OpenAI API<br/>GPT-4 + Embeddings]
        PINECONE[Pinecone Vector DB<br/>ontario-docs<br/>ontario-faqs]
    end
    
    subgraph "Data Storage"
        S3_DOCS[S3 Bucket<br/>Raw Documents]
        S3_HISTORY[S3 Bucket<br/>Chat History]
    end
    
    subgraph "Data Processing"
        LOADER[Document Loader<br/>doc_loader.py]
        CHUNKER[Text Chunker<br/>RecursiveCharacterTextSplitter]
        EMBEDDER[Embedding Generator<br/>OpenAI API]
    end
    
    UI --> API_CLIENT
    API_CLIENT --> APIGW
    APIGW --> LAMBDA
    LAMBDA --> OPENAI
    LAMBDA --> PINECONE
    LAMBDA --> S3_HISTORY
    
    S3_DOCS --> LOADER
    LOADER --> CHUNKER
    CHUNKER --> EMBEDDER
    EMBEDDER --> PINECONE
    
    style UI fill:#61dafb

    style OPENAI fill:#10a37f
    style PINECONE fill:#5c4ee5
    style S3_DOCS fill:#569a31
    style S3_HISTORY fill:#569a31
```

## Component Interactions

### Frontend (React/TypeScript)
- **Location**: `my-chatbot-frontend/`
- **Technology**: React 19, TypeScript, Tailwind CSS
- **Responsibilities**:
  - User interface for chat interactions
  - Message display with markdown rendering
  - State management for conversation
  - API communication via service layer

### API Gateway
- **Technology**: AWS API Gateway
- **Responsibilities**:
  - Routes HTTP requests to Lambda function
  - Handles CORS
  - Provides HTTPS endpoint

### Backend (AWS Lambda)
- **Location**: `lambda_deploy_2/lambda_function.py`
- **Technology**: Python 3.x, Docker (Amazon Linux)
- **Responsibilities**:
  - Receives chat requests
  - Generates query embeddings
  - Retrieves relevant chunks from Pinecone
  - Generates responses using GPT-4
  - Saves conversation history to S3

### Vector Database (Pinecone)
- **Indexes**:
  - `ontario-docs`: Legal documents (1536 dimensions, cosine similarity)
  - `ontario-faqs`: FAQ documents (1536 dimensions, cosine similarity)
- **Responsibilities**:
  - Stores document embeddings
  - Performs similarity search
  - Returns top-k relevant chunks

### AI Services (OpenAI)
- **Models Used**:
  - `text-embedding-3-small`: For generating embeddings (1536 dimensions)
  - `gpt-4-turbo`: For generating responses (temperature: 0.2)
- **Responsibilities**:
  - Generate embeddings for queries and documents
  - Generate contextualized responses

### Data Storage (AWS S3)
- **Buckets**:
  - Document storage: Raw PDF/DOCX files in `raw_docs/` prefix
  - Chat history: Conversation logs in `ChatBot_History/` prefix
- **Responsibilities**:
  - Store source documents
  - Persist conversation history

## Data Flow

### Document Ingestion Flow

1. **Document Upload**: PDF/DOCX files uploaded to S3 (`raw_docs/`)
2. **Text Extraction**: `doc_loader.py` extracts text using `pdfplumber` or `python-docx`
3. **Chunking**: Text split into chunks (500 chars, 100 overlap) using LangChain's `RecursiveCharacterTextSplitter`
4. **Embedding Generation**: Each chunk embedded using OpenAI `text-embedding-3-small`
5. **Vector Storage**: Embeddings stored in Pinecone with metadata (source file, text content)

### Query Flow

1. **User Query**: User submits question via frontend
2. **API Request**: Frontend sends POST request to API Gateway
3. **Lambda Invocation**: API Gateway triggers Lambda function
4. **Embedding Generation**: Lambda generates embedding for user query
5. **Vector Search**: Query both Pinecone indexes (`ontario-docs`, `ontario-faqs`)
6. **Result Ranking**: Combine and rank results by similarity score
7. **Context Building**: Select top 5 chunks as context
8. **Response Generation**: Pass context + query to GPT-4-turbo
9. **History Storage**: Save conversation to S3
10. **Response Return**: Return generated response to frontend

## Technology Choices

### Why AWS Lambda?
- **Serverless**: No server management, auto-scaling
- **Cost-effective**: Pay per request
- **Integration**: Native integration with API Gateway, S3
- **Container Support**: Docker support for complex dependencies

### Why Pinecone?
- **Managed Service**: No infrastructure management
- **Serverless**: Scales automatically
- **Fast Search**: Optimized for vector similarity search
- **Multiple Indexes**: Supports separate indexes for different document types

### Why OpenAI?
- **State-of-the-art**: GPT-4 provides high-quality responses
- **Embeddings**: text-embedding-3-small offers good quality/speed tradeoff
- **API Reliability**: Stable, well-documented API

### Why React/TypeScript?
- **Type Safety**: TypeScript catches errors at compile time
- **Modern UI**: React provides excellent component model
- **Ecosystem**: Rich ecosystem of libraries (Tailwind, marked for markdown)

## Deployment Architecture

### Frontend Deployment
- **Hosting**: AWS S3 static website hosting
- **DNS**: Route53 for custom domain
- **CDN**: CloudFront (optional, for performance)
- **Build**: React app built and deployed to S3

### Backend Deployment
- **Runtime**: AWS Lambda (containerized with Docker)
- **Base Image**: Amazon Linux
- **Dependencies**: All Python packages included in container
- **Trigger**: API Gateway HTTP API
- **Environment**: Environment variables for API keys

## Security Considerations

1. **API Keys**: Stored as Lambda environment variables (encrypted at rest)
2. **CORS**: Configured in API Gateway
3. **HTTPS**: All traffic encrypted via API Gateway
4. **IAM Roles**: Lambda uses IAM role for S3 access
5. **No Authentication**: Currently no user authentication (future enhancement)

## Scalability

- **Lambda**: Auto-scales to handle concurrent requests
- **Pinecone**: Serverless indexes scale automatically
- **S3**: Virtually unlimited storage
- **Frontend**: Static files, can be cached via CDN

## Monitoring & Logging

- **CloudWatch**: Lambda logs automatically sent to CloudWatch
- **S3 Access Logs**: Can be enabled for audit trail
- **API Gateway Logs**: Request/response logging available

## Future Enhancements

1. **Authentication**: Add user authentication (Cognito)
2. **Rate Limiting**: Implement rate limiting in API Gateway
3. **Caching**: Add caching layer for frequent queries
4. **Analytics**: Track usage patterns and query performance
5. **Multi-tenant**: Support multiple document sets/organizations

