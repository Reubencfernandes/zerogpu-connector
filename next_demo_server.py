from pathlib import Path
import gradio as gr
from zerogpu_connector import mount_frontend

app = gr.Server()

@app.api(name="echo")
def echo(message: str) -> str:
    return message
mount_frontend(app, Path(__file__).parent / "next-demo" / "out", mode="next")

if __name__ == "__main__":
    app.launch(show_error=True)