# ZeroGPU Connector — prototype

This project serves a built custom frontend alongside a Gradio API. It is not a UI framework or an LLM.
Local Gradio 6.34.0 and @gradio/client 2.9.0 passed local socket tests and a browser echo test using a static Next export. Auth, streaming, LLM inference and ZeroGPU deployment remain unverified.

## Files
- `zerogpu_connector.py`: static Next export / React build adapter.
- `space-client.mjs`: same-origin helper returning the official Gradio client.
- `example_app.py`: untested Gradio Server echo example; no model or GPU inference.

## Integration sketch
Build Next with `output: "export"` and put the generated `out/` beside `example_app.py`.
Use Gradio 6.34.0 with `gr.Server`; 5.27.0 lacks it. Register all custom routes before `mount_frontend`: later routes may be shadowed by static assets.
For a React SPA build, use `mount_frontend(app, "dist", mode="react", spa_fallback=True)`.
In the browser bundle, import `Client` from `@gradio/client` and `connectSpace` from `space-client.mjs`.
Then call `const client = await connectSpace(Client);` and `await client.predict("/echo", { message: "hello" });`.
Use the native client for queue events and streaming; ZeroGPU browser calls need the official client for iframe auth headers.
For inference, call a separate `@spaces.GPU` function from the Gradio API and configure a Gradio SDK Space with ZeroGPU hardware.

## Limits
Static Next export does not provide SSR, Server Actions or request-time routes. Full Next server hosting is unverified.
Only serve a trusted public build directory. Reserved API prefixes and a root or catch-all route conflict are rejected.

## Tests
In the Gradio 6 environment, run `python -m unittest -v test_zerogpu_connector test_gradio_server`. The Windows smoke test emitted an unclosed event-loop ResourceWarning.
Run `node --test test_space_client.mjs` for the mock bridge tests. For a local socket test, start `python integration_app.py`, then run `node integration_client.mjs` in another terminal.
The fixture tests `/`, `/about` and the `/echo` call using the real client; it is not a Space deployment or a real React/Next build.

## References
https://www.gradio.app/guides/server-mode
https://huggingface.co/docs/hub/spaces-zerogpu
https://nextjs.org/docs/app/guides/static-exports

## Example UI (unverified)
`example-page.jsx` is a small Next client component calling the example `/echo` API through this bridge. Copy it to `app/page.jsx` and put `space-client.mjs` alongside it in an existing Next app with `@gradio/client` installed. Build a static export into `out/` beside `example_app.py`. The example has not been built or run against Gradio Server.

## Local Next demo
This scaffold exports a static UI from next-demo and serves it alongside a Gradio echo API in next_demo_server.py. It does not load an LLM or use a GPU.

From the project root on Windows, create a Python environment and install Gradio 6.34.0 if needed:

    python -m venv .venv-gradio6
    .\.venv-gradio6\Scripts\python.exe -m pip install gradio==6.34.0

Build the frontend:

    cd next-demo
    npm.cmd ci
    npm.cmd run build
    cd ..

Start the server:

    .\.venv-gradio6\Scripts\python.exe .\next_demo_server.py

Open http://127.0.0.1:7860/ and run an echo test. Stop the server with Ctrl+C. This is local only, not a ZeroGPU deployment.

## Local CPU LLM smoke

Install PyTorch and Transformers into the project venv: `.\.venv-gradio6\Scripts\python.exe -m pip install torch transformers`.

From the project root, run `.\.venv-gradio6\Scripts\python.exe .\llm_demo_server.py`, then open http://127.0.0.1:7861/ and select Local CPU LLM. The first request downloads HuggingFaceTB/SmolLM2-135M-Instruct from Hugging Face. Inference runs locally on CPU; `/echo` is also available.

`node llm_smoke_client.mjs` calls `/generate` through the bridge. A local smoke test returned "Hello!". This is not a ZeroGPU or deployed Space test.