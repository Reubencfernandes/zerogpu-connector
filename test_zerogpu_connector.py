import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from zerogpu_connector import mount_frontend, resolve_asset

class ConnectorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "index.html").write_text("HOME")
        (self.root / "about.html").write_text("ABOUT")
        (self.root / "_next" / "static").mkdir(parents=True)
        (self.root / "_next" / "static" / "app.js").write_text("JS")
    def test_next_routes(self):
        app = FastAPI()
        app.get("/api/ping")(lambda: {"ok": True})
        mount_frontend(app, self.root)
        client = TestClient(app)
        self.assertEqual(client.get("/").text, "HOME")
        self.assertEqual(client.get("/about").text, "ABOUT")
        self.assertEqual(client.get("/api/ping").json(), {"ok": True})
        self.assertEqual(client.get("/missing").status_code, 404)
        self.assertEqual(client.get("/api/missing").status_code, 404)
        self.assertEqual(client.head("/").content, b"")
        asset = client.get("/_next/static/app.js")
        self.assertIn("immutable", asset.headers["cache-control"])
        self.assertIn("javascript", asset.headers["content-type"])
    def test_resolver_rejects_unsafe_paths(self):
        for path in ("../secret", "dir/../../x", ".env", "api/missing", "x\\y", "C:secret"):
            self.assertIsNone(resolve_asset(self.root, path, mode="react", spa_fallback=True, html_request=True))
    def test_spa_fallback(self):
        app = FastAPI()
        mount_frontend(app, self.root, mode="react", spa_fallback=True)
        client = TestClient(app)
        self.assertEqual(client.get("/deep/link", headers={"accept": "text/html"}).text, "HOME")
        self.assertEqual(client.get("/missing.js", headers={"accept": "text/html"}).status_code, 404)
        self.assertEqual(client.get("/deep/link", headers={"accept": "application/json"}).status_code, 404)
    def test_existing_routes_keep_precedence(self):
        (self.root / "collision.html").write_text("STATIC")
        (self.root / "post-only.html").write_text("STATIC")
        app = FastAPI()
        @app.get("/collision")
        def collision():
            raise HTTPException(status_code=404, detail="route 404")
        app.post("/post-only")(lambda: {"ok": True})
        mount_frontend(app, self.root)
        client = TestClient(app)
        response = client.get("/collision")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "route 404")
        self.assertEqual(client.get("/post-only").status_code, 405)
        self.assertEqual(client.post("/post-only").json(), {"ok": True})