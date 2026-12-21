"""Local CPU LLM smoke test, not a ZeroGPU deployment."""
from functools import lru_cache
from pathlib import Path
import gradio as gr
from transformers import AutoModelForCausalLM, AutoTokenizer
from zerogpu_connector import mount_frontend

MODEL = "HuggingFaceTB/SmolLM2-135M-Instruct"

@lru_cache(maxsize=1)
def load_model():
    tokenizer = AutoTokenizer.from_pretrained(MODEL, trust_remote_code=False)
    model = AutoModelForCausalLM.from_pretrained(MODEL, trust_remote_code=False)
    model.eval()
    return tokenizer, model

app = gr.Server()

@app.api(name="generate")
def generate(prompt: str) -> str:
    tokenizer, model = load_model()
    messages = [{"role": "user", "content": prompt}]
    inputs = tokenizer.apply_chat_template(messages, add_generation_prompt=True, return_tensors="pt", return_dict=True)
    output = model.generate(**inputs, max_new_tokens=64, do_sample=False, pad_token_id=tokenizer.eos_token_id)
    return tokenizer.decode(output[0, inputs["input_ids"].shape[-1]:], skip_special_tokens=True)

@app.api(name="echo")
def echo(message: str) -> str:
    return message

mount_frontend(app, Path(__file__).parent / "next-demo" / "out", mode="next")

if __name__ == "__main__":
    app.launch(server_port=7861, show_error=True)