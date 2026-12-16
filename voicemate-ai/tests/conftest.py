import pytest
import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add the app directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.db import Base
from app.models import Order, SupportTicket, CallLog


@pytest.fixture(scope="session")
def test_db():
    """Create a test database."""
    # Use in-memory SQLite for testing
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    
    yield SessionLocal
    
    # Cleanup
    Base.metadata.drop_all(engine)


@pytest.fixture
def db_session(test_db):
    """Create a database session for each test."""
    connection = test_db.get_bind().connect()
    transaction = connection.begin()
    session = test_db(bind=connection)
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def sample_orders(db_session):
    """Create sample orders for testing."""
    orders = [
        Order(
            po_number="PO-001",
            customer_name="Acme Corp",
            item="Widget A",
            quantity=100,
            status="Shipped",
            expected_delivery="2024-01-15",
            tracking_reference="TRACK-001"
        ),
        Order(
            po_number="PO-002",
            customer_name="Beta Inc",
            item="Component B",
            quantity=50,
            status="Processing",
            expected_delivery="2024-01-20",
            tracking_reference="TRACK-002"
        ),
    ]
    db_session.add_all(orders)
    db_session.commit()
    return orders


@pytest.fixture
def sample_tickets(db_session):
    """Create sample tickets for testing."""
    tickets = [
        SupportTicket(
            ticket_number="VM-00001",
            caller_number="+919876543210",
            customer_name="John Doe",
            category="Delivery",
            description="Package not delivered as expected",
            status="Open"
        ),
        SupportTicket(
            ticket_number="VM-00002",
            caller_number="+919876543211",
            customer_name="Jane Smith",
            category="Billing",
            description="Incorrect invoice amount",
            status="Open"
        ),
    ]
    db_session.add_all(tickets)
    db_session.commit()
    return tickets


@pytest.fixture
def sample_calls(db_session):
    """Create sample call logs for testing."""
    calls = [
        CallLog(
            call_sid="call-001",
            caller_number="+919876543210",
            transcript="Caller: What is the status of my order?\nAssistant: Let me look that up for you.",
            summary="Customer inquired about order status"
        ),
        CallLog(
            call_sid="call-002",
            caller_number="+919876543211",
            transcript="Caller: I want to report a problem.\nAssistant: I'll create a support ticket for you.",
            summary="Support ticket created"
        ),
    ]
    db_session.add_all(calls)
    db_session.commit()
    return calls
