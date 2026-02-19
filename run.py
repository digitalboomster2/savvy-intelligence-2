#!/usr/bin/env python3
"""
Wrapper to run Savvy Intelligence.

  python run.py          → start API server (same as "serve")
  python run.py serve    → start API server
  python run.py demo     → run intelligence on 2 synthetic users, print JSON (no server)

From project root. Uses .venv if present; otherwise current interpreter.
"""
import sys
from pathlib import Path

# Ensure project root is on path
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _serve(shared=False):
    try:
        import uvicorn
    except ImportError:
        print("Install uvicorn: pip install uvicorn")
        sys.exit(1)
    host = "0.0.0.0" if shared else "127.0.0.1"
    if shared:
        try:
            import socket
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
        except Exception:
            local_ip = "YOUR_IP"
        print("Others on your network can open: http://{}:8000".format(local_ip))
        print("(Only use on a trusted network.)\n")
    uvicorn.run(
        "app.main:app",
        host=host,
        port=8000,
        reload=True,
    )


def _demo():
    import json
    from app.data.data_generator import generate_user
    from app.core.run_intelligence import run_intelligence

    print("Generating 2 synthetic users and running Intelligence Core...\n")
    for i in range(1, 3):
        user = generate_user(i)
        out = run_intelligence(user)
        print(f"--- User {i} ---")
        print(json.dumps(out, indent=2))
        print()


def main():
    args = [a.strip().lower() for a in sys.argv[1:] if a.strip()]
    cmd = args[0] if args else "serve"
    shared = "--shared" in args or "-s" in args
    if cmd in ("serve", "server", "api", ""):
        _serve(shared=shared)
    elif cmd in ("share", "shared"):
        _serve(shared=True)
    elif cmd in ("demo", "test", "sample"):
        _demo()
    else:
        print("Usage: python run.py [serve|demo]")
        print("  serve       → start API (local only: http://127.0.0.1:8000)")
        print("  serve -s    → start API and allow others on your network (share link)")
        print("  demo        → run intelligence on sample users (no server)")
        sys.exit(1)


if __name__ == "__main__":
    main()
