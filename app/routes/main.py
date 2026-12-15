
from flask import Blueprint, jsonify, render_template
from app.models import Incident

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    return render_template("dashboard.html")


@main_bp.route("/api/health")
def health():
    return jsonify({
        "status": "healthy",
        "service": "noc-incident-sla"
    })


@main_bp.route("/api/incidents")
def incidents():
    records = Incident.query.order_by(
        Incident.created_at.desc()
    ).all()

    return jsonify({
        "total": len(records),
        "incidents": [
            record.to_dict() for record in records
        ]
    })
