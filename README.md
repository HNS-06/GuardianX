# GuardianX

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue)](https://www.python.org/downloads/)
[![Version 2.0](https://img.shields.io/badge/Version-2.0.0-blue)](https://github.com/HNS-06/GuardianX)

Device Recovery & Digital Investigation Platform

**Locate. Secure. Recover.**

GuardianX is a terminal-based device recovery and digital investigation platform. Instead of tracking a person, the system tracks registered devices after the owner has opted in. It provides a comprehensive CLI interface inspired by Claude Code's dark terminal aesthetic, with real-time system telemetry, ML-powered anomaly detection, and professional-grade forensic capabilities.

## Features

### Core Modules
- **Device Registration** — Register phones, laptops, tablets, Raspberry Pi, and IoT devices with unique Device IDs, recovery tokens, and API keys
- **Recovery Dashboard** — Real-time fleet overview with device status, battery trends, connectivity history, and last-known locations
- **Remote Security** — Lock, unlock, wipe, encrypt, rotate credentials, display recovery messages, and sign out all services remotely
- **Network Intelligence** — Real public IP, ISP, city, Wi-Fi history, and network change analysis via IP geolocation APIs
- **Evidence Timeline** — Tamper-evident chain-of-custody history with SHA-256 hash verification
- **AI Recovery Assistant** — Natural language queries about device status, location, network, and battery

### Professional Features
- **PostgreSQL Backend** — Full async database layer with migrations for devices, timeline events, alerts, and audit logs
- **WebSocket Live Updates** — Real-time bidirectional communication for live telemetry streaming
- **PDF Report Generator** — Incident reports, fleet reports, and recovery reports with chain of custody
- **ML Anomaly Detection** — Z-score based detection for location, battery, movement, and network anomalies
- **Theft Behavior Analytics** — Speed analysis, location jumps, offline anomalies, and unusual time patterns
- **Geofencing Engine** — Polygon-based geofences with ray-casting point-in-polygon detection and violation alerts
- **Fleet Management** — Device groups, tags, bulk operations, and fleet health dashboard
- **Immutable Audit Log** — Hash-chain verified audit trail with tamper detection
- **Notification Gateway** — Email, SMS, Push, and Webhook channels with history tracking
- **Scheduled Jobs** — Background task scheduling with start/stop/monitor
- **OpenAPI/Swagger Docs** — Auto-generated API specification with endpoint documentation
- **CLI Enhancements** — Persistent command history, tab completion, playbook engine, and theme manager

### Security
- **End-to-End Encryption** — Fernet symmetric encryption for all sensitive data at rest
- **RBAC** — Role-based access control (Owner, Admin, Analyst, Viewer) with permission matrix
- **Hash-Chain Integrity** — SHA-256 hash chains for evidence and audit log tamper detection
- **Credential Rotation** — Automated recovery token and API key rotation
- **Device Ownership Verification** — Token-based device ownership verification

## Quick Start

### Prerequisites
- Python 3.11+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/HNS-06/GuardianX.git
cd GuardianX

# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

### Docker Deployment

```bash
# Build and start all services (PostgreSQL, Redis, GuardianX)
docker-compose up -d

# View logs
docker-compose logs -f guardianx

# Stop everything
docker-compose down
```

## Usage

After launching, you'll see the GuardianX main menu with 15 options:

```
  1.  Device Registration
  2.  Recovery Dashboard
  3.  Remote Security
  4.  Network Intelligence
  5.  Evidence Timeline
  6.  AI Recovery Assistant
  7.  Fleet Management
  8.  Geofencing
  9.  Anomaly Detection
  10. Audit Log
  11. Notifications
  12. Scheduled Jobs
  13. PDF Reports
  14. Playbooks
  15. Settings
  0.  Exit
```

The application comes pre-loaded with 5 demo devices for immediate exploration:
- iPhone 15 Pro
- MacBook Pro 14
- iPad Air
- Raspberry Pi 4
- Samsung Galaxy S24

## Project Structure

```
GuardianX/
├── main.py                          # Root entry point
├── requirements.txt                 # Python dependencies
├── Dockerfile                       # Container build
├── docker-compose.yml              # Multi-service deployment
├── README.md                        # This file
├── .gitignore                       # Git ignore rules
└── guardianx/
    ├── __init__.py                  # Package init
    ├── main.py                      # Module entry point
    ├── cli.py                       # Main CLI with menu system
    ├── theme.py                     # Terminal theming (Claude Code style)
    ├── config.py                    # Configuration management
    ├── models.py                    # Data models
    ├── registry.py                  # Device registry & persistence
    ├── agent.py                     # Real system telemetry collection
    ├── dashboard.py                 # Recovery dashboard & fleet overview
    ├── security.py                  # Remote lock/wipe/encrypt/notify
    ├── network.py                   # Network intelligence & geolocation
    ├── timeline.py                  # Tamper-evident evidence timeline
    ├── assistant.py                 # AI recovery assistant
    ├── crypto.py                    # Encryption, keys, hash chains
    ├── rbac.py                      # Role-based access control
    ├── api.py                       # REST API server
    └── modules/
        ├── postgres/                # PostgreSQL backend
        │   ├── client.py
        │   ├── models.py
        │   └── migrations.py
        ├── websocket/               # WebSocket live updates
        │   ├── server.py
        │   └── manager.py
        ├── pdf/                     # PDF report generation
        │   └── generator.py
        ├── ml/                      # ML anomaly detection
        │   ├── anomaly_detector.py
        │   └── theft_analytics.py
        ├── geofence/                # Geofencing engine
        │   ├── engine.py
        │   └── polygon.py
        ├── fleet/                   # Fleet management
        │   ├── manager.py
        │   └── models.py
        ├── audit/                   # Immutable audit log
        │   ├── logger.py
        │   └── models.py
        ├── notify/                  # Notification gateway
        │   ├── gateway.py
        │   └── channels.py
        ├── scheduler/               # Scheduled jobs
        │   ├── engine.py
        │   └── job.py
        ├── openapi/                 # API documentation
        │   └── docs.py
        └── cli_enhanced/            # CLI enhancements
            ├── history.py
            ├── completer.py
            ├── playbook.py
            └── themes.py
```

## Real-Time Data Collection

GuardianX collects real system data instead of simulated values:

| Data Point | Source |
|---|---|
| Wi-Fi SSID/BSSID | `netsh wlan show interfaces` (Windows) |
| Wi-Fi Signal % | `netsh wlan show interfaces` |
| Public IP | `api.ipify.org` |
| ISP / City / Country | `ipapi.co` geolocation API |
| Battery % | `powercfg /batteryreport` (Windows) |
| CPU / Memory / Disk % | `psutil` |
| CPU Cores / Frequency | `psutil` |
| OS Version | `platform` module |
| Hostname | `socket.gethostname()` |

## Demo Credentials

| Username | Role | MFA |
|----------|------|-----|
| admin | Owner | Yes |
| analyst | Analyst | Yes |
| viewer | Viewer | No |

## API

GuardianX includes a REST API server running on port 8443:

- `GET /api/v1/devices` — List all devices
- `POST /api/v1/devices` — Register a new device
- `GET /api/v1/devices/{id}` — Get device details
- `POST /api/v1/devices/{id}/lock` — Lock a device
- `POST /api/v1/devices/{id}/unlock` — Unlock a device
- `GET /api/v1/stats` — Fleet statistics
- `GET /api/v1/health` — Health check

OpenAPI specification available at `/api/v1/openapi.json`.

## License

MIT

## Author

GuardianX Security Lab — HNS-06