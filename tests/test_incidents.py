
def test_create_incident(client):
    response = client.post("/api/incidents", json={
        "title": "BGP Peer Down",
        "category": "routing",
        "priority": "critical",
        "description": "BGP neighbor tidak established",
        "reported_by": "NOC",
        "assigned_to": "Alman"
    })

    assert response.status_code == 201
    data = response.get_json()
    assert data["incident"]["title"] == "BGP Peer Down"
    assert data["incident"]["priority"] == "critical"


def test_create_incident_invalid_category(client):
    response = client.post("/api/incidents", json={
        "title": "Test Incident",
        "category": "invalid-category"
    })

    assert response.status_code == 400


def test_get_incident_not_found(client):
    response = client.get("/api/incidents/9999")
    assert response.status_code == 404


def test_update_incident(client):
    created = client.post("/api/incidents", json={
        "title": "Link Down",
        "category": "connectivity"
    })

    incident_id = created.get_json()["incident"]["id"]

    response = client.patch(f"/api/incidents/{incident_id}", json={
        "priority": "high",
        "status": "in_progress",
        "assigned_to": "Alman"
    })

    assert response.status_code == 200
    data = response.get_json()["incident"]
    assert data["priority"] == "high"
    assert data["status"] == "in_progress"


def test_delete_incident(client):
    created = client.post("/api/incidents", json={
        "title": "Router Offline",
        "category": "hardware"
    })

    incident_id = created.get_json()["incident"]["id"]

    response = client.delete(f"/api/incidents/{incident_id}")
    assert response.status_code == 200

    check = client.get(f"/api/incidents/{incident_id}")
    assert check.status_code == 404

def test_acknowledge_incident(client):
    created = client.post("/api/incidents", json={
        "title": "BGP Session Down",
        "category": "routing",
        "priority": "critical"
    })

    incident_id = created.get_json()["incident"]["id"]

    response = client.post(
        f"/api/incidents/{incident_id}/acknowledge"
    )

    assert response.status_code == 200

    data = response.get_json()["incident"]
    assert data["status"] == "in_progress"
    assert data["acknowledged_at"] is not None
    assert data["sla"]["mtta_minutes"] is not None


def test_acknowledge_incident_only_once(client):
    created = client.post("/api/incidents", json={
        "title": "Router Offline",
        "category": "hardware"
    })

    incident_id = created.get_json()["incident"]["id"]

    client.post(f"/api/incidents/{incident_id}/acknowledge")

    first = client.get(
        f"/api/incidents/{incident_id}"
    ).get_json()["incident"]["acknowledged_at"]

    client.post(f"/api/incidents/{incident_id}/acknowledge")

    second = client.get(
        f"/api/incidents/{incident_id}"
    ).get_json()["incident"]["acknowledged_at"]

    assert first == second


def test_acknowledge_resolved_incident_rejected(client):
    created = client.post("/api/incidents", json={
        "title": "Resolved Link",
        "category": "connectivity"
    })

    incident_id = created.get_json()["incident"]["id"]

    client.patch(
        f"/api/incidents/{incident_id}",
        json={"status": "resolved"}
    )

    response = client.post(
        f"/api/incidents/{incident_id}/acknowledge"
    )

    assert response.status_code == 400


def test_update_priority_recalculates_sla(client):
    created = client.post("/api/incidents", json={
        "title": "Core Router Problem",
        "category": "routing",
        "priority": "critical"
    })

    incident_id = created.get_json()["incident"]["id"]

    response = client.patch(
        f"/api/incidents/{incident_id}",
        json={"priority": "high"}
    )

    assert response.status_code == 200

    data = response.get_json()["incident"]

    assert data["priority"] == "high"
    assert data["response_due_at"] is not None
    assert data["resolution_due_at"] is not None


def test_resolve_incident_records_mttr(client):
    created = client.post("/api/incidents", json={
        "title": "Internet Link Down",
        "category": "connectivity"
    })

    incident_id = created.get_json()["incident"]["id"]

    response = client.patch(
        f"/api/incidents/{incident_id}",
        json={"status": "resolved"}
    )

    assert response.status_code == 200

    data = response.get_json()["incident"]

    assert data["status"] == "resolved"
    assert data["resolved_at"] is not None
    assert data["sla"]["mttr_minutes"] is not None


def test_sla_analytics(client):
    response = client.get("/api/incidents/analytics/sla")

    assert response.status_code == 200

    data = response.get_json()

    assert data["total_incidents"] == 0
    assert data["response_breaches"] == 0
    assert data["resolution_breaches"] == 0
