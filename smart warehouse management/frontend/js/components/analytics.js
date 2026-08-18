/**
 * Operational Analytics & Bottleneck Identification Component
 */

import { store, showToast } from '../state.js';
import { triggerSurgeSimulation, triggerAnomalySimulation, triggerSimStep } from '../api.js';
import { sound } from '../sound.js';

export function renderAnalytics(container) {
  const state = store.get();
  const pickers = state.pickers || [];

  container.innerHTML = `
    <!-- Top Operations Diagnostics Grid -->
    <div style="display: grid; grid-template-columns: 1.2fr 1fr; gap: 20px; margin-bottom: 24px;">
      <!-- Bottleneck Diagnostic Card -->
      <div class="glass-panel" style="margin-bottom: 0;">
        <div class="panel-header">
          <div>
            <h3 class="panel-title">⚠️ Real-time Bottleneck & Congestion Detector</h3>
            <p style="color: var(--text-secondary); font-size: 0.78rem; margin-top: 2px;">
              Continuous flow rate monitoring across aisles, pick stations, and dock doors.
            </p>
          </div>
        </div>

        <div style="display: flex; flex-direction: column; gap: 12px;">
          <!-- Bottleneck Item 1 -->
          <div style="background: rgba(245, 158, 11, 0.1); border-left: 4px solid #f59e0b; padding: 12px 14px; border-radius: var(--radius-sm);">
            <div style="display: flex; justify-content: space-between;">
              <strong style="color: #fbbf24; font-size: 0.85rem;">AISLE A HIGH PICK DENSITY CONGESTION</strong>
              <span class="badge badge-high">94% DENSITY</span>
            </div>
            <p style="font-size: 0.78rem; color: #cbd5e1; margin-top: 4px;">
              Fast-moving SKUs (NVMe SSDs & DDR5 RAM) concentrated in Bay A1. Recommending ABC slot rebalancing into Aisle B during night shift.
            </p>
          </div>

          <!-- Bottleneck Item 2 -->
          <div style="background: rgba(16, 185, 129, 0.1); border-left: 4px solid #10b981; padding: 12px 14px; border-radius: var(--radius-sm);">
            <div style="display: flex; justify-content: space-between;">
              <strong style="color: #34d399; font-size: 0.85rem;">PACKING BENCH THROUGHPUT</strong>
              <span class="badge badge-allocated">OPTIMAL (1.8m/box)</span>
            </div>
            <p style="font-size: 0.78rem; color: #cbd5e1; margin-top: 4px;">
              Automated 3D box calculation reduced void fill search delay by 42%. Zero backlog at Packing Bench 1.
            </p>
          </div>
        </div>
      </div>

      <!-- Stress-Testing & Shift Simulation Sandbox -->
      <div class="glass-panel" style="margin-bottom: 0; border-color: rgba(139, 92, 246, 0.3);">
        <div class="panel-header">
          <div>
            <h3 class="panel-title" style="color: #c084fc;">⚡ Scenario Stress-Test Sandbox</h3>
            <p style="color: var(--text-secondary); font-size: 0.78rem; margin-top: 2px;">
              Inject real-world anomalies to evaluate autonomous engine resilience.
            </p>
          </div>
        </div>

        <div style="display: flex; flex-direction: column; gap: 10px;">
          <button id="btn-trigger-surge" class="btn-action btn-primary" style="justify-content: center; padding: 10px;">
            <span>🔥 Inject "Black Friday Surge" (6 Rapid Orders)</span>
          </button>
          
          <button id="btn-trigger-anomaly" class="btn-action" style="justify-content: center; padding: 10px; border-color: rgba(239, 68, 68, 0.4); color: #f87171;">
            <span>💥 Trigger "Forklift Pallet Damage Anomaly"</span>
          </button>

          <button id="btn-trigger-step" class="btn-action" style="justify-content: center; padding: 10px; border-color: rgba(59, 130, 246, 0.4); color: #60a5fa;">
            <span>⏩ Step Simulation 1 Shift Tick Forward</span>
          </button>
        </div>
      </div>
    </div>

    <!-- Picker Productivity Leaderboard -->
    <div class="glass-panel">
      <div class="panel-header">
        <div>
          <h3 class="panel-title">🏆 Warehouse Picker Throughput Leaderboard</h3>
        </div>
      </div>

      <div class="table-container">
        <table class="nexus-table">
          <thead>
            <tr>
              <th>Operator</th>
              <th>Current Status</th>
              <th>Items Picked Today</th>
              <th>Avg Pick Speed</th>
              <th>Accuracy Rating</th>
            </tr>
          </thead>
          <tbody>
            ${pickers.map(p => `
              <tr>
                <td>
                  <strong style="color: #f1f5f9;">${p.name}</strong><br>
                  <small style="color: #94a3b8; font-family: var(--font-mono);">${p.id}</small>
                </td>
                <td><span class="badge badge-${p.status === 'PICKING' ? 'picking' : 'allocated'}">${p.status}</span></td>
                <td><strong style="font-family: var(--font-mono);">${p.items_picked_shift} units</strong></td>
                <td><span style="font-family: var(--font-mono); color: #34d399;">${p.avg_pick_time_sec}s / pick</span></td>
                <td><strong style="color: #38bdf8;">99.8%</strong></td>
              </tr>
            `).join('')}
          </tbody>
        </table>
      </div>
    </div>
  `;

  // Attach Stress-Test Handlers
  container.querySelector('#btn-trigger-surge').addEventListener('click', async () => {
    try {
      const res = await triggerSurgeSimulation();
      sound.playAlertWarning();
      showToast(`Black Friday Surge Injected (${res.created_order_ids.length} orders created)! Check Pipeline.`, 'warning');
    } catch (err) {
      showToast(err.message, 'danger');
    }
  });

  container.querySelector('#btn-trigger-anomaly').addEventListener('click', async () => {
    try {
      const res = await triggerAnomalySimulation();
      sound.playAlertWarning();
      showToast(`Pallet Damage Exception Triggered: ${res.exception.details}`, 'danger');
    } catch (err) {
      showToast(err.message, 'danger');
    }
  });

  container.querySelector('#btn-trigger-step').addEventListener('click', async () => {
    try {
      await triggerSimStep();
      sound.playScanSuccess();
      showToast('Shift progressed by 1 tick.', 'info');
    } catch (err) {
      showToast(err.message, 'danger');
    }
  });
}
