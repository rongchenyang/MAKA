"""Serve MAKA as the backend of a Dify deployment.

    python scripts/serve_maka.py --host 0.0.0.0 --port 8000
    python scripts/serve_maka.py --profile Qwen3-VL-8b --no-kg
    python scripts/serve_maka.py --write-openapi dify/openapi.yaml

Then point Dify's *OpenAI-API-compatible* model provider at
``http://host.docker.internal:8000/v1`` (Docker Desktop on Windows/macOS).  The full
walkthrough is in ``dify/MAKA_BRIDGE.md``.

Environment variables (CLI flags win)::

    MAKA_SERVER_HOST      default 0.0.0.0   (containers must be able to reach it)
    MAKA_SERVER_PORT      default 8000
    MAKA_API_KEY          optional bearer token; unset = no auth (local use)
    MAKA_CHAT_TRACE       default 1; set 0 to answer without the audit-chain appendix
    MAKA_PUBLIC_BASE_URL  default http://host.docker.internal:8000 (used in openapi.json)
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from maka.server import (  # noqa: E402
    DEFAULT_PUBLIC_BASE_URL,
    PRESETS,
    MakaService,
    make_server,
    openapi_spec,
)


def _bool(text: str) -> bool:
    return text.strip().lower() not in ("0", "false", "no", "off", "n", "f")


def _load_env_file(path: Path) -> None:
    """Load KEY=VALUE lines from a gitignored secrets file (e.g. .env.bridge).

    Existing environment variables win, so an interactive shell can still
    override the file.
    """
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key, value = key.strip(), value.strip()
        if key and key not in os.environ:
            os.environ[key] = value


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="MAKA -> Dify HTTP bridge (OpenAI-compatible model + tools + retrieval)")
    p.add_argument("--host", default=os.environ.get("MAKA_SERVER_HOST", "0.0.0.0"))
    p.add_argument("--port", type=int, default=int(os.environ.get("MAKA_SERVER_PORT", "8000")))
    p.add_argument("--profile", default=None,
                   help="simulated-backend model profile, e.g. GPT-OSS-20b / Qwen3-VL-8b")
    p.add_argument("--backend", default=None,
                   help="llm backend: simulated (default) or openai_compat (LM Studio)")
    p.add_argument("--model", default=None, help="model name handed to the LLM backend")
    p.add_argument("--seed", type=int, default=1,
                   help="deterministic seed for the simulated backend (default 1)")
    p.add_argument("--max-turns", type=int, default=None, help="override the loop's max turns")
    p.add_argument("--no-kg", action="store_true",
                   help="chat presets run without the knowledge graph (retrieval still loads it)")
    p.add_argument("--api-key", default=os.environ.get("MAKA_API_KEY"),
                   help="require this bearer token on every endpoint except /health and /openapi.json")
    p.add_argument("--public-base-url",
                   default=os.environ.get("MAKA_PUBLIC_BASE_URL", DEFAULT_PUBLIC_BASE_URL),
                   help="URL Dify uses to reach this process (written into openapi.json)")
    p.add_argument("--no-trace", action="store_true",
                   help="do not append the MAKA audit chain to chat answers")
    p.add_argument("--warmup", action="store_true", help="build the default runtime before serving")
    p.add_argument("--write-openapi", default=None, metavar="PATH",
                   help="write the OpenAPI YAML for Dify's custom-tool import, then exit")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    _load_env_file(ROOT / ".env.bridge")
    args = parse_args(argv)

    if args.write_openapi:
        import yaml

        target = Path(args.write_openapi)
        target.parent.mkdir(parents=True, exist_ok=True)
        spec = openapi_spec(args.public_base_url)
        with target.open("w", encoding="utf-8") as fh:
            yaml.safe_dump(spec, fh, allow_unicode=True, sort_keys=False)
        print(f"wrote {target}  (servers[0].url = {args.public_base_url})")
        return 0

    include_trace = not args.no_trace
    if os.environ.get("MAKA_CHAT_TRACE"):
        include_trace = _bool(os.environ["MAKA_CHAT_TRACE"])

    service = MakaService(
        profile=args.profile,
        backend=args.backend,
        model=args.model,
        seed=args.seed,
        with_kg=not args.no_kg,
        max_turns=args.max_turns,
        api_key=args.api_key,
        include_trace=include_trace,
    )

    if args.warmup:
        started = time.perf_counter()
        service.runtime(PRESETS["maka"], args.profile)
        print(f"warmup: full runtime built in {time.perf_counter() - started:.2f}s", flush=True)

    try:
        httpd = make_server(args.host, args.port, service,
                            public_base_url=args.public_base_url)
    except OSError as exc:
        print(f"cannot bind {args.host}:{args.port}: {exc}", file=sys.stderr)
        if getattr(exc, "winerror", None) == 10013:
            print("hint: Windows reserves this port (Hyper-V/WinNAT). Pick another with "
                  "--port, e.g. --port 8800. `netsh interface ipv4 show excludedportrange "
                  "protocol=tcp` lists the reserved ranges; remember to change the URL in "
                  "Dify and in dify/openapi.yaml to match.", file=sys.stderr)
        return 1
    print(f"MAKA bridge  ->  http://{args.host}:{args.port}", flush=True)
    print(f"  Dify model provider base URL : {args.public_base_url}/v1", flush=True)
    print(f"  presets                      : {', '.join(PRESETS)}", flush=True)
    print(f"  openapi / docs               : /openapi.json  /docs", flush=True)
    print(f"  auth                         : {'bearer token required' if args.api_key else 'none (local)'}",
          flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nbye", flush=True)
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
