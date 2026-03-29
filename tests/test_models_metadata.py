from core.db import Base
import core.models  # noqa: F401


def test_expected_tables_registered() -> None:
    expected_tables = {
        "approvals",
        "audit_events",
        "connector_accounts",
        "document_chunks",
        "documents",
        "follow_ups",
        "ingestion_runs",
        "memory_items",
        "users",
    }

    assert expected_tables.issubset(Base.metadata.tables.keys())
