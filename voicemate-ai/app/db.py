import os
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from .config import settings

class Base(DeclarativeBase):
    pass

db_url = settings.database_url
if db_url.startswith("postgres://"):
    db_url = "postgresql+psycopg://" + db_url[len("postgres://"):]
elif db_url.startswith("postgresql://"):
    db_url = "postgresql+psycopg://" + db_url[len("postgresql://"):]

connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine = create_engine(db_url, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

def init_db():
    from . import models  # noqa
    Base.metadata.create_all(bind=engine)
    seed_demo_data()

def seed_demo_data():
    from .models import Order
    db = SessionLocal()
    try:
        if db.query(Order).count() == 0:
            db.add_all([
                Order(po_number="PO-1001", customer_name="Acme Technologies", item="Network switches", quantity=5, status="Dispatched", expected_delivery="2026-12-18", tracking_reference="DEMO-TRK-1001"),
                Order(po_number="PO-1002", customer_name="Bluebird Systems", item="Fiber patch cords", quantity=60, status="Processing", expected_delivery="2026-12-22", tracking_reference=""),
                Order(po_number="PO-1003", customer_name="Mistral Solutions", item="Wireless access points", quantity=4, status="Ready for dispatch", expected_delivery="2026-12-19", tracking_reference=""),
            ])
            db.commit()
    finally:
        db.close()
