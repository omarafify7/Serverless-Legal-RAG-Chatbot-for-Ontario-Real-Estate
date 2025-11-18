"""Tests for Lambda handler function."""

import json
import pytest
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Add lambda_deploy_2 to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lambda_deploy_2'))

# Mock environment variables before importing lambda_function
os.environ['OPENAI_API_KEY'] = 'test-key'
os.environ['PINECONE_API_KEY'] = 'test-key'


class TestLambdaHandler:
    """Test suite for Lambda handler."""
    
    @patch('lambda_function.save_conversation_history')
    @patch('lambda_function.chatbot_interface')
    def test_lambda_handler_success(self, mock_chatbot, mock_save, sample_lambda_event):
        """Test successful Lambda handler execution."""
        from lambda_function import lambda_handler
        
        # Setup mocks
        mock_chatbot.return_value = (
            [{"role": "user", "content": "Test"}, {"role": "assistant", "content": "Response"}],
            [{"role": "system", "content": "System"}, {"role": "user", "content": "Test"}, 
             {"role": "assistant", "content": "Response"}]
        )
        
        # Execute
        response = lambda_handler(sample_lambda_event, None)
        
        # Verify
        assert response['statusCode'] == 200
        body = json.loads(response['body'])
        assert 'reply' in body
        assert 'chat_history' in body
        assert 'session_id' in body
        assert mock_chatbot.called
        assert mock_save.called
    
    def test_lambda_handler_missing_message(self):
        """Test Lambda handler with missing message."""
        from lambda_function import lambda_handler
        
        event = {"body": json.dumps({})}
        response = lambda_handler(event, None)
        
        assert response['statusCode'] == 200
        # Should handle gracefully with empty message
    
    def test_lambda_handler_invalid_json(self):
        """Test Lambda handler with invalid JSON."""
        from lambda_function import lambda_handler
        
        event = {"body": "not valid json"}
        response = lambda_handler(event, None)
        
        # Should handle error gracefully
        assert response['statusCode'] in [200, 400, 500]
    
    def test_lambda_handler_dict_body(self):
        """Test Lambda handler with dict body instead of string."""
        from lambda_function import lambda_handler
        
        event = {
            "body": {
                "message": "Test message",
                "session_id": "test-123"
            }
        }
        response = lambda_handler(event, None)
        
        assert response['statusCode'] == 200
    
    @patch('lambda_function.chatbot_interface')
    def test_lambda_handler_exception_handling(self, mock_chatbot):
        """Test Lambda handler error handling."""
        from lambda_function import lambda_handler
        
        # Setup mock to raise exception
        mock_chatbot.side_effect = Exception("Test error")
        
        event = {"body": json.dumps({"message": "Test"})}
        response = lambda_handler(event, None)
        
        assert response['statusCode'] == 500
        body = json.loads(response['body'])
        assert 'error' in body


class TestRetrieveRelevantChunks:
    """Test suite for Pinecone retrieval."""
    
    @patch('lambda_function.index_docs')
    @patch('lambda_function.index_faqs')
    @patch('lambda_function.client')
    def test_retrieve_relevant_chunks_success(self, mock_client, mock_faqs, mock_docs):
        """Test successful chunk retrieval."""
        from lambda_function import retrieve_relevant_chunks_from_pinecone
        
        # Setup mocks
        embedding_response = Mock()
        embedding_response.data = [Mock(embedding=[0.1] * 1536)]
        mock_client.embeddings.create.return_value = embedding_response
        
        mock_docs.query.return_value = {
            "matches": [
                {"score": 0.9, "metadata": {"text": "Doc chunk 1"}},
                {"score": 0.8, "metadata": {"text": "Doc chunk 2"}}
            ]
        }
        
        mock_faqs.query.return_value = {
            "matches": [
                {"score": 0.85, "metadata": {"answer": "FAQ answer 1"}},
                {"score": 0.75, "metadata": {"answer": "FAQ answer 2"}}
            ]
        }
        
        # Execute
        result = retrieve_relevant_chunks_from_pinecone("test query", top_k=5)
        
        # Verify
        assert isinstance(result, list)
        assert len(result) > 0
        assert mock_client.embeddings.create.called
        assert mock_docs.query.called
        assert mock_faqs.query.called
    
    @patch('lambda_function.client')
    def test_retrieve_relevant_chunks_embedding_error(self, mock_client):
        """Test retrieval with embedding generation error."""
        from lambda_function import retrieve_relevant_chunks_from_pinecone
        
        # Setup mock to raise exception
        mock_client.embeddings.create.side_effect = Exception("API error")
        
        # Execute
        result = retrieve_relevant_chunks_from_pinecone("test query")
        
        # Verify - should return empty list on error
        assert isinstance(result, list)
        assert len(result) == 0


class TestGenerateResponse:
    """Test suite for response generation."""
    
    @patch('lambda_function.retrieve_relevant_chunks_from_pinecone')
    @patch('lambda_function.client')
    def test_generate_response_success(self, mock_client, mock_retrieve):
        """Test successful response generation."""
        from lambda_function import generate_response
        
        # Setup mocks
        mock_retrieve.return_value = ["Context chunk 1", "Context chunk 2"]
        
        completion_response = Mock()
        completion_response.choices = [Mock(message=Mock(content="Generated response"))]
        mock_client.chat.completions.create.return_value = completion_response
        
        # Execute
        response, history = generate_response("Test prompt")
        
        # Verify
        assert isinstance(response, str)
        assert response == "Generated response"
        assert isinstance(history, list)
        assert any(msg['role'] == 'user' for msg in history)
        assert any(msg['role'] == 'assistant' for msg in history)
    
    @patch('lambda_function.retrieve_relevant_chunks_from_pinecone')
    @patch('lambda_function.client')
    def test_generate_response_with_history(self, mock_client, mock_retrieve, sample_chat_history):
        """Test response generation with existing chat history."""
        from lambda_function import generate_response
        
        # Setup mocks
        mock_retrieve.return_value = ["Context"]
        completion_response = Mock()
        completion_response.choices = [Mock(message=Mock(content="Response"))]
        mock_client.chat.completions.create.return_value = completion_response
        
        # Execute
        response, history = generate_response("New question", sample_chat_history)
        
        # Verify
        assert isinstance(history, list)
        assert len(history) > len(sample_chat_history)

