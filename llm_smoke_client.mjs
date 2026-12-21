import { Client } from "@gradio/client";
import { connectSpace } from "./space-client.mjs";

const client = await connectSpace(Client, "http://127.0.0.1:7861");
const result = await client.predict("/generate", { prompt: "Say hello in one short sentence." });
console.log("LLM result:", result.data);