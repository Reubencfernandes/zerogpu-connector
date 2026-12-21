import assert from "node:assert/strict";
import { Client } from "@gradio/client";
import { connectSpace } from "./space-client.mjs";

const base = "http://127.0.0.1:7860";
const home = await fetch(base + "/");
assert.equal(home.status, 200);
assert.match(await home.text(), /Connector fixture/);
const about = await fetch(base + "/about");
assert.equal(await about.text(), "ABOUT");
const client = await connectSpace(Client, base);
const result = await client.predict("/echo", { message: "integration" });
assert.deepEqual(result.data, ["integration"]);
console.log("Echo result:", result.data);
