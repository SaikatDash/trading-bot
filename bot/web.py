"""Lightweight browser UI for the trading bot."""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import argparse
import json
import mimetypes
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse

from .client import BinanceCredentials, BinanceFuturesClient, TESTNET_BASE_URL
from .exceptions import BinanceAPIError, ConfigurationError, ValidationError
from .logging_config import LOG_FILE, setup_logging
from .orders import OrderService, build_order_payload, compact_order_response, dry_run_response


PROJECT_ROOT = Path(__file__).resolve().parents[1]
WEB_ROOT = PROJECT_ROOT / "web"


class TradingBotWebHandler(BaseHTTPRequestHandler):
    logger = setup_logging()

    def do_GET(self) -> None:
        request_path = urlparse(self.path).path
        if request_path in {"/", "/index.html"}:
            self._serve_file(WEB_ROOT / "index.html")
            return

        if request_path.startswith("/web/"):
            requested = (PROJECT_ROOT / unquote(request_path).lstrip("/")).resolve()
            if WEB_ROOT in requested.parents and requested.exists():
                self._serve_file(requested)
                return

        self._send_json({"ok": False, "error": "Not found"}, status=404)

    def do_POST(self) -> None:
        request_path = urlparse(self.path).path
        if request_path != "/api/orders":
            self._send_json({"ok": False, "error": "Not found"}, status=404)
            return

        try:
            data = self._read_json()
            payload = build_order_payload(
                symbol=data.get("symbol", ""),
                side=data.get("side", ""),
                order_type=data.get("type", ""),
                quantity=data.get("quantity", ""),
                price=data.get("price") or None,
                stop_price=data.get("stopPrice") or None,
            )

            dry_run = bool(data.get("dryRun", True))
            self.logger.info("Web order request summary %s", json.dumps(_serializable(payload)))

            if dry_run:
                response = dry_run_response(payload)
            else:
                credentials = BinanceCredentials.from_environment()
                client = BinanceFuturesClient(credentials, logger=self.logger, base_url=TESTNET_BASE_URL)
                response = OrderService(client).place_order(payload)

            compact = compact_order_response(response)
            self.logger.info("Web order completed %s", json.dumps(_serializable(compact)))
            self._send_json(
                {
                    "ok": True,
                    "dryRun": dry_run,
                    "request": _serializable(payload),
                    "response": _serializable(compact),
                    "logFile": str(LOG_FILE),
                }
            )
        except (ValidationError, ConfigurationError, BinanceAPIError) as exc:
            self.logger.error("Web order failed: %s", exc)
            self._send_json({"ok": False, "error": str(exc), "logFile": str(LOG_FILE)}, status=400)
        except json.JSONDecodeError:
            self._send_json({"ok": False, "error": "Request body must be valid JSON."}, status=400)

    def log_message(self, format: str, *args: Any) -> None:
        self.logger.info("Web server %s", format % args)

    def _serve_file(self, path: Path) -> None:
        content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        body = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8")
        return json.loads(body)

    def _send_json(self, payload: dict[str, Any], status: int = 200) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the trading bot web interface.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)

    server = ThreadingHTTPServer((args.host, args.port), TradingBotWebHandler)
    print(f"Trading bot UI running at http://{args.host}:{args.port}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()
    return 0


def _serializable(payload: dict[str, Any]) -> dict[str, str]:
    return {key: str(value) for key, value in payload.items()}


if __name__ == "__main__":
    raise SystemExit(main())
