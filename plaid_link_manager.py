"""Manages the Plaid Link browser-based flow for the desktop app."""
import json
import os
import queue
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Dict, List, Optional

from plaid_client import (
    PlaidClient,
    PlaidCountryCode,
    PlaidEnvironment,
    PlaidProduct,
)

DEFAULT_LINK_TIMEOUT_SECONDS = 300


def _resolve_environment(env_name: Optional[str]) -> PlaidEnvironment:
    """Resolve PlaidEnvironment from an environment variable string."""
    if not env_name:
        return PlaidEnvironment.SANDBOX
    normalized = env_name.strip().upper()
    if normalized in PlaidEnvironment.__members__:
        return PlaidEnvironment[normalized]
    return PlaidEnvironment.SANDBOX


def _build_link_html(link_token: str) -> bytes:
    """Build the local HTML page that opens Plaid Link in the browser."""
    safe_token = json.dumps(link_token)
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Connect Bank Account - Budget App</title>
  <style>
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: #f4f6f9;
      color: #2d3748;
      display: flex;
      align-items: center;
      justify-content: center;
      min-height: 100vh;
      margin: 0;
    }}
    .card {{
      background: #ffffff;
      border-radius: 12px;
      padding: 32px 40px;
      max-width: 440px;
      text-align: center;
      box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
    }}
    h1 {{ font-size: 20px; margin: 0 0 12px; }}
    p {{ font-size: 14px; color: #718096; line-height: 1.5; margin: 0 0 20px; }}
    button {{
      background: #1565c0;
      color: #ffffff;
      border: none;
      border-radius: 8px;
      padding: 12px 24px;
      font-size: 14px;
      cursor: pointer;
    }}
    button:hover {{ background: #1e78dc; }}
    .success {{ color: #228b22; font-weight: 600; }}
    .error {{ color: #c53030; font-weight: 600; }}
  </style>
  <script src="https://cdn.plaid.com/link/v2/stable/link-initialize.js"></script>
</head>
<body>
  <div class="card">
    <h1 id="title">Connecting Bank Account</h1>
    <p id="message">Opening Plaid Link. If it does not appear automatically, click the button below.</p>
    <button id="open-btn" type="button">Open Plaid Link</button>
  </div>

  <script>
    const linkToken = {safe_token};
    const titleEl = document.getElementById("title");
    const msgEl = document.getElementById("message");
    const btnEl = document.getElementById("open-btn");

    function showState(title, message, cls) {{
      titleEl.textContent = title;
      msgEl.textContent = message;
      msgEl.className = cls || "";
      if (cls === "success" || cls === "error") {{
        btnEl.style.display = "none";
      }}
    }}

    const handler = Plaid.create({{
      token: linkToken,
      onSuccess: async function(public_token, metadata) {{
        showState("Finalizing Connection...", "Exchanging token with Budget App.", "");
        try {{
          const resp = await fetch("/callback", {{
            method: "POST",
            headers: {{ "Content-Type": "application/json" }},
            body: JSON.stringify({{ public_token, metadata }})
          }});
          if (!resp.ok) {{
            throw new Error("Local app callback failed");
          }}
          showState(
            "Account Connected",
            "You can close this browser tab and return to Budget App.",
            "success"
          );
        }} catch (err) {{
          showState(
            "Connection Error",
            "Could not send token back to Budget App: " + err.message,
            "error"
          );
        }}
      }},
      onExit: async function(err, metadata) {{
        try {{
          await fetch("/exit", {{
            method: "POST",
            headers: {{ "Content-Type": "application/json" }},
            body: JSON.stringify({{ error: err, metadata }})
          }});
        }} catch (_) {{}}
        if (err) {{
          showState(
            "Link Closed With Error",
            err.display_message || err.error_message || "You can close this tab and try again.",
            "error"
          );
        }} else {{
          showState(
            "Connection Cancelled",
            "You can close this browser tab and return to Budget App.",
            ""
          );
        }}
      }}
    }});

    btnEl.addEventListener("click", function() {{
      handler.open();
    }});

    window.addEventListener("load", function() {{
      handler.open();
    }});
  </script>
</body>
</html>
"""
    return page.encode("utf-8")


class PlaidLinkManager:
    """Runs Plaid Link in a background thread and reports events via a queue."""

    def __init__(
        self,
        client_id: Optional[str] = None,
        secret: Optional[str] = None,
        environment: Optional[PlaidEnvironment] = None,
        user_id: str = "budget_app_local_user",
        products: Optional[List[PlaidProduct]] = None,
        country_codes: Optional[List[PlaidCountryCode]] = None,
    ):
        self.client_id = client_id or os.environ.get("PLAID_CLIENT_ID")
        # Support both standard PLAID_SECRET and existing PLAID_CODE env var
        self.secret = (
            secret
            or os.environ.get("PLAID_SECRET")
            or os.environ.get("PLAID_CODE")
        )
        self.environment = environment or _resolve_environment(
            os.environ.get("PLAID_ENV")
        )
        self.user_id = user_id
        self.products = products or [PlaidProduct.TRANSACTIONS]
        self.country_codes = country_codes or [PlaidCountryCode.US]

        self.events: "queue.Queue[Dict]" = queue.Queue()
        self._thread: Optional[threading.Thread] = None
        self._active = False
        self._lock = threading.Lock()

    @property
    def is_active(self) -> bool:
        with self._lock:
            return self._active

    def _set_active(self, value: bool) -> None:
        with self._lock:
            self._active = value

    def start_link_flow(self) -> bool:
        if self.is_active:
            return False
        self._set_active(True)
        self._thread = threading.Thread(target=self._run_link_flow, daemon=True)
        self._thread.start()
        return True

    def poll_events(self) -> List[Dict]:
        collected: List[Dict] = []
        while True:
            try:
                collected.append(self.events.get_nowait())
            except queue.Empty:
                break
        return collected

    def _emit(self, event_type: str, **payload) -> None:
        event = {"type": event_type}
        event.update(payload)
        self.events.put(event)

    def _run_link_flow(self) -> None:
        server: Optional[HTTPServer] = None
        try:
            if not self.client_id or not self.secret:
                self._emit(
                    "error",
                    message=(
                        "Missing Plaid credentials. Set PLAID_CLIENT_ID and "
                        "PLAID_CODE (or PLAID_SECRET)."
                    ),
                )
                return

            client = PlaidClient(
                client_id=self.client_id,
                secret=self.secret,
                environment=self.environment,
            )

            self._emit("status", message="Creating Plaid Link token...")
            link_response = client.create_link_token(
                user_id=self.user_id,
                products=self.products,
                country_codes=self.country_codes,
            )
            link_token = link_response.get("link_token")
            if not link_token:
                self._emit("error", message="Plaid did not return a link token.")
                return

            result_holder: Dict = {}
            done_event = threading.Event()
            page_bytes = _build_link_html(link_token)

            class LinkCallbackHandler(BaseHTTPRequestHandler):
                def log_message(self, format, *args):
                    pass

                def _send_json(self, status_code: int, body: Dict):
                    raw = json.dumps(body).encode("utf-8")
                    self.send_response(status_code)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(raw)))
                    self.end_headers()
                    self.wfile.write(raw)

                def _read_json(self) -> Dict:
                    content_length = int(self.headers.get("Content-Length", "0"))
                    if content_length <= 0:
                        return {}
                    raw = self.rfile.read(content_length)
                    return json.loads(raw.decode("utf-8"))

                def do_GET(self):
                    if self.path.split("?", 1)[0] == "/":
                        self.send_response(200)
                        self.send_header("Content-Type", "text/html; charset=utf-8")
                        self.send_header("Content-Length", str(len(page_bytes)))
                        self.end_headers()
                        self.wfile.write(page_bytes)
                    else:
                        self.send_response(404)
                        self.end_headers()

                def do_POST(self):
                    route = self.path.split("?", 1)[0]
                    try:
                        data = self._read_json()
                    except Exception:
                        self._send_json(400, {"ok": False, "error": "Invalid JSON"})
                        return

                    if route == "/callback":
                        result_holder["status"] = "success"
                        result_holder["public_token"] = data.get("public_token")
                        result_holder["metadata"] = data.get("metadata") or {}
                        self._send_json(200, {"ok": True})
                        done_event.set()
                    elif route == "/exit":
                        result_holder["status"] = "exit"
                        result_holder["error"] = data.get("error")
                        result_holder["metadata"] = data.get("metadata") or {}
                        self._send_json(200, {"ok": True})
                        done_event.set()
                    else:
                        self.send_response(404)
                        self.end_headers()

            server = HTTPServer(("127.0.0.1", 0), LinkCallbackHandler)
            port = server.server_address[1]
            url = f"http://127.0.0.1:{port}/"

            server_thread = threading.Thread(target=server.serve_forever, daemon=True)
            server_thread.start()

            self._emit("status", message="Opened Plaid Link in your browser. Complete login there...")
            if not webbrowser.open(url):
                self._emit("status", message=f"Open this URL in your browser to link: {url}")

            if not done_event.wait(timeout=DEFAULT_LINK_TIMEOUT_SECONDS):
                self._emit("error", message="Plaid Link timed out. Click Connect New Account to try again.")
                return

            if result_holder.get("status") == "exit":
                err = result_holder.get("error")
                if err:
                    msg = (
                        err.get("display_message")
                        or err.get("error_message")
                        or "Plaid Link exited with an error."
                    )
                    self._emit("error", message=msg)
                else:
                    self._emit("status", message="Account connection cancelled.")
                return

            public_token = result_holder.get("public_token")
            metadata = result_holder.get("metadata") or {}
            if not public_token:
                self._emit("error", message="No public token received from Plaid Link.")
                return

            self._emit("status", message="Exchanging token and fetching accounts...")
            token_response = client.exchange_public_token(public_token)
            access_token = token_response.get("access_token")
            item_id = token_response.get("item_id")

            institution_name = (metadata.get("institution") or {}).get("name", "Connected Bank")
            accounts_to_add: List[Dict] = []

            if access_token:
                try:
                    accounts_resp = client.get_accounts(access_token)
                    for acct in accounts_resp.get("accounts", []):
                        accounts_to_add.append({
                            "account_id": acct.get("account_id"),
                            "item_id": item_id,
                            "institution": institution_name,
                            "name": acct.get("name") or acct.get("official_name") or "Account",
                            "mask": acct.get("mask") or "****",
                            "type": acct.get("type"),
                            "subtype": acct.get("subtype"),
                        })
                except Exception:
                    for acct in metadata.get("accounts", []):
                        accounts_to_add.append({
                            "account_id": acct.get("id"),
                            "item_id": item_id,
                            "institution": institution_name,
                            "name": acct.get("name") or "Account",
                            "mask": acct.get("mask") or "****",
                            "type": acct.get("type"),
                            "subtype": acct.get("subtype"),
                        })

            if not accounts_to_add:
                accounts_to_add.append({
                    "account_id": None,
                    "item_id": item_id,
                    "institution": institution_name,
                    "name": "Linked Account",
                    "mask": "****",
                })

            self._emit(
                "success",
                accounts=accounts_to_add,
                access_token=access_token,
                item_id=item_id,
                institution=institution_name,
                message=f"Connected {len(accounts_to_add)} account(s) from {institution_name}.",
            )
        except Exception as e:
            self._emit("error", message=f"Plaid error: {e}")
        finally:
            if server is not None:
                try:
                    server.shutdown()
                    server.server_close()
                except Exception:
                    pass
            self._set_active(False)