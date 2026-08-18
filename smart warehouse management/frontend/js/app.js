/**
 * NEXUS WMS - Main Application Entry Point
 */

import { fetchState } from './api.js';
import { WarehouseWebSocket } from './ws.js';
import { store, showToast } from './state.js';
import { sound } from './sound.js';

import { renderDashboard } from './components/dashboard.js';
import { renderOrders } from './components/orders.js';
import { renderDigitalTwin } from './components/digital_twin.js';
import { renderDecisionHub } from './components/decision_hub.js';
import { renderPickerTerminal } from './components/picker_terminal.js';
import { renderInventory } from './components/inventory.js';
import { renderDispatch } from './components/dispatch.js';
import { renderAnalytics } from './components/analytics.js';

let currentTab = 'dashboard';
let tabOptions = {};

const TAB_RENDERERS = {
  dashboard: renderDashboard,
  orders: renderOrders,
  digital_twin: renderDigitalTwin,
  decisions: renderDecisionHub,
  terminal: renderPickerTerminal,
  inventory: renderInventory,
  dispatch: renderDispatch,
  analytics: renderAnalytics
};

export function switchTab(tabId, options = {}) {
  currentTab = tabId;
  tabOptions = options;

  // Update navigation styles
  document.querySelectorAll('.nav-item').forEach(item => {
    if (item.getAttribute('data-tab') === tabId) {
      item.classList.add('active');
    } else {
      item.classList.remove('active');
    }
  });

  // Update Header Title
  const titles = {
    dashboard: 'Executive Command Center',
    orders: 'Order Management & Dynamic Prioritization',
    digital_twin: 'Warehouse Digital Twin (2D Spatial Layout)',
    decisions: 'Autonomous Decision Engine & Conflict Resolver',
    terminal: 'Handheld Picker Terminal & Packing Station',
    inventory: 'Inventory Catalog & FEFO Batch Expiry',
    dispatch: 'Loading Docks & Carrier Dispatch',
    analytics: 'Operational Analytics & Bottlenecks'
  };
  const titleElem = document.getElementById('view-title');
  if (titleElem) titleElem.textContent = titles[tabId] || 'Warehouse Operations';

  // Render current view
  renderCurrentView();
}

function renderCurrentView() {
  const container = document.getElementById('viewport-container');
  if (!container) return;

  const renderer = TAB_RENDERERS[currentTab];
  if (renderer) {
    renderer(container, switchTab, tabOptions);
  }
}

// Initialize Application
async function initApp() {
  // 1. Initial State Fetch
  try {
    const initialState = await fetchState();
    store.update(initialState);
  } catch (err) {
    console.error("Failed to load initial state:", err);
    showToast("Failed to connect to backend server. Retrying...", "danger");
  }

  // 2. Connect WebSocket
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  const wsUrl = `${protocol}//${window.location.host}/ws`;
  
  const wsClient = new WarehouseWebSocket(
    wsUrl,
    (newState, eventType, payload) => {
      store.update(newState, eventType, payload);
    },
    (isConnected) => {
      const dot = document.getElementById('connection-dot');
      const text = document.getElementById('connection-text');
      if (dot && text) {
        if (isConnected) {
          dot.className = 'status-dot';
          text.textContent = 'TELEMETRY LIVE (WS)';
        } else {
          dot.className = 'status-dot disconnected';
          text.textContent = 'CONNECTING...';
        }
      }
    }
  );
  wsClient.connect();

  // 3. Subscribe to state updates to refresh current view & update badges
  store.subscribe((state) => {
    // Update Decision Hub AI Badge
    const activeConflicts = (state.scenarios || []).filter(s => s.status === 'ACTIVE').length;
    const aiBadge = document.getElementById('ai-conflict-badge');
    if (aiBadge) {
      if (activeConflicts > 0) {
        aiBadge.style.display = 'inline-block';
        aiBadge.textContent = `${activeConflicts} DEFICIT`;
      } else {
        aiBadge.style.display = 'none';
      }
    }

    renderCurrentView();
  });

  // 4. Attach Nav Click Handlers
  document.querySelectorAll('.nav-item').forEach(item => {
    item.addEventListener('click', (e) => {
      e.preventDefault();
      const tab = item.getAttribute('data-tab');
      switchTab(tab);
    });
  });

  // 5. Sound Mute Toggle
  const btnMute = document.getElementById('btn-toggle-sound');
  if (btnMute) {
    btnMute.addEventListener('click', () => {
      sound.muted = !sound.muted;
      btnMute.textContent = sound.muted ? '🔇 Sound: Off' : '🔊 Sound: On';
    });
  }

  // 6. Live Warehouse Clock
  setInterval(() => {
    const clockElem = document.getElementById('warehouse-clock');
    if (clockElem) {
      const now = new Date();
      clockElem.textContent = now.toLocaleTimeString('en-US', { hour12: false });
    }
  }, 1000);

  // Initial View Render
  switchTab('dashboard');
}

// Start
document.addEventListener('DOMContentLoaded', initApp);
