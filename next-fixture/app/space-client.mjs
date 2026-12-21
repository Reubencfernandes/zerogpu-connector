// Pass the official @gradio/client Client to preserve its auth and queue behavior.
export async function connectSpace(Client, target) {
      if (!Client || typeof Client.connect !== "function") {
            throw new TypeError("Pass the Client export from @gradio/client");
      }
    
      const address = target ?? (typeof window !== "undefined" ? window.location.origin : undefined);
      if (!address) throw new Error("Specify a Space URL outside the browser");
      return Client.connect(address);
}