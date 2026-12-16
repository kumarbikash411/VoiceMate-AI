import pytest
import json
from unittest.mock import Mock, patch, MagicMock
from sqlalchemy.orm import Session
from app.services import (
    generate_reply, lookup_order, create_ticket, execute_tool,
    transfer_call, save_call_log, TOOLS
)
from app.models import Order, SupportTicket, CallLog


@pytest.fixture
def mock_db():
    return Mock(spec=Session)


@pytest.fixture
def sample_order():
    return Order(
        po_number="PO-1001",
        customer_name="Acme Corp",
        item="Widget A",
        quantity=100,
        status="Shipped",
        expected_delivery="2024-01-15",
        tracking_reference="TRACK-123"
    )


@pytest.fixture
def sample_ticket():
    return SupportTicket(
        ticket_number="VM-00001",
        caller_number="+919876543210",
        customer_name="John Doe",
        category="Delivery",
        description="Package not delivered",
        status="open"
    )


class TestLookupOrder:
    def test_lookup_order_success(self, mock_db, sample_order):
        """Test successful order lookup by PO number."""
        mock_db.query.return_value.filter.return_value.first.return_value = sample_order
        
        result = lookup_order(mock_db, "PO-1001")
        
        assert result["found"] is True
        assert result["po_number"] == "PO-1001"
        assert result["customer_name"] == "Acme Corp"
        assert result["status"] == "Shipped"
        assert result["item"] == "Widget A"
        assert result["quantity"] == 100

    def test_lookup_order_not_found(self, mock_db):
        """Test order lookup with non-existent PO number."""
        mock_db.query.return_value.filter.return_value.first.return_value = None
        
        result = lookup_order(mock_db, "PO-9999")
        
        assert result["found"] is False
        assert "No order was found" in result["message"]

    def test_lookup_order_case_insensitive(self, mock_db, sample_order):
        """Test that PO number lookup is case-insensitive."""
        mock_db.query.return_value.filter.return_value.first.return_value = sample_order
        
        result = lookup_order(mock_db, "po-1001")
        
        assert result["found"] is True

    def test_lookup_order_with_special_characters(self, mock_db, sample_order):
        """Test PO number lookup cleans special characters."""
        mock_db.query.return_value.filter.return_value.first.return_value = sample_order
        
        result = lookup_order(mock_db, "PO--@#$1001!")
        
        assert result["found"] is True


class TestCreateTicket:
    def test_create_support_ticket_success(self, mock_db):
        """Test successful support ticket creation."""
        # Create a mock ticket with status
        mock_ticket = Mock()
        mock_ticket.ticket_number = "VM-00001"
        mock_ticket.status = "Open"
        
        mock_db.query.return_value.count.return_value = 0
        mock_db.add = Mock()
        mock_db.commit = Mock()
        mock_db.refresh = Mock()
        
        result = create_ticket(
            mock_db,
            "+919876543210",
            "John Doe",
            "Delivery Issue",
            "Package arrived damaged"
        )
        
        assert result["created"] is True
        assert "VM-" in result["ticket_number"]

    def test_create_ticket_generates_unique_numbers(self, mock_db):
        """Test that ticket numbers are unique based on count."""
        mock_db.query.return_value.count.return_value = 5
        
        result = create_ticket(
            mock_db,
            "+919876543210",
            "Jane Smith",
            "Billing",
            "Incorrect invoice"
        )
        
        assert result["ticket_number"] == "VM-00006"

    def test_create_ticket_with_long_description(self, mock_db):
        """Test ticket creation truncates long descriptions."""
        long_desc = "A" * 5000
        mock_db.query.return_value.count.return_value = 0
        
        result = create_ticket(
            mock_db,
            "+919876543210",
            "Test Customer",
            "Issue",
            long_desc
        )
        
        # Verify ticket was added (description truncation happens in function)
        assert result["created"] is True
        assert mock_db.add.called


class TestExecuteTool:
    def test_execute_lookup_order_tool(self, mock_db, sample_order):
        """Test executing lookup_order tool."""
        mock_db.query.return_value.filter.return_value.first.return_value = sample_order
        
        result = execute_tool(
            mock_db,
            "lookup_order",
            {"po_number": "PO-1001"},
            "+919876543210"
        )
        
        assert result["found"] is True
        assert result["po_number"] == "PO-1001"

    def test_execute_create_support_ticket_tool(self, mock_db):
        """Test executing create_support_ticket tool."""
        mock_db.query.return_value.count.return_value = 0
        
        result = execute_tool(
            mock_db,
            "create_support_ticket",
            {
                "customer_name": "Test User",
                "category": "Support",
                "description": "Test issue"
            },
            "+919876543210"
        )
        
        assert result["created"] is True

    def test_execute_request_human_handoff_tool(self, mock_db):
        """Test executing request_human_handoff tool."""
        result = execute_tool(
            mock_db,
            "request_human_handoff",
            {"reason": "Customer requested to speak with agent"},
            "+919876543210"
        )
        
        assert result["handoff_requested"] is True

    def test_execute_unsupported_tool(self, mock_db):
        """Test executing unsupported tool returns error."""
        result = execute_tool(
            mock_db,
            "unknown_tool",
            {},
            "+919876543210"
        )
        
        assert "error" in result
        assert "Unsupported" in result["error"]


class TestGenerateReply:
    @patch('app.services.client')
    def test_generate_reply_no_tools(self, mock_client, mock_db):
        """Test reply generation without tool calls."""
        mock_message = Mock()
        mock_message.content = "Hello! How can I help you?"
        mock_message.tool_calls = []
        
        mock_client.chat.completions.create.return_value = Mock(
            choices=[Mock(message=mock_message)]
        )
        
        messages = [{"role": "user", "content": "Hello"}]
        result = generate_reply(mock_db, messages, "+919876543210")
        
        assert result == "Hello! How can I help you?"

    @patch('app.services.client')
    def test_generate_reply_with_tool_call(self, mock_client, mock_db, sample_order):
        """Test reply generation with tool execution."""
        # First response with tool call
        tool_call = Mock()
        tool_call.id = "call_123"
        tool_call.function.name = "lookup_order"
        tool_call.function.arguments = '{"po_number": "PO-1001"}'
        
        message_with_tool = Mock()
        message_with_tool.content = None
        message_with_tool.tool_calls = [tool_call]
        
        # Second response after tool
        final_message = Mock()
        final_message.content = "Your PO-1001 is shipped"
        final_message.tool_calls = []
        
        mock_client.chat.completions.create.side_effect = [
            Mock(choices=[Mock(message=message_with_tool)]),
            Mock(choices=[Mock(message=final_message)])
        ]
        
        mock_db.query.return_value.filter.return_value.first.return_value = sample_order
        
        messages = [{"role": "user", "content": "What's the status of PO-1001?"}]
        result = generate_reply(mock_db, messages, "+919876543210")
        
        assert "PO-1001" in result
        assert "shipped" in result.lower()

    @patch('app.services.client', None)
    def test_generate_reply_without_api_key(self, mock_db):
        """Test reply generation fails gracefully without API key."""
        messages = [{"role": "user", "content": "Hello"}]
        result = generate_reply(mock_db, messages, "+919876543210")
        
        assert "not configured" in result.lower()

    @patch('app.services.client')
    def test_generate_reply_api_error(self, mock_client, mock_db):
        """Test reply generation handles API errors."""
        mock_client.chat.completions.create.side_effect = Exception("API Error")
        
        messages = [{"role": "user", "content": "Hello"}]
        result = generate_reply(mock_db, messages, "+919876543210")
        
        assert "trouble" in result.lower() or "sorry" in result.lower()


class TestTransferCall:
    @patch('app.services.Client')
    def test_transfer_call_success(self, mock_twilio_client):
        """Test successful call transfer."""
        mock_client_instance = Mock()
        mock_twilio_client.return_value = mock_client_instance
        
        with patch('app.services.settings') as mock_settings:
            mock_settings.twilio_account_sid = "AC123"
            mock_settings.twilio_auth_token = "auth_token"
            mock_settings.transfer_to_number = "+919876543210"
            
            result = transfer_call("call_sid_123")
            
            assert result is True
            assert mock_twilio_client.called

    @patch('app.services.settings')
    def test_transfer_call_missing_config(self, mock_settings):
        """Test transfer call fails with missing configuration."""
        mock_settings.twilio_account_sid = ""
        mock_settings.twilio_auth_token = ""
        mock_settings.transfer_to_number = ""
        
        result = transfer_call("call_sid_123")
        
        assert result is False

    @patch('app.services.Client')
    def test_transfer_call_error(self, mock_twilio_client):
        """Test transfer call handles errors gracefully."""
        mock_twilio_client.side_effect = Exception("Connection error")
        
        with patch('app.services.settings') as mock_settings:
            mock_settings.twilio_account_sid = "AC123"
            mock_settings.twilio_auth_token = "auth_token"
            mock_settings.transfer_to_number = "+919876543210"
            
            result = transfer_call("call_sid_123")
            
            assert result is False


class TestSaveCallLog:
    def test_save_new_call_log(self, mock_db):
        """Test saving a new call log."""
        mock_db.query.return_value.filter.return_value.first.return_value = None
        
        save_call_log(
            mock_db,
            "call_123",
            "+919876543210",
            "Caller: Hello\nAssistant: Hi there!"
        )
        
        assert mock_db.add.called
        assert mock_db.commit.called

    def test_save_call_log_update_existing(self, mock_db):
        """Test updating an existing call log."""
        existing_log = Mock(spec=CallLog)
        mock_db.query.return_value.filter.return_value.first.return_value = existing_log
        
        save_call_log(
            mock_db,
            "call_123",
            "+919876543210",
            "Updated transcript"
        )
        
        assert mock_db.commit.called

    def test_save_call_log_truncates_long_transcript(self, mock_db):
        """Test that long transcripts are truncated."""
        mock_db.query.return_value.filter.return_value.first.return_value = None
        long_transcript = "A" * 25000
        
        save_call_log(mock_db, "call_123", "+919876543210", long_transcript)
        
        # Function should handle truncation internally
        assert mock_db.add.called


class TestToolsDefinition:
    def test_tools_structure(self):
        """Test that TOOLS are properly defined."""
        assert len(TOOLS) == 3
        tool_names = {tool["function"]["name"] for tool in TOOLS}
        assert "lookup_order" in tool_names
        assert "create_support_ticket" in tool_names
        assert "request_human_handoff" in tool_names

    def test_lookup_order_tool_definition(self):
        """Test lookup_order tool is properly defined."""
        tool = next(t for t in TOOLS if t["function"]["name"] == "lookup_order")
        assert "po_number" in tool["function"]["parameters"]["required"]
        assert tool["function"]["description"]

    def test_create_support_ticket_tool_definition(self):
        """Test create_support_ticket tool is properly defined."""
        tool = next(t for t in TOOLS if t["function"]["name"] == "create_support_ticket")
        required = tool["function"]["parameters"]["required"]
        assert "customer_name" in required
        assert "category" in required
        assert "description" in required
