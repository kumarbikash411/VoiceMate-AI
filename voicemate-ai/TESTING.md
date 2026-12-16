# VoiceMate AI Testing Guide

## Overview
VoiceMate AI is an AI-powered business receptionist that handles incoming calls, manages orders, and creates support tickets. This document provides comprehensive testing documentation and guidance.

## Project Architecture

### Core Components
1. **FastAPI Backend**: REST API endpoints for order management and call logs
2. **Twilio Integration**: Voice call handling and conversation relay
3. **OpenAI Integration**: Natural language conversation and tool use
4. **PostgreSQL/SQLite Database**: Persistent data storage for orders, tickets, and call logs

### Data Models

#### Order
- `po_number`: Unique purchase order identifier
- `customer_name`: Customer name
- `item`: Item description
- `quantity`: Order quantity
- `status`: Current order status
- `expected_delivery`: Expected delivery date
- `tracking_reference`: Shipping tracking number

#### Support Ticket
- `ticket_number`: Unique ticket identifier (VM-XXXXX format)
- `caller_number`: Phone number of the caller
- `customer_name`: Customer name
- `category`: Issue category
- `description`: Issue description
- `status`: Ticket status (Open, In Progress, Resolved)
- `created_at`: Creation timestamp

#### Call Log
- `call_sid`: Unique Twilio call identifier
- `caller_number`: Phone number of the caller
- `transcript`: Complete call transcript
- `summary`: Summary of the call
- `created_at`: Call timestamp

## Running Tests

### Setup
```bash
cd voicemate-ai
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Run All Tests
```bash
python -m pytest tests/ -v
```

### Run Specific Test Class
```bash
python -m pytest tests/test_services.py::TestLookupOrder -v
```

### Run with Coverage
```bash
python -m pytest tests/ --cov=app --cov-report=html
```

### Run Integration Tests Only
```bash
python -m pytest tests/test_integration.py -v
```

## Test Structure

### test_services.py
Unit tests for business logic and AI tool execution.

**Test Classes:**
- `TestLookupOrder`: Tests for purchase order lookup functionality
- `TestCreateTicket`: Tests for support ticket creation
- `TestExecuteTool`: Tests for AI tool execution
- `TestGenerateReply`: Tests for OpenAI integration
- `TestTransferCall`: Tests for call transfer functionality
- `TestSaveCallLog`: Tests for call logging
- `TestToolsDefinition`: Tests for AI tool definitions

**Example Test Cases:**
```python
# Test successful order lookup
def test_lookup_order_success(self, mock_db, sample_order):
    mock_db.query.return_value.filter.return_value.first.return_value = sample_order
    result = lookup_order(mock_db, "PO-1001")
    assert result["found"] is True
    assert result["po_number"] == "PO-1001"

# Test order lookup with non-existent PO
def test_lookup_order_not_found(self, mock_db):
    mock_db.query.return_value.filter.return_value.first.return_value = None
    result = lookup_order(mock_db, "PO-9999")
    assert result["found"] is False
```

### test_integration.py
End-to-end tests for FastAPI endpoints and system integration.

**Test Classes:**
- `TestHealthEndpoints`: Health check and home endpoint tests
- `TestOrderAPI`: Order REST API tests
- `TestTicketAPI`: Support ticket API tests
- `TestCallAPI`: Call log API tests
- `TestVoiceEndpoint`: Twilio voice endpoint tests
- `TestConnectActionEndpoint`: Call connection action tests
- `TestErrorHandling`: Error handling tests
- `TestEndpointIntegration`: Full integration workflow tests

**Example Endpoints Tested:**
```
GET  /health                 - Service health check
GET  /api/orders            - List all orders
POST /api/orders            - Create new order
GET  /api/tickets           - List all tickets
GET  /api/calls             - List recent calls
POST /voice                 - Incoming call handler
POST /connect-action        - Call action handler
```

## Test Coverage

### Services Module Coverage
- ✅ Order lookup with various PO formats
- ✅ Support ticket creation with unique numbering
- ✅ AI tool execution (lookup, ticket creation, handoff)
- ✅ OpenAI API integration with error handling
- ✅ Call transfer functionality
- ✅ Call log persistence and truncation
- ✅ Tool definition validation

### API Endpoints Coverage
- ✅ Order CRUD operations
- ✅ Ticket listing and retrieval
- ✅ Call log management
- ✅ Twilio signature verification
- ✅ Error handling and status codes
- ✅ Request validation

## Testing Best Practices

### 1. Unit Tests
Unit tests focus on individual functions and classes in isolation using mocks.

```python
def test_lookup_order_case_insensitive(self, mock_db, sample_order):
    """Test that PO number lookup is case-insensitive."""
    mock_db.query.return_value.filter.return_value.first.return_value = sample_order
    result = lookup_order(mock_db, "po-1001")  # lowercase
    assert result["found"] is True
```

### 2. Integration Tests
Integration tests verify that multiple components work together correctly.

```python
def test_order_lifecycle(self):
    """Test complete order lifecycle from creation to retrieval."""
    order_data = {
        "po_number": "LIFECYCLE-001",
        "customer_name": "Test Customer",
        "item": "Test Product",
        "quantity": 100,
        "status": "Processing"
    }
    add_response = client.post("/api/orders", json=order_data)
    assert add_response.status_code == 200
    
    list_response = client.get("/api/orders")
    orders = list_response.json()
    assert any(o["po_number"] == "LIFECYCLE-001" for o in orders)
```

### 3. Error Handling Tests
Tests verify graceful error handling and appropriate status codes.

```python
def test_add_order_missing_required_fields(self):
    """Test adding order with missing required fields."""
    payload = {"po_number": "TEST-002"}  # Missing other fields
    response = client.post("/api/orders", json=payload)
    assert response.status_code == 400
    assert "Required fields" in response.json()["detail"]
```

## Configuration for Testing

### Environment Variables (.env)
```
# Local Development Environment
PUBLIC_BASE_URL=http://localhost:8000
ENVIRONMENT=development
BUSINESS_NAME=VoiceMate AI Demo

# For local testing without real credentials
OPENAI_API_KEY=sk-test-local
OPENAI_MODEL=gpt-4o-mini

# Twilio (can use dummy values for testing signature bypass)
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=test-token-local
TWILIO_PHONE_NUMBER=+11234567890
TRANSFER_TO_NUMBER=+919876543210

# SQLite for local development
DATABASE_URL=sqlite:///./voicemate.db

# Disable signature verification for local testing
VERIFY_TWILIO_SIGNATURES=false
```

## Real-time Functionality Testing

### Testing Voice Interactions

#### 1. Order Status Inquiry
```
Caller: "What's the status of purchase order PO-1001?"
Expected: AI looks up order and responds with status, delivery date, tracking info
```

#### 2. Support Ticket Creation
```
Caller: "I have a problem with my delivery"
AI: "Tell me more about the issue"
Caller: "Package arrived damaged"
Expected: AI creates ticket, provides ticket number to caller
```

#### 3. Human Handoff
```
Caller: "I want to speak to a real person"
Expected: Call transfers to configured number
```

### Testing Database Functionality

#### PostgreSQL Integration (Railway)
```bash
# Connect to Railway PostgreSQL
psql -h {railway-host} -U postgres -d voicemate_ai

# Verify tables created
\dt

# Check orders
SELECT * FROM orders;

# Check tickets
SELECT * FROM support_tickets;

# Check call logs
SELECT * FROM call_logs;
```

#### Local SQLite Testing
```bash
# Check SQLite database
sqlite3 voicemate.db

# Verify schema
.schema

# Query data
SELECT * FROM orders;
SELECT * FROM support_tickets;
SELECT * FROM call_logs;
```

## Continuous Integration / Continuous Deployment

### GitHub Actions Workflow
Tests are automatically run on every commit to ensure code quality:

```yaml
name: Test
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
      - name: Run tests
        run: |
          pytest tests/ -v --cov=app
      - name: Upload coverage
        uses: codecov/codecov-action@v2
```

## Troubleshooting

### Common Issues

#### 1. Tests Fail with Database Lock
**Solution**: Ensure no other instances are using the database
```bash
# Kill any hanging processes
pkill -f "python.*voicemate"
# Clear test database
rm voicemate.db
```

#### 2. OpenAI API Tests Fail
**Solution**: Mock the OpenAI client or provide valid API key
```python
@patch('app.services.client')
def test_with_mock_openai(self, mock_client):
    # Mock response
    mock_client.chat.completions.create.return_value = ...
```

#### 3. Twilio Signature Verification Fails
**Solution**: Disable verification in test environment
```python
# In .env for testing
VERIFY_TWILIO_SIGNATURES=false
```

## Performance Testing

### Load Testing with Locust
```bash
pip install locust

# Create locustfile.py with test scenarios
locust -f locustfile.py --host=http://localhost:8000
```

### Profiling
```bash
# Profile memory usage
python -m memory_profiler app/main.py

# Profile execution time
python -m cProfile app/main.py
```

## Test Maintenance

### Regular Updates
- Update test cases when features change
- Add tests for new API endpoints
- Update mocks when external APIs change
- Review and optimize slow tests

### Code Quality
```bash
# Run linting
pylint app/

# Check code formatting
black --check app/

# Type checking
mypy app/
```

## Deployment Testing

### Pre-deployment Checklist
- [ ] All tests pass locally
- [ ] Code coverage above 80%
- [ ] No linting errors
- [ ] Type checking passes
- [ ] Integration tests with staging database
- [ ] Load testing meets performance targets

### Post-deployment Verification
1. Health check: `curl https://voicemate-ai-production.up.railway.app/health`
2. API test: `curl https://voicemate-ai-production.up.railway.app/api/orders`
3. Test incoming call with real Twilio number
4. Check call logs in database
5. Monitor application logs for errors

## Summary

VoiceMate AI includes comprehensive testing coverage with:
- **42 passing test cases**
- **Unit tests** for core business logic
- **Integration tests** for API endpoints
- **Mock-based testing** for external services
- **Error handling** and edge case coverage
- **Database** testing for SQLite and PostgreSQL

This testing suite ensures reliability, correctness, and maintainability of the VoiceMate AI platform.
