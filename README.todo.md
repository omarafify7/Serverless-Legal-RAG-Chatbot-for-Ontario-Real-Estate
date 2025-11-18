# TODO & Technical Debt

This document tracks known issues, planned improvements, and technical debt items for the Legal RAG Chatbot project.

## High Priority

### Important Improvements

- [ ] **Add Rate Limiting**
  - Status: No rate limiting implemented
  - Impact: Vulnerable to abuse, potential cost issues
  - Action: Implement in API Gateway or Lambda
  - Priority: MEDIUM



## Medium Priority

### Code Quality

- [ ] **Standardize Error Handling**
  - Status: Inconsistent patterns (some return None, some raise exceptions)
  - Action: Create custom exception classes, standardize error responses
  - Priority: MEDIUM

### Infrastructure

- [ ] **Improve CORS Configuration**
  - Status: Currently allows all origins (`*`)
  - Action: Restrict to specific domains in production
  - Priority: MEDIUM

- [ ] **Add Logging Configuration**
  - Status: Uses `print()` statements in some places
  - Action: Implement proper Python logging with levels throughout
  - Priority: MEDIUM


### Features

- [ ] **Display Source Citations in Frontend**
  - Status: Sources retrieved and stored for monitoring and analysis,but not shown to users
  - Action: Add citation display in ChatMessages component
  - Priority: MEDIUM

- [ ] **Improve Conversation Context Management**
  - Status: Basic chat history, could be optimized
  - Action: Implement token-aware context window management
  - Priority: MEDIUM


## Low Priority

### Documentation

- [ ] **Add API Versioning**
  - Status: No versioning strategy
  - Action: Implement `/v1/chatbot` endpoint pattern
  - Priority: LOW

- [ ] **Create Deployment Guide**
  - Status: Deployment process documented in architecture.md, but could be more detailed
  - Action: Create step-by-step deployment guide with troubleshooting
  - Priority: LOW

## Future Enhancements

### Features

- [ ] **Multi-tenant Support**
  - Description: Support multiple organizations/document sets
  - Priority: Future

- [ ] **Streaming Responses**
  - Description: Implement Server-Sent Events for real-time response streaming
  - Priority: Future

- [ ] **Query Analytics**
  - Description: Track query patterns, popular questions, response quality
  - Priority: Future

- [ ] **Document Management UI**
  - Description: Web interface for uploading/managing documents
  - Priority: Future

- [ ] **Custom Model Fine-tuning**
  - Description: Fine-tune GPT model on domain-specific data
  - Priority: Future

### Performance

- [ ] **Optimize Embedding Generation**
  - Description: Batch embedding generation, async processing
  - Priority: Future


---

Last updated: 2025-01-31
