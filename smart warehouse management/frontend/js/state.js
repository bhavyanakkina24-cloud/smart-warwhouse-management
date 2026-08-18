/**
 * Reactive Central State Store & Toast Manager
 */

class StateStore {
  constructor() {
    this.state = {
      skus: [],
      bins: [],
      orders: [],
      waves: [],
      pickers: [],
      exceptions: [],
      scenarios: [],
      docks: [],
      replenish_alerts: [],
      logs: [],
      metrics: {},
      simulation_speed: 1
    };
    this.listeners = [];
  }

  update(newState, eventType = null, payload = null) {
    this.state = { ...this.state, ...newState };
    this.notify(eventType, payload);
  }

  subscribe(listener) {
    this.listeners.push(listener);
    // Initial call
    listener(this.state);
    return () => {
      this.listeners = this.listeners.filter(l => l !== listener);
    };
  }

  notify(eventType, payload) {
    this.listeners.forEach(listener => {
      try {
        listener(this.state, eventType, payload);
      } catch (e) {
        console.error("Error in state subscriber:", e);
      }
    });
  }

  get() {
    return this.state;
  }
}

export const store = new StateStore();

export function showToast(message, type = "info") {
  const container = document.getElementById("toast-container");
  if (!container) return;

  const toast = document.createElement("div");
  toast.className = `toast ${type}`;
  
  const icon = type === "success" ? "✅" : type === "warning" ? "⚠️" : type === "danger" ? "🚨" : "ℹ️";
  toast.innerHTML = `<span>${icon}</span> <span>${message}</span>`;
  
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.opacity = "0";
    toast.style.transform = "translateX(100%)";
    toast.style.transition = "all 0.3s ease";
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}
