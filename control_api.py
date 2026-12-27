import json
import secrets
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from config import CONTROL_API_HOST, CONTROL_API_KEY, CONTROL_API_PORT
from logger import logger


class ControlAPI:
    def __init__(self, security_systems):
        self.security_systems = security_systems
        api = self

        class Handler(BaseHTTPRequestHandler):
            def _respond(self, status, payload):
                body = json.dumps(payload).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                if self.path == "/health":
                    self._respond(200, {"ok": True, "service": "cctv-control-api"})
                    return

                if self.path == "/state":
                    self._respond(200, {
                        "ok": True,
                        "cameras": {
                            key: {"armed": system.is_armed()}
                            for key, system in api.security_systems.items()
                        },
                    })
                    return

                self._respond(404, {"ok": False, "error": "not_found"})

            def do_POST(self):
                if self.path != "/control":
                    self._respond(404, {"ok": False, "error": "not_found"})
                    return

                supplied_key = self.headers.get("X-API-Key", "")
                if not secrets.compare_digest(supplied_key, CONTROL_API_KEY):
                    self._respond(401, {"ok": False, "error": "unauthorized"})
                    return

                try:
                    length = int(self.headers.get("Content-Length", "0"))
                    if length <= 0 or length > 4096:
                        raise ValueError("Invalid request size")
                    payload = json.loads(self.rfile.read(length))
                    action = payload.get("action")
                    target = payload.get("camera")

                    if action not in ("arm", "disarm"):
                        raise ValueError("action must be arm or disarm")

                    if target == "all":
                        targets = list(api.security_systems.keys())
                    elif target in api.security_systems:
                        targets = [target]
                    else:
                        raise ValueError("Unknown camera")

                    for key in targets:
                        if action == "arm":
                            api.security_systems[key].arm()
                        else:
                            api.security_systems[key].disarm()

                    state = {
                        key: api.security_systems[key].is_armed()
                        for key in targets
                    }
                    logger.info(f"Control API: {action} {', '.join(targets)}")
                    self._respond(200, {
                        "ok": True,
                        "action": action,
                        "cameras": state,
                    })

                except (ValueError, TypeError, json.JSONDecodeError) as exc:
                    self._respond(400, {"ok": False, "error": str(exc)})

            def log_message(self, fmt, *args):
                # Use the project logger instead of the HTTP server's stderr output.
                logger.info("Control API: " + (fmt % args))

        self.server = ThreadingHTTPServer(
            (CONTROL_API_HOST, CONTROL_API_PORT),
            Handler,
        )
        self.thread = threading.Thread(
            target=self.server.serve_forever,
            name="cctv-control-api",
            daemon=True,
        )

    def start(self):
        self.thread.start()
        logger.info(
            f"Control API listening on {CONTROL_API_HOST}:{CONTROL_API_PORT}"
        )

    def stop(self):
        self.server.shutdown()
        self.server.server_close()
