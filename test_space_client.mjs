import assert from "node:assert/strict";
import { connectSpace } from "./space-client.mjs";
const client = { connect: async (target) => ({ target }) };
assert.deepEqual(await connectSpace(client, "https://example.com"), { target: "https://example.com" });
await assert.rejects(connectSpace(null, "x"), TypeError);
await assert.rejects(connectSpace(client), /Specify a Space URL/);
globalThis.window = { location: { origin: "https://space.example" } };
assert.deepEqual(await connectSpace(client), { target: "https://space.example" });
delete globalThis.window;