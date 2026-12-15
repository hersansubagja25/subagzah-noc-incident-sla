from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from app.services.sla import (
    calculate_deadlines,
    calculate_sla_status,
)


def test_critical_sla_deadlines():
    created_at = datetime(2026, 12, 15, 6, 0, tzinfo=timezone.utc)

    deadlines = calculate_deadlines(created_at, "critical")

    assert deadlines["response_due_at"] == created_at + timedelta(minutes=15)
    assert deadlines["resolution_due_at"] == created_at + timedelta(minutes=240)


def test_response_sla_breach():
    created_at = datetime(2026, 12, 15, 6, 0, tzinfo=timezone.utc)

    incident = SimpleNamespace(
        created_at=created_at,
        priority="critical",
        acknowledged_at=None,
        resolved_at=None,
    )

    result = calculate_sla_status(
        incident,
        now=created_at + timedelta(minutes=20),
    )

    assert result["response_breached"] is True
    assert result["resolution_breached"] is False


def test_resolution_sla_breach():
    created_at = datetime(2026, 12, 15, 6, 0, tzinfo=timezone.utc)

    incident = SimpleNamespace(
        created_at=created_at,
        priority="critical",
        acknowledged_at=created_at + timedelta(minutes=5),
        resolved_at=None,
    )

    result = calculate_sla_status(
        incident,
        now=created_at + timedelta(minutes=300),
    )

    assert result["response_breached"] is False
    assert result["resolution_breached"] is True
    assert result["mtta_minutes"] == 5
