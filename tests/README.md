# Testing Guide

## Overview

This directory contains unit and integration tests for the Legal RAG Chatbot project.

## Test Structure

```
tests/
├── __init__.py
├── conftest.py           # Pytest fixtures and configuration
├── test_lambda_handler.py # Tests for Lambda function
└── README.md             # This file

database/tests/
├── __init__.py
├── test_doc_loader.py    # Tests for document loading
└── test_constants.py     # Tests for constants
```

## Running Tests

### Install Test Dependencies

```bash
pip install -r requirements-dev.txt
```

### Run All Tests

```bash
pytest
```

### Run Specific Test File

```bash
pytest tests/test_lambda_handler.py
pytest database/tests/test_doc_loader.py
```

### Run Specific Test Class or Function

```bash
pytest tests/test_lambda_handler.py::TestLambdaHandler
pytest tests/test_lambda_handler.py::TestLambdaHandler::test_lambda_handler_success
```

### Run with Coverage

```bash
pytest --cov=database --cov=lambda_deploy_2 --cov-report=html
```

Then open `htmlcov/index.html` to view the coverage report.

### Run Only Fast Tests (Skip Slow Tests)

```bash
pytest -m "not slow"
```

### Run with Verbose Output

```bash
pytest -v
```

### Run and Stop on First Failure

```bash
pytest -x
```

## Writing Tests

### Test File Naming

- Test files must start with `test_` or end with `_test.py`
- Test functions must start with `test_`
- Test classes must start with `Test`

### Example Test

```python
import pytest
from my_module import my_function

class TestMyFunction:
    """Test suite for my_function."""
    
    def test_basic_case(self):
        """Test basic functionality."""
        result = my_function("input")
        assert result == "expected_output"
    
    def test_edge_case(self):
        """Test edge case."""
        with pytest.raises(ValueError):
            my_function(None)
```

### Using Fixtures

Fixtures are defined in `conftest.py` and can be used in any test:

```python
def test_with_mock_openai(mock_openai_client):
    """Test using the mock OpenAI client fixture."""
    result = mock_openai_client.embeddings.create(input="test")
    assert result is not None
```

### Mocking External Services

Tests should mock external services (OpenAI, Pinecone, S3) to:
- Run tests without API keys
- Make tests faster
- Make tests deterministic
- Avoid API costs

Example:

```python
from unittest.mock import Mock, patch

@patch('module.external_service')
def test_with_mock(mock_service):
    """Test with mocked external service."""
    mock_service.call.return_value = "mocked response"
    result = function_that_uses_service()
    assert result == "expected"
```

## Test Coverage Goals

- **Unit Tests**: >80% coverage for all modules
- **Critical Paths**: 100% coverage for:
  - Lambda handler
  - Document processing
  - Embedding generation
  - Error handling

## Continuous Integration

Tests run automatically on:
- Pull requests
- Commits to main branch

CI configuration is in `.github/workflows/` (when set up).

## Troubleshooting

### Import Errors

If you get import errors, ensure:
1. You're in the project root directory
2. The module paths are correct
3. `__init__.py` files exist in test directories

### Mock Errors

If mocks aren't working:
1. Check the import path in `@patch()`
2. Ensure you're patching where the object is used, not where it's defined
3. Verify the mock return value matches expected types

### Fixture Not Found

If pytest can't find a fixture:
1. Check `conftest.py` is in the right location
2. Verify the fixture name matches
3. Ensure `conftest.py` is properly formatted

## Additional Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [Python unittest.mock](https://docs.python.org/3/library/unittest.mock.html)
- [Pytest Fixtures](https://docs.pytest.org/en/stable/fixture.html)

