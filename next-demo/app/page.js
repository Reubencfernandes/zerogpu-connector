"use client";
import { useState } from "react";
import { Client } from "@gradio/client";
import { connectSpace } from "./space-client.mjs";

const samples = ["Hello from a custom Next.js UI!", "Testing punctuation, numbers & symbols: 42 / + ?", "A second line\ncan travel too."];
export default function Home() {
  const [message, setMessage] = useState(samples[0]);
  const [status, setStatus] = useState("Ready");
  const [mode, setMode] = useState("echo");
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  async function run(event) {
    event.preventDefault();
    if (!message.trim() || busy) return;
    setBusy(true); setStatus("Connecting"); setResult(null);
    const started = performance.now();
    try {
      const client = await connectSpace(Client);
      setStatus("Running");
      const response = await client.predict(mode === "llm" ? "/generate" : "/echo", mode === "llm" ? { prompt: message } : { message });
      const data = response.data;
      const output = typeof data === "string" ? data : Array.isArray(data) && data.length === 1 ? String(data[0]) : JSON.stringify(data, null, 2);
      const entry = { mode, input: message, output, ms: Math.round(performance.now() - started), id: Date.now() };
      setResult(entry); setHistory((items) => [entry, ...items].slice(0, 5)); setStatus("Complete");
    } catch (error) {
      setResult({ error: error instanceof Error ? error.message : String(error) });
      setStatus("Error");
    } finally {
      setBusy(false);
    }
  }
  return (
    <main className="shell">
      <header className="topbar">
        <a className="brand" href="#"><span className="brandMark">Z</span> Space / lab</a>
        <div className="topRight"><span className="smallLabel">CONNECTOR DEMO</span>
        <span className={"status " + status.toLowerCase()}><i />{status}</span></div>
        </header>
        <section className="hero">
          <div><p className="eyebrow">NEXT.JS + GRADIO SERVER</p><h1>Make the connection<span>.</span></h1>
          <p className="lede">A custom interface alongside a Gradio API. Send a message through the connector and see what comes back.</p></div>
          <div className="heroNote"><span>01 / TEST BENCH</span><strong>Built for<br />experimentation.</strong>
          <p>Echo and LLM call the server on the same origin. The small model may be inaccurate.</p></div></section>
          <div className="workspace">
            <section className="panel">
              <div className="panelHead"><div><p className="eyebrow">01 / INPUT</p><h2>Write a message</h2></div><span className="pill">POST {mode === "llm" ? "/generate" : "/echo"}</span></div>
              <form onSubmit={run}>
                <label htmlFor="mode">Test mode</label><select id="mode" value={mode} disabled={busy} onChange={(event) => { setMode(event.target.value); setResult(null); setStatus("Ready"); }} style={{ display: "block", width: "100%", padding: "10px", marginBottom: "16px" }}><option value="echo">Echo</option><option value="llm">SmolLM2 LLM</option></select>
                <label htmlFor="message">Message</label>
                <textarea id="message" value={message} onChange={(event) => setMessage(event.target.value)} maxLength={2000} placeholder="Type something to send..." />
                  <div className="counter">{message.length} / 2000 characters</div>
                  <div className="sampleHead">TRY AN EXAMPLE</div>
                  <div className="samples">{samples.map((sample, index) => <button type="button" key={sample} onClick={() => setMessage(sample)}>0{index + 1} <span>{["Hello", "Symbols", "Multiline"][index]}</span></button>)}</div>
                  <div className="actions"><p>Sent to the same-origin Gradio API via the official client.</p>
                  <button className="primary" type="submit" disabled={busy || !message.trim()}>{busy ? "Sending..." : "Run test"} <span>↗</span></button></div>
                  </form></section>
                  <section className="panel outputPanel">
                    <div className="panelHead"><div><p className="eyebrow">02 / RESPONSE</p><h2>See the result</h2></div><span className="pill">LIVE OUTPUT</span></div>
                    <div className="output" role="status" aria-live="polite">
                      {busy ? <div className="empty"><span className="outputIcon">···</span><strong>Working on it</strong><p>Connecting and waiting for the response.</p></div>
                      : result?.error ? <div className="error"><strong>Request failed</strong><p>{result.error}</p><small>Check that the Gradio server is running on this origin.</small></div>
                    : result ? <><div className="resultTop"><span>RESPONSE BODY</span><span>{result.ms} ms</span></div><pre>{result.output}</pre></>
                  : <div className="empty"><span className="outputIcon">↗</span><strong>Waiting for a test</strong><p>Your response will appear here.</p></div>}
                  </div>
                  <div className="outputFoot"><span>ENDPOINT <b>{mode === "llm" ? "/generate" : "/echo"}</b></span><span>TRANSPORT <b>Gradio client</b></span></div>
                  </section></div>
                  <section className="history">
                    <div className="historyHead"><div><p className="eyebrow">03 / SESSION</p><h2>Recent runs <span>{history.length}</span></h2></div>
                    <button type="button" className="clear" onClick={() => setHistory([])} disabled={!history.length}>Clear history</button></div>
                    {history.length ? <div className="historyList">
                      {history.map((item) => <button type="button" key={item.id} onClick={() => { setMode(item.mode); setMessage(item.input); setResult(item); setStatus("Complete"); }}>
                        <span className="historyDot" /><span className="historyText">{item.input}</span><span className="historyTime">{item.mode} · {item.ms} ms</span><span>↗</span></button>)}
                        </div> : <p className="historyEmpty">No runs yet. Results stay in this browser session only.</p>}
                        </section>
                        <footer><span>SPACE / LAB • CONNECTOR PROTOTYPE</span><span>Static Next.js UI · Gradio Server</span></footer>
                        </main>
                        );
                      }
