# Home CCTV — YOLO Person Detection + Telegram Controls

A local-first home CCTV monitoring system for Hikvision DVR cameras. Python handles camera polling, person detection, presence tracking and the local control API. [n8n](https://n8n.io/) handles Telegram alerts and the interactive control panel.

> **Status:** Personal project. The current setup is designed for a Windows host running Python and Docker Desktop, with n8n exposed through an HTTPS tunnel for Telegram webhooks.

## Features

- Monitor multiple Hikvision DVR channels through the ISAPI snapshot endpoint.
- Detect people with Ultralytics YOLO (CPU or CUDA when available).
- Run independent presence and alert state for each camera.
- Reduce inference load with adaptive sampling: lower FPS while idle and higher FPS during a presence cycle.
- Send detection events and optional JPEG snapshots to n8n.
- Control camera arming state and request snapshots through a local HTTP API.
- Use a dedicated Telegram bot for arm/disarm, status and snapshot actions.
- Keep Telegram transport and notification workflows in n8n rather than inside the Python application.

## Architecture

```mermaid
flowchart LR
    DVR[Hikvision DVR] -->|ISAPI snapshots| PY[Python + OpenCV + YOLO]
    PY -->|Detection event + optional JPEG| N8N[n8n in Docker]
    TG[Telegram] <-->|Bot API / HTTPS webhook| N8N
    N8N -->|Local HTTP control API| PY
```

- **Python host:** reads camera frames, runs YOLO, maintains per-camera state and exposes the control API on port `8765`.
- **n8n:** receives detection events on port `5678`, sends Telegram notifications and handles Telegram control callbacks.
- **Docker networking:** n8n reaches the Windows host API at `http://host.docker.internal:8765`.
- **Telegram ingress:** Telegram needs a publicly reachable HTTPS webhook URL. A tunnel such as ngrok can expose the n8n port. The Python event sender should continue using the local webhook URL.

## Repository layout

| Path | Purpose |
| --- | --- |
| `main.py` | Application entry point and camera/detection loop |
| `camera.py` | Hikvision ISAPI snapshot client |
| `detector.py` | YOLO person detection and frame annotation |
| `security_system.py` | Per-camera armed state, presence timeout and alert cadence |
| `n8n_bridge.py` | Background event queue and Python-to-n8n delivery |
| `control_api.py` | Local HTTP API used by n8n |
| `config.py` | Environment configuration and camera settings |
| `N8N_SETUP.md` | n8n workflow integration contract |
| `tests/` | Unit tests |

## Requirements

- Windows 10/11 (the documented deployment target)
- Python 3.12
- [uv](https://docs.astral.sh/uv/) for dependency and environment management
- Hikvision DVR reachable on the local network, with a user allowed to read camera snapshots
- Docker Desktop + Docker Compose plugin
- n8n 3.x (the tested deployment currently uses 3.7.6)
- A Telegram bot created with BotFather
- ngrok or another HTTPS tunnel for Telegram webhook ingress

The YOLO model file currently lives at `models/yolo11n.pt`. Keep it in place when cloning this branch; the application loads the path configured in `config.py`.

## Quick start (Windows)

### 1. Clone and install

```powershell
git clone -b repo-polish https://github.com/kushagra-1008/cctv-v1.git
cd cctv-v1
uv sync
```

### 2. Configure environment

```powershell
Copy-Item .env.example .env
notepad .env
```

Set the DVR username/password and IP, local n8n webhook URL, and a strong random control API key. Do not commit `.env`.

Example values (replace them with your own):

```dotenv
USERNAME=your_dvr_username
PASSWORD=your_dvr_password
IP=192.168.1.6
N8N_WEBHOOK_URL=http://127.0.0.1:5678/webhook/cctv-detection
CONTROL_API_KEY=replace_with_a_long_random_secret
CONTROL_API_PORT=8765
```

### 3. Configure n8n

Follow [N8N_SETUP.md](N8N_SETUP.md) for the webhook contract, control API requests and Telegram workflow requirements.

At minimum:
- Publish a POST webhook at `/webhook/cctv-detection`.
- Configure the Telegram alerts workflow.
- Configure one Telegram Trigger workflow for the dedicated CCTV bot.
- Set the Python control API base URL in Docker to `http://host.docker.internal:8765`.
- Add the same `CONTROL_API_KEY` to the n8n HTTP Request nodes using the `X-API-Key` header.

For Telegram's production webhook, configure n8n's public webhook URL and reverse-proxy settings for your tunnel. Do not expose the Python control API directly to the public internet.

### 4. Start the application

Start Docker Desktop and n8n first, then run:

```powershell
uv run python main.py
```

The cameras start **disarmed** after each application restart. Use the Telegram control panel to arm the cameras when ready.

## Control API

The API listens on `0.0.0.0:8765` by default so Docker can reach the Windows host. Restrict access with the host firewall to trusted local networks.

| Method | Endpoint | Authentication | Purpose |
| --- | --- | --- | --- |
| GET | `/health` | None | Liveness check |
| GET | `/state` | None | Read camera armed state |
| POST | `/control` | `X-API-Key` | Arm/disarm a camera |
| GET | `/snapshot/{camera}` | `X-API-Key` | Get a recent JPEG snapshot |

Valid camera keys: `living`, `staircase`, `main`, and `all` for control actions.

Example control request:

```powershell
$headers = @{ "X-API-Key" = $env:CONTROL_API_KEY }
$body = @{ action = "arm"; camera = "all" } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://localhost:8765/control -Headers $headers -ContentType "application/json" -Body $body
```

## Tests

Run the unit tests with:

```powershell
uv run python -m unittest discover -s tests -v
```

The tests cover alert cadence, photo/text alternation, presence expiry and disarming. They do not require a live DVR or Telegram connection.

## Security notes

- Never commit `.env`, DVR credentials, Telegram bot tokens, n8n credentials, API keys, tunnel auth tokens or exported workflow files containing credentials.
- Rotate any credential that has ever been committed or shared publicly.
- Use a dedicated, least-privilege DVR account where possible.
- Keep the Python control API on a trusted LAN. Its `/health` and `/state` routes are unauthenticated; do not port-forward the API.
- Protect the n8n editor with its owner account and keep the Telegram bot restricted to intended users/chats in the workflow.
- HTTPS tunnel access to n8n does not make the Python API safe to expose publicly.
- Review Ultralytics licensing and model terms before redistributing or using this project commercially.

## Current limitations

- Camera channel IDs and the Main Gate ROI are configured in `config.py`.
- Camera polling uses the Hikvision ISAPI snapshot endpoint; this is not a continuous RTSP stream.
- Alert delivery depends on the local n8n instance being available.
- The application is intended for a trusted home network and is not a certified alarm/security product.

## Contributing

Issues and pull requests are welcome. Please avoid committing credentials, private camera images, logs or local environment files. For code changes, include or update unit tests where practical.
