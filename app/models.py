
from datetime import datetime, timezone

from . import db


class Incident(db.Model):
    __tablename__ = "incidents"

    # Primary Information
    id = db.Column(db.Integer, primary_key=True)
    ticket_number = db.Column(
        db.String(30),
        unique=True,
        nullable=False
    )
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)

    # Incident Classification
    category = db.Column(db.String(50), nullable=False)
    priority = db.Column(
        db.String(20),
        nullable=False,
        default="medium"
    )
    status = db.Column(
        db.String(30),
        nullable=False,
        default="open"
    )

    # Assignment
    reported_by = db.Column(db.String(100), nullable=True)
    assigned_to = db.Column(db.String(100), nullable=True)

    # SLA Tracking
    acknowledged_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )
    response_due_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )
    resolution_due_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )

    # Timestamps
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )
    resolved_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )

    def to_dict(self):
        return {
            "id": self.id,
            "ticket_number": self.ticket_number,
            "title": self.title,
            "description": self.description,

            "category": self.category,
            "priority": self.priority,
            "status": self.status,

            "reported_by": self.reported_by,
            "assigned_to": self.assigned_to,

            "acknowledged_at": (
                self.acknowledged_at.isoformat()
                if self.acknowledged_at else None
            ),
            "response_due_at": (
                self.response_due_at.isoformat()
                if self.response_due_at else None
            ),
            "resolution_due_at": (
                self.resolution_due_at.isoformat()
                if self.resolution_due_at else None
            ),

            "created_at": (
                self.created_at.isoformat()
                if self.created_at else None
            ),
            "resolved_at": (
                self.resolved_at.isoformat()
                if self.resolved_at else None
            ),
        }

class IncidentActivity(db.Model):
    __tablename__ = "incident_activities"

    id = db.Column(db.Integer, primary_key=True)

    incident_id = db.Column(
        db.Integer,
        db.ForeignKey("incidents.id"),
        nullable=False
    )

    action = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=True)
    performed_by = db.Column(db.String(100), nullable=True)

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    incident = db.relationship(
        "Incident",
        backref=db.backref(
            "activities",
            lazy=True,
            cascade="all, delete-orphan",
            order_by="IncidentActivity.created_at"
        )
    )

    def to_dict(self):
        return {
            "id": self.id,
            "incident_id": self.incident_id,
            "action": self.action,
            "description": self.description,
            "performed_by": self.performed_by,
            "created_at": (
                self.created_at.isoformat()
                if self.created_at else None
            )
        }
