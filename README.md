# SUBAGZAH NOC Incident & SLA

A Network Operations Center (NOC) Incident Management and Service Level Agreement (SLA) Monitoring System built with Python, Flask, SQLAlchemy, and JavaScript.

## Dashboard Preview

### Network Operations Dashboard

![Dashboard Overview](screenshots/dashboard-overview.png)

### Incident Details

![Incident Details](screenshots/incident-detail.png)

### Incident Activity Timeline

![Incident Activity Timeline](screenshots/incident-timeline.png)

## Features

- Incident creation, updating, and deletion.
- Incident acknowledgment and status management.
- Priority-based SLA response and resolution deadlines.
- SLA breach detection and analytics.
- Incident activity timeline.
- MTTA and MTTR monitoring.
- Dark-themed NOC dashboard.

## Technology Stack

- Python
- Flask
- Flask-SQLAlchemy
- SQLite
- HTML5, CSS3, JavaScript
- Bootstrap 5
- Pytest

## SLA Policy

| Priority | Response | Resolution |
|---|---:|---:|
| Critical | 15 minutes | 4 hours |
| High | 30 minutes | 8 hours |
| Medium | 2 hours | 24 hours |
| Low | 4 hours | 72 hours |

## Installation

Clone the repository:

```bash
git clone https://github.com/hersansubagja25/subagzah-noc-incident-sla.git
cd subagzah-noc-incident-sla
