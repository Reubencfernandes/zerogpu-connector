import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import gradio as gr
from fastapi.testclient import TestClient
from zerogpu_connector import mount_frontend

@unittest.skipUnless(hasattr(gr, "Server"), "requires Gradio Server")
class GradioServerSmoke(unittest.TestCase):
    def test_frontend_mount(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "index.html").write_text("HOME")
            app = gr.Server()
            @app.api(name="echo")
            def echo(message: str) -> str:
                return message
            original = tuple(app.routes)
            mount_frontend(app, root)
            self.assertTrue(all(route in app.routes for route in original))
            with TestClient(app) as client:
                self.assertEqual(client.get("/").text, "HOME")