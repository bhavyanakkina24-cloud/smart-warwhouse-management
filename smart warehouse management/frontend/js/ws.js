/**
 * WebSocket Real-time Hub for Live Telemetry
 */

export class WarehouseWebSocket {
  constructor(url, onStateUpdate, onConnectionChange) {
    this.url = url;
    this.onStateUpdate = onStateUpdate;
    this.onConnectionChange = onConnectionChange;
    this.ws = null;
    this.reconnectTimer = null;
  }

  connect() {
    try {
      this.ws = new WebSocket(this.url);

      this.ws.onopen = () => {
        console.log("⚡ Connected to NEXUS WebSocket Hub");
        if (this.onConnectionChange) this.onConnectionChange(true);
      };

      this.ws.onmessage = (event) => {
        try {
          const msg = JSON.parse(event.data);
          if (this.onStateUpdate && msg.state) {
            this.onStateUpdate(msg.state, msg.type, msg.payload);
          }
        } catch (e) {
          console.error("Error parsing WebSocket message", e);
        }
      };

      this.ws.onclose = () => {
        console.warn("🔌 WebSocket disconnected. Reconnecting in 2s...");
        if (this.onConnectionChange) this.onConnectionChange(false);
        this.scheduleReconnect();
      };

      this.ws.onerror = (err) => {
        console.error("WebSocket error:", err);
        this.ws.close();
      };
    } catch (e) {
      console.error("WebSocket connection failure:", e);
      this.scheduleReconnect();
    }
  }

  scheduleReconnect() {
    if (this.reconnectTimer) clearTimeout(this.reconnectTimer);
    this.reconnectTimer = setTimeout(() => this.connect(), 2000);
  }
}
