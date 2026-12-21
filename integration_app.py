"""Local integration fixture; not a Space deployment."""
from pathlib import Path
from tempfile import TemporaryDirectory
import gradio as gr
from zerogpu_connector import mount_frontend

tmp = TemporaryDirectory()
root = Path(tmp.name)
(root / "index.html").write_text("<!doctype html><html><body>Connector fixture</body></html>", encoding="utf-8")
(root / "about.html").write_text("ABOUT", encoding="utf-8")
app = gr.Server()

@app.api(name="echo")
def echo(message: str) -> str:
    return message

mount_frontend(app, root, mode="next")

if __name__ == "__main__":
    app.launch(server_name="127.0.0.1", server_port=7860, show_error=True)
    