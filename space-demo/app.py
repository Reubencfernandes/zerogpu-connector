"""ZeroGPU Space demo for the static Next frontend."""
from pathlib import Path
import torch
import gradio as gr
import spaces
from transformers import AutoModelForCausalLM, AutoTokenizer
from zerogpu_connector import mount_frontend

MODEL = "HuggingFaceTB/SmolLM2-135M-Instruct"
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
tokenizer = AutoTokenizer.from_pretrained(MODEL, trust_remote_code=False)
model = AutoModelForCausalLM.from_pretrained(MODEL, trust_remote_code=False).to(DEVICE)
model.eval()

app = gr.Server()
@spaces.GPU
def generate_gpu(prompt: str) -> str:
    messages = [{"role": "user", "content": prompt}]
    inputs = tokenizer.apply_chat_template(messages, add_generation_prompt=True, return_tensors="pt", return_dict=True).to(DEVICE)
    output = model.generate(**inputs, max_new_tokens=64, do_sample=False, pad_token_id=tokenizer.eos_token_id)
    return tokenizer.decode(output[0, inputs["input_ids"].shape[-1]:], skip_special_tokens=True)
@app.api(name="generate")
def generate(prompt: str) -> str:
    if len(prompt) > 4000:
        raise ValueError("Prompt must be at most 4000 characters.")
    return generate_gpu(prompt)
@app.api(name="echo")
def echo(message: str) -> str:
    return message
mount_frontend(app, Path(__file__).parent / "out", mode="next")
if __name__ == "__main__":
    app.launch(server_name="0.0.0.0", server_port=7860, show_error=True)