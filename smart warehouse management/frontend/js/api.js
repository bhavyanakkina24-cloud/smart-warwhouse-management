/**
 * REST API Client for NEXUS WMS Backend
 */

const BASE_URL = window.location.origin;

export async function fetchState() {
  const res = await fetch(`${BASE_URL}/api/state`);
  if (!res.ok) throw new Error("Failed to fetch warehouse state");
  return res.json();
}

export async function createOrder(payload) {
  const res = await fetch(`${BASE_URL}/api/orders`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || "Failed to create order");
  }
  return res.json();
}

export async function resolveDecision(scenarioId, strategyId) {
  const res = await fetch(`${BASE_URL}/api/decisions/resolve`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ scenario_id: scenarioId, strategy_id: strategyId })
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || "Failed to resolve decision");
  }
  return res.json();
}

export async function createWave(orderIds, pickerId = "pkr-2") {
  const res = await fetch(`${BASE_URL}/api/waves/create`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ order_ids: orderIds, picker_id: pickerId })
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || "Failed to create wave");
  }
  return res.json();
}

export async function progressWaveTask(waveId, taskIndex, scannedBarcode = null) {
  const res = await fetch(`${BASE_URL}/api/waves/progress-task`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ wave_id: waveId, task_index: taskIndex, scanned_barcode: scannedBarcode })
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || "Failed to progress task");
  }
  return res.json();
}

export async function reportException(payload) {
  const res = await fetch(`${BASE_URL}/api/exceptions/report`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || "Failed to report exception");
  }
  return res.json();
}

export async function triggerSurgeSimulation() {
  const res = await fetch(`${BASE_URL}/api/simulation/surge`, { method: "POST" });
  return res.json();
}

export async function triggerAnomalySimulation() {
  const res = await fetch(`${BASE_URL}/api/simulation/anomaly`, { method: "POST" });
  return res.json();
}

export async function triggerSimStep() {
  const res = await fetch(`${BASE_URL}/api/simulation/step`, { method: "POST" });
  return res.json();
}

export async function resetSimulation() {
  const res = await fetch(`${BASE_URL}/api/simulation/reset`, { method: "POST" });
  return res.json();
}

export async function shipDock(dockId) {
  const res = await fetch(`${BASE_URL}/api/dispatch/ship`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ dock_id: dockId })
  });
  return res.json();
}
