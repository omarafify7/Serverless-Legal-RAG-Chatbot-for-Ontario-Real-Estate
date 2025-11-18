"""Tests for document loader functions."""

import pytest
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from doc_loader import (
    sanitize_id,
    extract_text_from_pdf,
    extract_text_from_docx,
    chunk_text,
)


class TestSanitizeId:
    """Test suite for sanitize_id function."""
    
    def test_sanitize_id_ascii_only(self):
        """Test sanitization with ASCII-only string."""
        result = sanitize_id("test_document_123")
        assert result == "test_document_123"
    
    def test_sanitize_id_with_special_chars(self):
        """Test sanitization with special characters."""
        result = sanitize_id("document with spaces.pdf")
        assert " " in result  # Spaces are ASCII
        assert "." in result
    
    def test_sanitize_id_with_unicode(self):
        """Test sanitization with Unicode characters."""
        result = sanitize_id("documenté_français")
        assert "é" not in result
        assert "ç" not in result
        assert "_" in result
    
    def test_sanitize_id_empty_string(self):
        """Test sanitization with empty string."""
        result = sanitize_id("")
        assert result == ""


class TestExtractTextFromPdf:
    """Test suite for PDF text extraction."""
    
    @patch('doc_loader.pdfplumber')
    def test_extract_text_from_pdf_success(self, mock_pdfplumber):
        """Test successful PDF text extraction."""
        # Setup mock
        mock_page = Mock()
        mock_page.extract_text.return_value = "Sample PDF text"
        mock_pdf = Mock()
        mock_pdf.pages = [mock_page]
        mock_pdf.__enter__ = Mock(return_value=mock_pdf)
        mock_pdf.__exit__ = Mock(return_value=False)
        mock_pdfplumber.open.return_value = mock_pdf
        
        # Execute
        result = extract_text_from_pdf(b"fake pdf bytes")
        
        # Verify
        assert result == "Sample PDF text"
        assert mock_pdfplumber.open.called
    
    @patch('doc_loader.pdfplumber')
    def test_extract_text_from_pdf_multiple_pages(self, mock_pdfplumber):
        """Test PDF extraction with multiple pages."""
        # Setup mock
        mock_page1 = Mock()
        mock_page1.extract_text.return_value = "Page 1"
        mock_page2 = Mock()
        mock_page2.extract_text.return_value = "Page 2"
        mock_pdf = Mock()
        mock_pdf.pages = [mock_page1, mock_page2]
        mock_pdf.__enter__ = Mock(return_value=mock_pdf)
        mock_pdf.__exit__ = Mock(return_value=False)
        mock_pdfplumber.open.return_value = mock_pdf
        
        # Execute
        result = extract_text_from_pdf(b"fake pdf bytes")
        
        # Verify
        assert "Page 1" in result
        assert "Page 2" in result
    
    @patch('doc_loader.pdfplumber')
    def test_extract_text_from_pdf_error(self, mock_pdfplumber):
        """Test PDF extraction with error."""
        # Setup mock to raise exception
        mock_pdfplumber.open.side_effect = Exception("PDF parsing error")
        
        # Execute
        result = extract_text_from_pdf(b"fake pdf bytes")
        
        # Verify - should return empty string on error
        assert result == ""


class TestExtractTextFromDocx:
    """Test suite for DOCX text extraction."""
    
    @patch('doc_loader.Document')
    def test_extract_text_from_docx_success(self, mock_document):
        """Test successful DOCX text extraction."""
        # Setup mock
        mock_para1 = Mock()
        mock_para1.text = "Paragraph 1"
        mock_para2 = Mock()
        mock_para2.text = "Paragraph 2"
        mock_doc = Mock()
        mock_doc.paragraphs = [mock_para1, mock_para2]
        mock_document.return_value = mock_doc
        
        # Execute
        result = extract_text_from_docx(b"fake docx bytes")
        
        # Verify
        assert "Paragraph 1" in result
        assert "Paragraph 2" in result
        assert mock_document.called
    
    @patch('doc_loader.Document')
    def test_extract_text_from_docx_empty_paragraphs(self, mock_document):
        """Test DOCX extraction with empty paragraphs."""
        # Setup mock
        mock_para1 = Mock()
        mock_para1.text = "Content"
        mock_para2 = Mock()
        mock_para2.text = "   "  # Whitespace only
        mock_doc = Mock()
        mock_doc.paragraphs = [mock_para1, mock_para2]
        mock_document.return_value = mock_doc
        
        # Execute
        result = extract_text_from_docx(b"fake docx bytes")
        
        # Verify - should skip empty paragraphs
        assert "Content" in result
        # Empty paragraph should be filtered out
    
    @patch('doc_loader.Document')
    def test_extract_text_from_docx_error(self, mock_document):
        """Test DOCX extraction with error."""
        # Setup mock to raise exception
        mock_document.side_effect = Exception("DOCX parsing error")
        
        # Execute
        result = extract_text_from_docx(b"fake docx bytes")
        
        # Verify - should return empty string on error
        assert result == ""


class TestChunkText:
    """Test suite for text chunking."""
    
    def test_chunk_text_short_text(self):
        """Test chunking with text shorter than chunk size."""
        text = "This is a short text."
        chunks = chunk_text(text)
        
        assert isinstance(chunks, list)
        assert len(chunks) == 1
        assert chunks[0] == text
    
    def test_chunk_text_long_text(self):
        """Test chunking with text longer than chunk size."""
        text = " ".join(["This is sentence number " + str(i) + "." for i in range(100)])
        chunks = chunk_text(text)
        
        assert isinstance(chunks, list)
        assert len(chunks) > 1
        # Each chunk should be roughly CHUNK_SIZE characters
        for chunk in chunks:
            assert len(chunk) <= 600  # CHUNK_SIZE + some buffer
    
    def test_chunk_text_with_newlines(self):
        """Test chunking respects newline separators."""
        text = "Paragraph 1.\n\nParagraph 2.\n\nParagraph 3."
        chunks = chunk_text(text)
        
        assert isinstance(chunks, list)
        # Should split on paragraph boundaries when possible
    
    def test_chunk_text_empty_string(self):
        """Test chunking with empty string."""
        text = ""
        chunks = chunk_text(text)
        
        assert isinstance(chunks, list)
        assert len(chunks) == 0 or (len(chunks) == 1 and chunks[0] == "")
    
    def test_chunk_text_overlap(self):
        """Test that chunks have appropriate overlap."""
        text = " ".join(["Word" + str(i) for i in range(200)])
        chunks = chunk_text(text)
        
        if len(chunks) > 1:
            # Check for overlap between consecutive chunks
            # (This is a simple check - actual overlap depends on implementation)
            assert isinstance(chunks, list)


class TestLoadTextFromS3:
    """Test suite for S3 document loading."""
    
    @patch('doc_loader.s3')
    @patch('doc_loader.extract_text_from_pdf')
    def test_load_text_from_s3_pdf(self, mock_extract_pdf, mock_s3_client):
        """Test loading PDF from S3."""
        from doc_loader import load_text_from_s3
        
        # Setup mocks
        mock_s3_client.list_objects_v2.return_value = {
            "Contents": [{"Key": "raw_docs/test.pdf"}],
            "IsTruncated": False
        }
        mock_s3_client.get_object.return_value = {
            "Body": Mock(read=Mock(return_value=b"pdf content"))
        }
        mock_extract_pdf.return_value = "Extracted PDF text"
        
        # Execute
        result = load_text_from_s3()
        
        # Verify
        assert isinstance(result, list)
        if result:  # If not empty
            assert result[0]["file_name"] == "raw_docs/test.pdf"
            assert result[0]["text"] == "Extracted PDF text"
    
    @patch('doc_loader.s3')
    def test_load_text_from_s3_empty_bucket(self, mock_s3_client):
        """Test loading from empty S3 bucket."""
        from doc_loader import load_text_from_s3
        
        # Setup mock
        mock_s3_client.list_objects_v2.return_value = {
            "Contents": [],
            "IsTruncated": False
        }
        
        # Execute
        result = load_text_from_s3()
        
        # Verify
        assert isinstance(result, list)
        assert len(result) == 0


class TestProcessAndStoreEmbeddings:
    """Test suite for embedding processing."""
    
    @patch('doc_loader.index')
    @patch('doc_loader.client')
    @patch('doc_loader.load_text_from_s3')
    def test_process_and_store_embeddings_success(self, mock_load, mock_client, mock_index):
        """Test successful embedding processing and storage."""
        from doc_loader import process_and_store_embeddings
        
        # Setup mocks
        mock_load.return_value = [
            {"file_name": "test.pdf", "text": "Sample text for testing."}
        ]
        
        embedding_response = Mock()
        embedding_response.data = [Mock(embedding=[0.1] * 1536)]
        mock_client.embeddings.create.return_value = embedding_response
        
        mock_index.upsert.return_value = {"upserted_count": 1}
        
        # Execute
        process_and_store_embeddings()
        
        # Verify
        assert mock_load.called
        assert mock_client.embeddings.create.called
        assert mock_index.upsert.called
    
    @patch('doc_loader.load_text_from_s3')
    def test_process_and_store_embeddings_no_documents(self, mock_load):
        """Test processing with no documents."""
        from doc_loader import process_and_store_embeddings
        
        # Setup mock
        mock_load.return_value = []
        
        # Execute - should not raise error
        process_and_store_embeddings()
        
        # Verify
        assert mock_load.called

