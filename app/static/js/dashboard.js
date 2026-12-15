async function openIncidentDetails(incidentId) {
    const modalElement = document.getElementById("incidentDetailModal");
    const modal = bootstrap.Modal.getOrCreateInstance(modalElement);

    document.getElementById("detailTicketNumber").textContent = "Loading...";
    document.getElementById("detailTitle").textContent = "Loading incident...";
    document.getElementById("detailDescription").textContent = "";
    document.getElementById("detailPriority").textContent = "-";
    document.getElementById("detailStatus").textContent = "-";
    document.getElementById("detailAssigned").textContent = "-";
    document.getElementById("incidentActivityTimeline").innerHTML =
        '<p class="muted">Loading activities...</p>';

    modal.show();

    try {
        const [incidentResponse, activityResponse] = await Promise.all([
            fetch(`/api/incidents/${incidentId}`),
            fetch(`/api/incidents/${incidentId}/activities`)
        ]);

        if (!incidentResponse.ok || !activityResponse.ok) {
            throw new Error("Failed to load incident details");
        }

        const incidentData = await incidentResponse.json();
        const activityData = await activityResponse.json();
        const incident = incidentData.incident || incidentData;

        document.getElementById("detailTicketNumber").textContent =
            incident.ticket_number || "-";

        document.getElementById("detailTitle").textContent =
            incident.title || "-";

        document.getElementById("detailDescription").textContent =
            incident.description || "No description available.";

        document.getElementById("detailPriority").textContent =
            (incident.priority || "-").toUpperCase();

        document.getElementById("detailStatus").textContent =
            (incident.status || "-").replace("_", " ").toUpperCase();

        document.getElementById("detailAssigned").textContent =
            incident.assigned_to || "Unassigned";

        renderIncidentTimeline(activityData.activities || []);

    } catch (error) {
        console.error("Incident detail error:", error);

        document.getElementById("incidentActivityTimeline").innerHTML =
            '<p class="text-danger">Unable to load incident details.</p>';
    }
}

function renderIncidentTimeline(activities) {
    const timeline = document.getElementById("incidentActivityTimeline");

    if (!activities.length) {
        timeline.innerHTML =
            '<p class="muted">No activity recorded yet.</p>';
        return;
    }

    timeline.innerHTML = activities.map(activity => `
        <div class="timeline-item">
            <div class="timeline-dot"></div>
            <div class="timeline-content">
                <strong>${escapeHTML(
                    (activity.action || "activity").replaceAll("_", " ").toUpperCase()
                )}</strong>
                <p>${escapeHTML(activity.description || "-")}</p>
                <small>
                    ${escapeHTML(activity.performed_by || "System")}
                    · ${formatDate(activity.created_at)}
                </small>
            </div>
        </div>
    `).join("");
}
const API = {
    incidents: "/api/incidents",
    analytics: "/api/incidents/analytics/sla"
};

function formatNumber(value) {
    if (value === null || value === undefined) {
        return "N/A";
    }

    return Number(value).toFixed(2);
}

function formatDate(value) {
    if (!value) return "-";

    return new Date(value).toLocaleString("id-ID", {
        day: "2-digit",
        month: "short",
        year: "numeric",
        hour: "2-digit",
        minute: "2-digit"
    });
}

function priorityBadge(priority) {
    const colors = {
        critical: "priority-critical",
        high: "priority-high",
        medium: "priority-medium",
        low: "priority-low"
    };

    const css = colors[priority] || "priority-medium";

    return `<span class="priority-badge ${css}">
        ${escapeHTML(priority)}
    </span>`;
}

function statusBadge(status) {
    const colors = {
        open: "status-open",
        in_progress: "status-progress",
        resolved: "status-resolved",
        closed: "status-closed"
    };

    const css = colors[status] || "status-open";

    return `<span class="status-badge ${css}">
        ${escapeHTML(status.replace("_", " "))}
    </span>`;
}

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[char]);
}

async function loadDashboard() {
    try {
        const [incidentResponse, analyticsResponse] = await Promise.all([
            fetch(API.incidents),
            fetch(API.analytics)
        ]);

        if (!incidentResponse.ok || !analyticsResponse.ok) {
            throw new Error("API request failed");
        }

        const incidentData = await incidentResponse.json();
        const analytics = await analyticsResponse.json();

        const incidents = incidentData.incidents || [];

        const openCount = incidents.filter(item =>
            ["open", "in_progress"].includes(item.status)
        ).length;

        const resolvedCount = incidents.filter(item =>
            ["resolved", "closed"].includes(item.status)
        ).length;

        document.getElementById("totalIncidents").textContent =
            analytics.total_incidents ?? incidentData.total ?? 0;

        document.getElementById("openIncidents").textContent =
            openCount;

        document.getElementById("resolvedIncidents").textContent =
            resolvedCount;

        document.getElementById("slaBreaches").textContent =
            (analytics.response_breaches || 0) +
            (analytics.resolution_breaches || 0);

        document.getElementById("mttaValue").textContent =
            formatNumber(analytics.mtta_minutes);

        document.getElementById("mttrValue").textContent =
            formatNumber(analytics.mttr_minutes);

        document.getElementById("responseBreach").textContent =
            `${formatNumber(analytics.response_breach_rate)}%`;

        document.getElementById("resolutionBreach").textContent =
            `${formatNumber(analytics.resolution_breach_rate)}%`;

        renderIncidents(incidents);

    } catch (error) {
        console.error("Dashboard error:", error);

        document.getElementById("incidentTable").innerHTML = `
            <tr>
                <td colspan="6" class="text-center py-4">
                    Unable to load dashboard data.
                    Check Flask API connection.
                </td>
            </tr>
        `;
    }
}



function renderIncidents(incidents) {
    const table = document.getElementById("incidentTable");

    if (!incidents || incidents.length === 0) {
        table.innerHTML = `
            <tr>
                <td colspan="7" class="text-center text-secondary py-4">
                    No incidents found
                </td>
            </tr>
        `;
        return;
    }

    table.innerHTML = incidents.map(incident => {
        let actions = "";

        if (incident.status === "open") {
            actions = `
                <button class="btn btn-sm btn-outline-warning"
                    data-action="acknowledge"
                    data-id="${incident.id}">
                    <i class="bi bi-check2"></i> Acknowledge
                </button>
            `;
        } else if (incident.status === "in_progress") {
            actions = `
                <button class="btn btn-sm btn-outline-success"
                    data-action="resolve"
                    data-id="${incident.id}">
                    <i class="bi bi-check-circle"></i> Resolve
                </button>
            `;
        } else {
            actions = `<span class="text-secondary small">Completed</span>`;
        }

        return `
            <tr>
                <td class="ticket-number">${escapeHTML(incident.ticket_number || "-")}</td>
                <td>${escapeHTML(incident.title || "-")}</td>
                <td>${escapeHTML(incident.category || "-")}</td>
                <td>${priorityBadge(incident.priority)}</td>
                <td>${statusBadge(incident.status)}</td>
                <td>${formatDate(incident.created_at)}</td>
                <td>
                    <div class="d-flex gap-2 flex-wrap">
                        <button class="btn btn-sm btn-outline-info"
                            data-action="details"
                            data-id="${incident.id}">
                            <i class="bi bi-eye"></i> Details
                        </button>
                        ${actions}
                    </div>
                </td>
            </tr>
        `;
    }).join("");
}        

document.addEventListener("DOMContentLoaded", () => {
    loadDashboard();

    // Refresh data automatically every 30 seconds.
    setInterval(loadDashboard, 30000);
});

document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("createIncidentForm");

    if (!form) return;

    form.addEventListener("submit", async (event) => {
        event.preventDefault();

        const submitButton = document.getElementById("submitIncidentBtn");
        const message = document.getElementById("createIncidentMessage");

        const formData = new FormData(form);

        const payload = {
            title: formData.get("title").trim(),
            category: formData.get("category"),
            priority: formData.get("priority"),
            description: formData.get("description").trim(),
            reported_by: formData.get("reported_by").trim(),
            assigned_to: formData.get("assigned_to").trim()
        };

        submitButton.disabled = true;
        submitButton.textContent = "Creating...";
        message.textContent = "";

        try {
            const response = await fetch("/api/incidents", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(payload)
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.error || "Failed to create incident");
            }

            message.className = "small mt-2 text-success";
            message.textContent = "Incident created successfully!";

            form.reset();

            await loadDashboard();

            setTimeout(() => {
                const modalElement = document.getElementById("createIncidentModal");
                const modal = bootstrap.Modal.getInstance(modalElement);

                if (modal) modal.hide();

                message.textContent = "";
            }, 900);

        } catch (error) {
            message.className = "small mt-2 text-danger";
            message.textContent = error.message;

        } finally {
            submitButton.disabled = false;
            submitButton.innerHTML =
                '<i class="bi bi-plus-lg"></i> Create Ticket';
        }
    });
});
document.getElementById("incidentTable").addEventListener("click", async function (event) {
    const button = event.target.closest("button[data-action]");

    if (!button) return;

    const action = button.dataset.action;
    const id = button.dataset.id;

    if (action === "details") {
        openIncidentDetails(id);
        return;
    }

    if (action === "acknowledge") {
        if (!confirm("Acknowledge this incident?")) return;
    }

    if (action === "resolve") {
        if (!confirm("Resolve this incident?")) return;
    }

    button.disabled = true;

    try {
        let response;

        if (action === "acknowledge") {
            response = await fetch(`/api/incidents/${id}/acknowledge`, {
                method: "POST"
            });
        } else if (action === "resolve") {
            response = await fetch(`/api/incidents/${id}`, {
                method: "PATCH",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    status: "resolved"
                })
            });
        }

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Action failed");
        }

        alert("Incident updated successfully!");
        await loadDashboard();

    } catch (error) {
        alert("Error: " + error.message);
        button.disabled = false;
    }
});
