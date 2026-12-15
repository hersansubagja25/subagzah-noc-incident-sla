
from datetime import datetime, timedelta, timezone


SLA_POLICIES = {
    "critical": {
        "response_minutes": 15,
        "resolution_minutes": 240,
    },
    "high": {
        "response_minutes": 30,
        "resolution_minutes": 480,
    },
    "medium": {
        "response_minutes": 120,
        "resolution_minutes": 1440,
    },
    "low": {
        "response_minutes": 240,
        "resolution_minutes": 4320,
    },
}


def utc_now():
    return datetime.now(timezone.utc)


def calculate_deadlines(created_at, priority):
    policy = SLA_POLICIES[priority]

    return {
        "response_due_at": created_at + timedelta(
            minutes=policy["response_minutes"]
        ),
        "resolution_due_at": created_at + timedelta(
            minutes=policy["resolution_minutes"]
        ),
    }


def elapsed_minutes(start, end):
    if not start or not end:
        return None

    if start.tzinfo is None:
        start = start.replace(tzinfo=timezone.utc)

    if end.tzinfo is None:
        end = end.replace(tzinfo=timezone.utc)

    return round((end - start).total_seconds() / 60, 2)


def calculate_sla_status(incident, now=None):
    now = now or utc_now()

    acknowledged = incident.acknowledged_at
    resolved = incident.resolved_at

    response_end = acknowledged or now
    resolution_end = resolved or now

    response_breached = (
        elapsed_minutes(incident.created_at, response_end)
        > SLA_POLICIES[incident.priority]["response_minutes"]
    )

    resolution_breached = (
        elapsed_minutes(incident.created_at, resolution_end)
        > SLA_POLICIES[incident.priority]["resolution_minutes"]
    )

    return {
        "response_breached": bool(response_breached),
        "resolution_breached": bool(resolution_breached),
        "mtta_minutes": elapsed_minutes(
            incident.created_at, acknowledged
        ),
        "mttr_minutes": elapsed_minutes(
            incident.created_at, resolved
        ),
    }
