# n8n integration contract

This branch moves Telegram transport out of Python. Python remains responsible for cameras, YOLO, presence state, alert cadence, and the actual armed/disarmed state.

## Network layout

- Python runs on the Windows host.
- n8n runs in Docker with port 5678 published to the host.
- Python sends detection events to n8n through the local URL:
  `http://127.0.0.1:5678/webhook/cctv-detection`
- n8n calls the Python control API at:
  `http://host.docker.internal:8765`
- Telegram reaches n8n through the public HTTPS tunnel configured for the n8n Telegram Trigger.
- Use a dedicated Telegram bot for CCTV; do not share the same bot token across multiple active Telegram Trigger workflows.

## Python -> n8n detection event

Create an n8n Webhook node:

- Method: POST
- Path: `cctv-detection`
- Response: respond immediately after accepting the event
- Expected form field: `event` (JSON string)
- Optional binary field: `image` (JPEG; present for photo notifications)

Example event fields:

- `event_id`: unique event identifier
- `event_type`: `person_detected`
- `camera_key`: `living`, `staircase`, or `main`
- `camera_name`: human-readable camera name
- `detected_at`: UTC ISO-8601 timestamp
- `notification_type`: `photo` or `text`
- `objects`: detected object labels

For `photo`, send a Telegram photo using binary property `image` and a caption containing camera name and timestamp. For `text`, send a Telegram text message. Respond to the incoming webhook immediately; let the workflow handle the Telegram send asynchronously.

## n8n -> Python controls

Use an HTTP Request node with these settings:

- Base URL: `http://host.docker.internal:8765`
- Header: `X-API-Key: <the same CONTROL_API_KEY from the local .env>`
- Content type: JSON

### Read state

- Method: GET
- URL: `http://host.docker.internal:8765/state`

### Change state

- Method: POST
- URL: `http://host.docker.internal:8765/control`
- Body examples:

```json
{"action":"arm","camera":"all"}
```

```json
{"action":"disarm","camera":"living"}
```

Valid camera values: `living`, `staircase`, `main`, `all`.

The API key authenticates n8n to the local Python service. It is not a Telegram-user authorization check; enforce allowed Telegram users/chats in the workflow if the bot is accessible to a group.

## Telegram workflows

Use the dedicated CCTV bot credential.

1. **CCTV Controls**: one Telegram Trigger workflow listening for messages and callback queries from the inline keyboard. Button callback data can use values such as `arm:all`, `disarm:all`, `arm:living`, and `disarm:living`. Call the Python API, update the control-panel message using the returned state, and answer the callback query.
2. **CCTV Alerts**: the Webhook workflow described above. Send photo+caption for photo events and text for text events.
3. Keep the Telegram Trigger for this bot token in only one active workflow. Telegram supports one webhook URL per bot token; multiple active triggers compete for that single webhook.
4. For production testing, publish the workflow and send a real Telegram message. Do not start a test listener while the production trigger is active.

## Public webhook / reverse proxy

Telegram requires a publicly reachable HTTPS webhook URL. When n8n is behind ngrok or another reverse proxy, configure the public webhook URL and proxy hop count in the n8n container environment. For a single proxy, the typical setting is:

```yaml
environment:
  - N8N_WEBHOOK_URL=https://your-public-n8n-domain.example/
  - N8N_PROXY_HOPS=1
```

Keep the public tunnel pointed at n8n's editor/webhook port (5678). The Python event sender should still use the local URL above; it does not need to make a round trip through the public tunnel.

## Current behaviour implemented in Python

- Each camera has an independent alert scheduler and event-sender worker.
- First positive person detection sends a photo event immediately.
- Every 5 seconds, the notification alternates: text, photo, text, photo.
- YOLO samples at 0.5 FPS while idle and 2 FPS during an active presence cycle.
- A presence cycle resets after 30 seconds without a positive detection.
- Python does not poll Telegram and does not send Telegram messages directly.
- On process restart, cameras start disarmed. This is the safe default until persistent arm-state behaviour is explicitly selected.

## Local setup

Copy `.env.example` to `.env` and fill in the DVR credentials, local n8n webhook URL, and a random API key of at least 24 characters. Never commit `.env`.
