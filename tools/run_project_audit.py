#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from project_audit.server import create_server


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run The Captain's Share project audit desk.")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error("--port must be between 1024 and 65535")
    return args


def main() -> int:
    args = parse_args()
    root = Path(__file__).resolve().parents[1]
    server = create_server(root, port=args.port)
    print(f"Project Audit Desk: http://127.0.0.1:{server.server_port}", flush=True)
    print("Press Ctrl-C to stop.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
