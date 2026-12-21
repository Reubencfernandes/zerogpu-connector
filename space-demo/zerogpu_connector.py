"""Static frontend adapter for Gradio Server (experimental)."""

from pathlib import Path
from typing import Iterable

DEFAULT_RESERVED = frozenset({"gradio_api", "api", "queue", "config", "file", "upload", "docs", "redoc", "openapi.json", "monitor", "heartbeat"})

def _inside(root: Path, candidate: Path) -> Path | None:
    resolved = candidate.resolve()
    return resolved if resolved.is_relative_to(root) and resolved.is_file() else None

def resolve_asset(root: Path, path: str, *, mode="next", spa_fallback=False, html_request=False, reserved=DEFAULT_RESERVED):
    root = Path(root).resolve()
    parts = path.strip("/").split("/") if path.strip("/") else []
    if "\\" in path or "\x00" in path or any(p.startswith(".") or ":" in p for p in parts): return None
    if parts and parts[0] in reserved: return None
    target = root.joinpath(*parts)
    candidate = target / "index.html" if target.is_dir() else target
    result = _inside(root, candidate)
    if result: return result
    if mode == "next" and parts and not target.suffix:
        result = _inside(root, target.with_suffix(".html"))
        if result: return result
    if mode == "react" and spa_fallback and html_request and not target.suffix:
        return _inside(root, root / "index.html")
    return None

from fastapi import HTTPException, Request
from fastapi.responses import FileResponse
from starlette.routing import Match


def mount_frontend(app, build_dir, *, mode="next", spa_fallback=False, reserved=DEFAULT_RESERVED):
    """Register this last, after all API routes. Serve only a built frontend."""
    root = Path(build_dir).resolve()
    if mode not in ("next", "react"): raise ValueError("mode must be next or react")
    if spa_fallback and mode != "react": raise ValueError("SPA fallback requires react mode")
    if not root.is_dir() or _inside(root, root / "index.html") is None: raise ValueError("build must contain index.html")
    reserved = frozenset(reserved)
    if any(getattr(r, "path", None) in ("/", "/{path:path}") and "GET" in (getattr(r, "methods", None) or ()) for r in app.routes):
        raise ValueError("root or catch-all GET route already exists")

    existing_routes = tuple(app.routes)

    @app.middleware("http")
    async def static_frontend(request: Request, call_next):
        if request.method not in ("GET", "HEAD") or any(route.matches(request.scope)[0] != Match.NONE for route in existing_routes):
            return await call_next(request)
        path = request.url.path.lstrip("/")
        html = "text/html" in request.headers.get("accept", "").lower()
        asset = resolve_asset(root, path, mode=mode, spa_fallback=spa_fallback, html_request=html, reserved=reserved)
        if asset is None:
            return await call_next(request)
        cache = "public, max-age=31536000, immutable" if path.startswith("_next/static/") else "no-cache"
        return FileResponse(asset, headers={"Cache-Control": cache, "X-Content-Type-Options": "nosniff"})
    