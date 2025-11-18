# Contributing to Legal RAG Chatbot

Thank you for your interest in contributing to the Legal RAG Chatbot! This document provides guidelines and instructions for contributing to the project.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Making Changes](#making-changes)
- [Code Style](#code-style)
- [Testing](#testing)
- [Pull Request Process](#pull-request-process)
- [Reporting Bugs](#reporting-bugs)
- [Suggesting Enhancements](#suggesting-enhancements)

## Code of Conduct

This project adheres to a code of professional conduct. By participating, you are expected to uphold this code. Please report unacceptable behavior to the project maintainers.

## Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/your-username/chatbot.git
   cd chatbot
   ```
3. **Add the upstream remote**:
   ```bash
   git remote add upstream https://github.com/original-repo/chatbot.git
   ```

## Development Setup

### Prerequisites

- Python 3.8 or higher
- Node.js 16 or higher
- AWS CLI configured (for testing Lambda)
- Pinecone account
- OpenAI API key

### Environment Setup

1. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**:
   ```bash
   # Python dependencies
   pip install -r database/requirements.txt
   
   # Frontend dependencies
   cd my-chatbot-frontend
   npm install
   ```

3. **Set up environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   ```

## Making Changes

### Branch Naming Convention

- **Feature branches**: `feature/description-of-feature`
- **Bug fixes**: `fix/description-of-bug`
- **Documentation**: `docs/description-of-change`
- **Refactoring**: `refactor/description-of-refactor`

Example:
```bash
git checkout -b feature/add-citation-display
```

### Commit Message Guidelines

Follow the conventional commits specification:

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types**:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Example**:
```
feat(frontend): add source citation display

Add citation component to show document sources for each response.
Closes #123
```

### Keeping Your Fork Updated

```bash
git fetch upstream
git checkout main
git merge upstream/main
git push origin main
```

## Code Style

### Python

We use **Black** for Python code formatting:

```bash
# Format all Python files
black database/ lambda_deploy_2/lambda_function.py

# Check formatting without changes
black --check database/
```

**Guidelines**:
- Maximum line length: 100 characters
- Use type hints for function parameters and return values
- Add docstrings to all public functions (Google style)
- Follow PEP 8 conventions

**Example**:
```python
def process_document(file_path: str, chunk_size: int = 500) -> List[str]:
    """
    Process a document and return text chunks.
    
    Args:
        file_path: Path to the document file
        chunk_size: Maximum size of each chunk in characters
        
    Returns:
        List of text chunks
        
    Raises:
        FileNotFoundError: If the file doesn't exist
    """
    # Implementation here
    pass
```

### TypeScript/JavaScript

We use **Prettier** for TypeScript/JavaScript formatting:

```bash
# Format all frontend files
cd my-chatbot-frontend
npm run format

# Check formatting
npm run format:check
```

**Guidelines**:
- Use TypeScript for all new code
- Define interfaces for data structures
- Use functional components with hooks
- Maximum line length: 100 characters

**Example**:
```typescript
interface ChatMessage {
  text: string;
  sender: "user" | "bot";
  timestamp?: Date;
}

const sendMessage = async (message: string): Promise<ChatResponse> => {
  // Implementation here
};
```

## Testing

### Running Tests

```bash
# Python tests (when implemented)
pytest database/tests/

# Frontend tests
cd my-chatbot-frontend
npm test
```

### Writing Tests

- Write unit tests for all new functions
- Test edge cases and error conditions
- Aim for >80% code coverage for new code
- Use meaningful test names that describe the behavior

**Example**:
```python
def test_chunk_text_splits_on_newlines():
    """Test that chunk_text correctly splits on newline boundaries."""
    text = "Line 1\n\nLine 2\n\nLine 3"
    chunks = chunk_text(text, chunk_size=10)
    assert len(chunks) == 3
```

## Pull Request Process

### Before Submitting

1. **Update your branch** with the latest changes from main
2. **Run all tests** and ensure they pass
3. **Format your code** using Black/Prettier
4. **Update documentation** if needed
5. **Add tests** for new features

### Submitting

1. **Push your branch** to your fork:
   ```bash
   git push origin feature/your-feature-name
   ```

2. **Create a Pull Request** on GitHub:
   - Use a clear, descriptive title
   - Reference any related issues
   - Describe what changes you made and why
   - Include screenshots for UI changes
   - Add any testing notes

3. **Address review feedback**:
   - Respond to comments
   - Make requested changes
   - Push updates to the same branch

### PR Template

```markdown
## Description
Brief description of changes

## Related Issues
Closes #123

## Changes Made
- Added feature X
- Fixed bug Y
- Updated documentation

## Testing
- [ ] Tested locally
- [ ] Added unit tests
- [ ] Manual testing performed

## Screenshots (if applicable)
[Add screenshots here]

## Checklist
- [ ] Code follows style guidelines
- [ ] Tests added/updated
- [ ] Documentation updated
- [ ] No breaking changes (or documented if present)
```

## Reporting Bugs

### Before Reporting

- **Check existing issues** to avoid duplicates
- **Try the latest version** to see if the bug is fixed
- **Gather information** about your environment

### Bug Report Template

```markdown
## Bug Description
Clear description of the bug

## Steps to Reproduce
1. Go to '...'
2. Click on '...'
3. See error

## Expected Behavior
What you expected to happen

## Actual Behavior
What actually happened

## Environment
- OS: [e.g., Windows 10, macOS 12.0]
- Python version: [e.g., 3.9.5]
- Node version: [e.g., 16.14.0]
- Browser: [e.g., Chrome 98]

## Screenshots/Logs
[Add any relevant screenshots or log output]
```

## Suggesting Enhancements

### Enhancement Request Template

```markdown
## Feature Description
Clear description of the proposed feature

## Motivation
Why is this feature needed?

## Proposed Solution
How should this feature work?

## Alternatives Considered
What other approaches did you consider?

## Additional Context
Any other relevant information
```

## Project Structure

Understanding the project structure will help you contribute more effectively:

```
chatbot/
├── database/           # Data processing and loading
├── docs/               # Documentation
├── lambda_deploy_2/    # Production Lambda function
├── my-chatbot-frontend/# React frontend
└── deployment/         # Deployment scripts
```

## Additional Resources

- [README.md](README.md) - Project overview and setup
- [docs/architecture.md](docs/architecture.md) - System architecture
- [docs/api.md](docs/api.md) - API documentation
- [README.todo.md](README.todo.md) - Known issues and planned features

## Questions?

If you have questions about contributing, feel free to:
- Open an issue for discussion
- Contact the maintainers

Thank you for contributing to the Legal RAG Chatbot!

