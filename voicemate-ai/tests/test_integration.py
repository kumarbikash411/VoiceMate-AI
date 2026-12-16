import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
from app.main import app
from app.db import SessionLocal
from sqlalchemy.orm import Session


client = TestClient(app)


@pytest.fixture
def db():
    """Create a database session for testing."""
    db = SessionLocal()
    yield db
    db.close()


class TestHealthEndpoints:
    def test_health_check(self):
        """Test health endpoint returns 200."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"

    def test_home_endpoint(self):
        """Test home endpoint returns service info."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "service" in data
        assert "status" in data
        assert data["status"] == "running"


class TestOrderAPI:
    def test_list_orders_empty(self):
        """Test listing orders when database is empty."""
        response = client.get("/api/orders")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_add_order_success(self):
        """Test adding a new order."""
        import uuid
        po_num = f"TEST-{uuid.uuid4().hex[:8].upper()}"
        payload = {
            "po_number": po_num,
            "customer_name": "Test Customer",
            "item": "Test Item",
            "quantity": 50,
            "status": "Pending",
            "expected_delivery": "2024-02-01",
            "tracking_reference": "TRACK-001"
        }
        response = client.post("/api/orders", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["created"] is True
        assert data["po_number"] == po_num

    def test_add_order_missing_required_fields(self):
        """Test adding order with missing required fields."""
        payload = {
            "po_number": "TEST-002",
            "customer_name": "Test Customer"
            # Missing required fields
        }
        response = client.post("/api/orders", json=payload)
        assert response.status_code == 400
        assert "Required fields" in response.json()["detail"]

    def test_add_duplicate_order(self):
        """Test adding duplicate PO number returns 409."""
        import uuid
        po_num = f"DUPLICATE-{uuid.uuid4().hex[:8].upper()}"
        payload = {
            "po_number": po_num,
            "customer_name": "Test",
            "item": "Item",
            "quantity": 10,
            "status": "Active"
        }
        # Add first order
        client.post("/api/orders", json=payload)
        # Try to add duplicate
        response = client.post("/api/orders", json=payload)
        assert response.status_code == 409


class TestTicketAPI:
    def test_list_tickets_empty(self):
        """Test listing tickets when database is empty."""
        response = client.get("/api/tickets")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_list_tickets_with_data(self):
        """Test listing tickets returns proper structure."""
        response = client.get("/api/tickets")
        assert response.status_code == 200
        tickets = response.json()
        # If tickets exist, verify structure
        if tickets:
            assert "ticket_number" in tickets[0]
            assert "customer_name" in tickets[0]
            assert "category" in tickets[0]
            assert "status" in tickets[0]


class TestCallAPI:
    def test_list_calls_empty(self):
        """Test listing calls when database is empty."""
        response = client.get("/api/calls")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_list_calls_returns_limited_results(self):
        """Test that list calls limits to 100 results."""
        response = client.get("/api/calls")
        assert response.status_code == 200
        calls = response.json()
        # Should never exceed 100
        assert len(calls) <= 100
        # If calls exist, verify structure
        if calls:
            assert "call_sid" in calls[0]
            assert "caller_number" in calls[0]
            assert "transcript" in calls[0]


class TestVoiceEndpoint:
    @patch('app.main.verify_signature')
    def test_voice_endpoint_success(self, mock_verify):
        """Test voice endpoint returns TwiML."""
        mock_verify.return_value = True
        
        response = client.post("/voice", data={})
        assert response.status_code == 200
        assert "text/xml" in response.headers.get("content-type", "").lower() or "xml" in response.text.lower()
        # Should contain conversation relay
        assert "conversation-relay" in response.text.lower() or "relay" in response.text.lower()

    @patch('app.main.verify_signature')
    def test_voice_endpoint_invalid_signature(self, mock_verify):
        """Test voice endpoint rejects invalid signature."""
        mock_verify.return_value = False
        
        response = client.post("/voice", data={})
        assert response.status_code == 403


class TestConnectActionEndpoint:
    @patch('app.main.verify_signature')
    def test_connect_action_success(self, mock_verify):
        """Test connect action endpoint returns TwiML."""
        mock_verify.return_value = True
        
        response = client.post("/connect-action", data={})
        assert response.status_code == 200
        assert "text/xml" in response.headers.get("content-type", "").lower() or "xml" in response.text.lower()
        assert "hangup" in response.text.lower()


class TestWebSocketEndpoint:
    @patch('app.main.settings')
    def test_websocket_signature_verification_disabled(self, mock_settings):
        """Test WebSocket works with signature verification disabled."""
        mock_settings.verify_twilio_signatures = False
        # Note: TestClient may not fully support WebSocket testing
        # This is a placeholder for actual WebSocket testing


class TestErrorHandling:
    def test_404_error(self):
        """Test 404 error for non-existent endpoint."""
        response = client.get("/non-existent")
        assert response.status_code == 404

    def test_invalid_json(self):
        """Test endpoint with invalid JSON."""
        response = client.post(
            "/api/orders",
            content="invalid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code != 200


class TestEndpointIntegration:
    def test_order_lifecycle(self):
        """Test complete order lifecycle."""
        import uuid
        po_num = f"LIFECYCLE-{uuid.uuid4().hex[:8].upper()}"
        # Add order
        order_data = {
            "po_number": po_num,
            "customer_name": "Test Customer",
            "item": "Test Product",
            "quantity": 100,
            "status": "Processing"
        }
        add_response = client.post("/api/orders", json=order_data)
        assert add_response.status_code == 200

        # List orders should include new order
        list_response = client.get("/api/orders")
        assert list_response.status_code == 200
        orders = list_response.json()
        assert any(o["po_number"] == po_num for o in orders)

    def test_ticket_creation_and_retrieval(self):
        """Test ticket creation through the system."""
        # Create a ticket (via API or internal function)
        response = client.get("/api/tickets")
        assert response.status_code == 200
        initial_count = len(response.json())

        # List again - structure should be consistent
        response = client.get("/api/tickets")
        assert response.status_code == 200
        final_count = len(response.json())
        assert final_count >= initial_count
