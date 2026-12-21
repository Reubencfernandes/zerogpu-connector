"use client";

import { useState } from "react";
import { Client } from "@gradio/client";
import { connectSpace } from "./space-client.mjs";

// Copy into a Next app with space-client.mjs alongside it.
export default function ExamplePage() {
    const [message, setMessage] = useState("");
    const [output, setOutput] = useState("");
    const [status, setStatus] = useState("Ready");
    const [busy, setBusy] = useState(false);

    async function submit(event) {
        event.preventDefault();
        setBusy(true);
        setStatus("Connecting...");
        setOutput("");
        try {
            const client = await connectSpace(Client);
            setStatus("Running...");
            const result = await client.predict("/echo", { message });
            setOutput(typeof result.data === "string" ? result.data : JSON.stringify(result.data));
            setStatus("Done");

        } catch (error) {
            setStatus(error instanceof Error ? error.message : String(error));

        } finally {
            setBusy(false);

        }
    }

    return (
        <main>
            <h1>Custom Space UI</h1><form onSubmit={submit}>
                <label htmlFor="message">Message</label><input id="message" value={message} onChange={(e) => setMessage(e.target.value)} />
                <button type="submit" disabled={busy}>Send</button></form><p role="status">{status}</p><pre>{output}</pre></main>
    );
}