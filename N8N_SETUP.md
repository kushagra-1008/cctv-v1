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
- The CCTV Telegram bot is separate from the personal-assistant bot.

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

For `photo`, send a Telegram photo using binary property `image` and a caption containing camera name and timestamp. For `text`, send a Telegram text message. Do not wait for the Telegram send operation before responding to the incoming webhook; let the workflow handle the send asynchronously.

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

The API key authenticates n8n to the local Python service. It is not a Telegram-user authorization check; group members can use the Telegram controls as requested.

## Telegram workflows

Use the dedicated CCTV bot credential.

1. **CCTV Controls**: one Telegram Trigger workflow listening for callback queries from the inline keyboard. Button callback data should use values such as `arm:all`, `disarm:all`, `arm:living`, and `disarm:living`. Call the Python API, then update the control-panel message using the returned state. Answer the callback query so Telegram stops showing its loading indicator.
2. **CCTV Alerts**: the Webhook workflow described above. Send photo+caption for photo events and text for text events.
3. Keep the Telegram Trigger in only one active workflow for this bot token; route all control-panel callbacks through that workflow.

## Current behaviour implemented in Python

- Each camera has an independent alert scheduler and event-sender worker.
- First positive person detection sends a photo event immediately.
- Every 5 seconds, the notification alternates: text, photo, text, photo.
- YOLO samples at 0.5 FPS while idle and 2 FPS during an active presence cycle.
- A presence cycle resets after 30 seconds without a positive detection.
- Python does not poll Telegram and does not send Telegram messages directly.
- On process restart, cameras start disarmed. This is the safe default until persistent arm-state behaviour is explicitly selected.

## Local setup

Copy `.env.example` to `.env` locally and fill in the DVR credentials, local n8n webhook URL, and a random API key of at least 24 characters. Never commit `.env`.
