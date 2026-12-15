

from datetime import datetime, timezone

from flask import Blueprint, jsonify, request

from app import db
from app.models import Incident, IncidentActivity
from app.services.sla import (
    SLA_POLICIES,
    calculate_deadlines,
    calculate_sla_status,
    utc_now,
)

incidents_bp = Blueprint(
    "incidents",
    __name__,
    url_prefix="/api/incidents"
)

VALID_PRIORITIES = {"critical", "high", "medium", "low"}
VALID_STATUSES = {"open", "in_progress", "resolved", "closed"}

VALID_CATEGORIES = {
    "connectivity",
    "routing",
    "hardware",
    "performance",
    "security",
    "other",
}


def get_incident_or_404(incident_id):
    incident = db.session.get(Incident, incident_id)

    if incident is None:
        return None, (jsonify({"error": "Incident not found"}), 404)

    return incident, None


def incident_payload(incident):
    data = incident.to_dict()
    data["sla"] = calculate_sla_status(incident)
    return data

def log_activity(incident, action, description, performed_by="NOC"):
    activity = IncidentActivity(
        incident_id=incident.id,
        action=action,
        description=description,
        performed_by=performed_by,
        created_at=utc_now(),
    )

    db.session.add(activity)


@incidents_bp.route("", methods=["POST"])
def create_incident():
    data = request.get_json(silent=True) or {}

    title = data.get("title")
    category = data.get("category")
    priority = data.get("priority", "medium")

    if not isinstance(title, str) or not title.strip():
        return jsonify({"error": "Title is required"}), 400

    if category not in VALID_CATEGORIES:
        return jsonify({"error": "Invalid category"}), 400

    if priority not in VALID_PRIORITIES:
        return jsonify({"error": "Invalid priority"}), 400

    created_at = utc_now()
    deadlines = calculate_deadlines(created_at, priority)

    ticket_number = f"NOC-{created_at:%Y%m%d%H%M%S%f}"

    incident = Incident(
        ticket_number=ticket_number,
        title=title.strip(),
        description=data.get("description"),
        category=category,
        priority=priority,
        status="open",
        reported_by=data.get("reported_by"),
        assigned_to=data.get("assigned_to"),
        created_at=created_at,
        response_due_at=deadlines["response_due_at"],
        resolution_due_at=deadlines["resolution_due_at"],
    )

    db.session.add(incident)
    db.session.flush()

    log_activity(
        incident=incident,
        action="created",
        description=f"Incident created with {priority} priority",
        performed_by=data.get("reported_by") or "NOC",
    )

    db.session.commit()
    return jsonify({
        "message": "Incident created successfully",
        "incident": incident_payload(incident),
    }), 201


@incidents_bp.route("/<int:incident_id>", methods=["GET"])
def get_incident(incident_id):
    incident, error = get_incident_or_404(incident_id)

    if error:
        return error

    return jsonify({
        "incident": incident_payload(incident)
    })


@incidents_bp.route("/<int:incident_id>", methods=["PATCH"])
def update_incident(incident_id):
    incident, error = get_incident_or_404(incident_id)

    if error:
        return error

    data = request.get_json(silent=True) or {}

    if "priority" in data:
        if data["priority"] not in VALID_PRIORITIES:
            return jsonify({"error": "Invalid priority"}), 400

        incident.priority = data["priority"]

        deadlines = calculate_deadlines(
            incident.created_at,
            incident.priority
        )

        incident.response_due_at = deadlines["response_due_at"]
        incident.resolution_due_at = deadlines["resolution_due_at"]

    if "status" in data:
        status = data["status"]

        if status not in VALID_STATUSES:
            return jsonify({"error": "Invalid status"}), 400

        old_status = incident.status

        if old_status != status:
            incident.status = status

            log_activity(
                incident=incident,
                action="status_changed",
                description=f"Status changed from {old_status} to {status}",
                performed_by=incident.assigned_to or "NOC",
            )

        if status in {"resolved", "closed"}:
            if incident.resolved_at is None:
                incident.resolved_at = utc_now()
        else:
            incident.resolved_at = None

    if "assigned_to" in data:
        incident.assigned_to = data["assigned_to"]

    db.session.commit()

    return jsonify({
        "message": "Incident updated successfully",
        "incident": incident_payload(incident),
    })


@incidents_bp.route(
    "/<int:incident_id>/acknowledge",
    methods=["POST"]
)
def acknowledge_incident(incident_id):
    incident, error = get_incident_or_404(incident_id)

    if error:
        return error

    if incident.status in {"resolved", "closed"}:
        return jsonify({
            "error": "Cannot acknowledge a resolved or closed incident"
        }), 400

    if incident.acknowledged_at is None:
        incident.acknowledged_at = utc_now()

        log_activity(
            incident=incident,
            action="acknowledged",
            description="Incident acknowledged by NOC",
            performed_by=incident.assigned_to or "NOC",
        )

    if incident.status == "open":
        incident.status = "in_progress"

    db.session.commit()

    return jsonify({
        "message": "Incident acknowledged successfully",
        "incident": incident_payload(incident),
    })


@incidents_bp.route(
    "/<int:incident_id>/sla",
    methods=["GET"]
)
def get_incident_sla(incident_id):
    incident, error = get_incident_or_404(incident_id)

    if error:
        return error

    return jsonify({
        "ticket_number": incident.ticket_number,
        "priority": incident.priority,
        "sla_policy": SLA_POLICIES[incident.priority],
        "response_due_at": (
            incident.response_due_at.isoformat()
            if incident.response_due_at else None
        ),
        "resolution_due_at": (
            incident.resolution_due_at.isoformat()
            if incident.resolution_due_at else None
        ),
        "metrics": calculate_sla_status(incident),
    })


@incidents_bp.route("/analytics/sla", methods=["GET"])
def sla_analytics():
    incidents = Incident.query.all()

    total = len(incidents)

    metrics = [
        calculate_sla_status(incident)
        for incident in incidents
    ]

    acknowledged = [
        item["mtta_minutes"]
        for item in metrics
        if item["mtta_minutes"] is not None
    ]

    resolved = [
        item["mttr_minutes"]
        for item in metrics
        if item["mttr_minutes"] is not None
    ]

    response_breaches = sum(
        item["response_breached"] for item in metrics
    )

    resolution_breaches = sum(
        item["resolution_breached"] for item in metrics
    )

    def average(values):
        if not values:
            return None

        return round(sum(values) / len(values), 2)

    return jsonify({
        "total_incidents": total,
        "acknowledged_incidents": len(acknowledged),
        "resolved_incidents": len(resolved),
        "mtta_minutes": average(acknowledged),
        "mttr_minutes": average(resolved),
        "response_breaches": response_breaches,
        "resolution_breaches": resolution_breaches,
        "response_breach_rate": (
            round(response_breaches / total * 100, 2)
            if total else 0
        ),
        "resolution_breach_rate": (
            round(resolution_breaches / total * 100, 2)
            if total else 0
        ),
    })


@incidents_bp.route("/<int:incident_id>", methods=["DELETE"])
def delete_incident(incident_id):
    incident, error = get_incident_or_404(incident_id)

    if error:
        return error

    db.session.delete(incident)
    db.session.commit()

    return jsonify({
        "message": "Incident deleted successfully"
    })
@incidents_bp.route(
    "/<int:incident_id>/activities",
    methods=["GET"]
)
def get_incident_activities(incident_id):
    incident, error = get_incident_or_404(incident_id)

    if error:
        return error

    activities = (
        IncidentActivity.query
        .filter_by(incident_id=incident.id)
        .order_by(IncidentActivity.created_at.desc())
        .all()
    )

    return jsonify({
        "incident_id": incident.id,
        "ticket_number": incident.ticket_number,
        "total_activities": len(activities),
        "activities": [
            activity.to_dict()
            for activity in activities
        ],
    })
