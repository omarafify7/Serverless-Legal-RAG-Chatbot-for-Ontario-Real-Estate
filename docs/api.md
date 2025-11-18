# API Documentation

## Overview

The Legal RAG Chatbot API is deployed as an AWS Lambda function behind an API Gateway. The API handles chat requests, retrieves relevant context from Pinecone, and generates responses using GPT-4.

## Base URL

**Production**: `https://reniizzned.execute-api.us-east-2.amazonaws.com/dev`

**Note**: For local development, use environment variable `REACT_APP_API_URL` to override.

## Authentication

Currently, the API does not require authentication. This is a known limitation and should be addressed in future versions.

## Endpoints

### POST /chatbot

Send a chat message and receive a response.

#### Request

**URL**: `/chatbot`

**Method**: `POST`

**Headers**:
```
Content-Type: application/json
```

**Body**:
```json
{
  "message": "What are the key considerations in real estate closings?",
  "chat_history": [
    {
      "role": "system",
      "content": "You are a legal assistant specializing in real estate documents. You will be answering to clients located in Ontario, Canada."
    },
    {
      "role": "user",
      "content": "Previous question"
    },
    {
      "role": "assistant",
      "content": "Previous answer"
    }
  ],
  "session_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Parameters**:
- `message` (string, required): The user's question or message
- `chat_history` (array, optional): Previous conversation messages. Defaults to system message if not provided.
  - Each message object has:
    - `role` (string): One of "system", "user", or "assistant"
    - `content` (string): The message content
- `session_id` (string, optional): Unique identifier for the conversation session. If not provided, a new UUID is generated.

#### Response

**Status Code**: `200 OK`

**Headers**:
```
Content-Type: application/json
Access-Control-Allow-Origin: *
```

**Body**:
```json
{
  "reply": "Based on the relevant documents, the key considerations in real estate closings include...",
  "chat_history": [
    {
      "role": "system",
      "content": "You are a legal assistant specializing in real estate documents..."
    },
    {
      "role": "user",
      "content": "What are the key considerations in real estate closings?"
    },
    {
      "role": "assistant",
      "content": "Based on the relevant documents, the key considerations in real estate closings include..."
    }
  ],
  "session_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Response Fields**:
- `reply` (string): The generated response from the chatbot
- `chat_history` (array): Updated conversation history including the new exchange
- `session_id` (string): The session identifier (same as request or newly generated)

#### Error Responses

**Status Code**: `400 Bad Request`

```json
{
  "error": "Body must be a string or dict."
}
```

**Status Code**: `500 Internal Server Error`

```json
{
  "error": "Internal server error. Please try again later."
}
```

## Request/Response Examples

### Example 1: Simple Question

**Request**:
```json
{
  "message": "What documents are needed for a real estate closing?"
}
```

**Response**:
```json
{
  "reply": "For a real estate closing in Ontario, you typically need the following documents:...",
  "chat_history": [...],
  "session_id": "abc123..."
}
```

### Example 2: Follow-up Question

**Request**:
```json
{
  "message": "What about refinancing?",
  "chat_history": [
    {
      "role": "system",
      "content": "You are a legal assistant..."
    },
    {
      "role": "user",
      "content": "What documents are needed for a real estate closing?"
    },
    {
      "role": "assistant",
      "content": "For a real estate closing..."
    }
  ],
  "session_id": "abc123..."
}
```

**Response**:
```json
{
  "reply": "For refinancing, the required documents are similar but also include...",
  "chat_history": [...],
  "session_id": "abc123..."
}
```

## Rate Limiting

Currently, there is no rate limiting implemented. This is a known limitation and should be addressed in future versions.

**Recommended Limits** (to be implemented):
- 100 requests per minute per IP
- 1000 requests per hour per IP

## CORS

The API supports CORS with the following configuration:
- **Allowed Origins**: `*` (all origins)
- **Allowed Methods**: `POST`, `OPTIONS`
- **Allowed Headers**: `Content-Type`

**Note**: The permissive CORS configuration is for development. Production should restrict allowed origins.

## Response Time

Typical response times:
- **Average**: 2-5 seconds
- **P95**: 8-10 seconds
- **P99**: 15+ seconds

Response time depends on:
- OpenAI API latency (embedding + completion)
- Pinecone query latency
- S3 write latency (for history storage)

## Best Practices

1. **Session Management**: Use consistent `session_id` for multi-turn conversations
2. **Error Handling**: Always check response status and handle errors gracefully
3. **Retry Logic**: Implement exponential backoff for retries (recommended: 3 retries)
4. **Timeout**: Set request timeout to at least 30 seconds
5. **Chat History**: Include relevant chat history for context, but limit to last 10-20 messages to avoid token limits

## Implementation Example

### JavaScript/TypeScript

```typescript
const API_BASE_URL = process.env.REACT_APP_API_URL || 
  'https://reniizzned.execute-api.us-east-2.amazonaws.com/dev';

async function sendMessage(message: string, chatHistory: any[], sessionId?: string) {
  const response = await fetch(`${API_BASE_URL}/chatbot`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      message,
      chat_history: chatHistory,
      session_id: sessionId,
    }),
  });
  
  if (!response.ok) {
    throw new Error(`API request failed: ${response.status}`);
  }
  
  return response.json();
}
```

### Python

```python
import requests
import json

API_BASE_URL = "https://reniizzned.execute-api.us-east-2.amazonaws.com/dev"

def send_message(message, chat_history=None, session_id=None):
    payload = {
        "message": message,
        "chat_history": chat_history or [
            {"role": "system", "content": "You are a legal assistant..."}
        ]
    }
    if session_id:
        payload["session_id"] = session_id
    
    response = requests.post(
        f"{API_BASE_URL}/chatbot",
        headers={"Content-Type": "application/json"},
        json=payload,
        timeout=30
    )
    response.raise_for_status()
    return response.json()
```

## Future Enhancements

1. **Authentication**: Add API key or OAuth authentication
2. **Rate Limiting**: Implement per-user/IP rate limiting
3. **Webhooks**: Support webhook callbacks for async processing
4. **Streaming**: Support Server-Sent Events (SSE) for streaming responses
5. **Versioning**: Add API versioning (e.g., `/v1/chatbot`)
6. **Metrics**: Add endpoint for querying usage metrics
7. **Health Check**: Add `/health` endpoint for monitoring

