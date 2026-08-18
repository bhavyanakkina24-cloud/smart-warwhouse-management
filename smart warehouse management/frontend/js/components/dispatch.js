/**
 * Dispatch, Loading Docks & Carrier Tracking Component
 */

import { store, showToast } from '../state.js';
import { shipDock } from '../api.js';
import { sound } from '../sound.js';

export function renderDispatch(container) {
  const state = store.get();
  const docks = state.docks || [];
  const stagedOrders = state.orders.filter(o => o.status === 'DISPATCH_READY');

  container.innerHTML = `
    <!-- Top Docks Visualizer -->
    <div class="glass-panel" style="margin-bottom: 20px;">
      <div class="panel-header">
        <div>
          <h3 class="panel-title">🚚 Outbound Loading Docks & Carrier Gate Management</h3>
          <p style="color: var(--text-secondary); font-size: 0.8rem; margin-top: 4px;">
            Real-time dock capacity, carrier SLA countdowns, and automated departure manifest generation.
          </p>
        </div>
      </div>

      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px;">
        ${docks.map(dock => `
          <div style="background: rgba(0,0,0,0.35); border: 1px solid var(--border-subtle); border-radius: var(--radius-lg); padding: 18px; position: relative;">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 10px;">
              <div>
                <span class="badge badge-wave" style="margin-bottom: 4px;">${dock.dock_id}</span>
                <div style="font-family: var(--font-heading); font-size: 1.1rem; font-weight: 700; color: #f1f5f9;">
                  ${dock.carrier_name}
                </div>
              </div>
              <span class="badge badge-${dock.status === 'LOADING' ? 'allocated' : 'dispatched'}">
                ${dock.status}
              </span>
            </div>

            <!-- Capacity Progress Bar -->
            <div style="margin: 14px 0;">
              <div style="display: flex; justify-content: space-between; font-size: 0.75rem; color: #94a3b8; margin-bottom: 4px;">
                <span>Truck Capacity</span>
                <span style="font-family: var(--font-mono); font-weight: 700; color: #f1f5f9;">
                  ${dock.current_packages} / ${dock.max_capacity_packages} parcels
                </span>
              </div>
              <div style="background: rgba(255,255,255,0.06); height: 8px; border-radius: 4px; overflow: hidden;">
                <div style="background: ${dock.current_packages >= dock.max_capacity_packages * 0.8 ? '#f59e0b' : '#3b82f6'}; width: ${(dock.current_packages / dock.max_capacity_packages) * 100}%; height: 100%;"></div>
              </div>
            </div>

            <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 14px;">
              <div style="font-size: 0.75rem; color: #94a3b8;">
                Next Departure: <strong style="color: #fbbf24; font-family: var(--font-mono);">${dock.next_departure}</strong>
              </div>
              <button class="btn-action btn-primary btn-ship-dock" data-dock-id="${dock.dock_id}" style="padding: 6px 12px; font-size: 0.78rem;">
                <span>🚀 Dispatch Truck</span>
              </button>
            </div>
          </div>
        `).join('')}
      </div>
    </div>

    <!-- Ready to Ship Orders Ledger -->
    <div class="glass-panel">
      <div class="panel-header">
        <div>
          <h3 class="panel-title">📦 Dock Staging Area (${stagedOrders.length} Parcels Ready)</h3>
        </div>
      </div>

      <div class="table-container">
        <table class="nexus-table">
          <thead>
            <tr>
              <th>Order ID</th>
              <th>Customer & City</th>
              <th>Assigned Gate</th>
              <th>Carrier & Tracking</th>
              <th>Package Volumetrics</th>
              <th>SLA Status</th>
            </tr>
          </thead>
          <tbody>
            ${stagedOrders.map(o => `
              <tr>
                <td><strong style="font-family: var(--font-mono); color: #60a5fa;">${o.order_id}</strong></td>
                <td>
                  <div style="font-weight: 600; color: #f1f5f9;">${o.customer_name}</div>
                  <small style="color: #94a3b8;">${o.destination_city}</small>
                </td>
                <td><span class="badge badge-wave">${o.dock_assigned || 'DOCK-1'}</span></td>
                <td>
                  <div style="font-family: var(--font-mono); font-size: 0.8rem;">
                    <strong>${o.carrier || 'FedEx Express'}</strong><br>
                    <small style="color: #34d399;">${o.tracking_number || 'TRK-PENDING'}</small>
                  </div>
                </td>
                <td>
                  <div style="font-size: 0.78rem; font-family: var(--font-mono);">
                    Box: ${o.box_recommendation ? o.box_recommendation.box_type : 'BOX-M'}<br>
                    Weight: ${o.total_weight_kg} kg
                  </div>
                </td>
                <td><span class="badge badge-allocated">ON SCHEDULE</span></td>
              </tr>
            `).join('')}
            ${stagedOrders.length === 0 ? `
              <tr>
                <td colspan="6" style="text-align: center; color: #64748b; padding: 24px;">No parcels currently staged at loading docks.</td>
              </tr>
            ` : ''}
          </tbody>
        </table>
      </div>
    </div>
  `;

  // Attach Ship Dock Click Handlers
  container.querySelectorAll('.btn-ship-dock').forEach(btn => {
    btn.addEventListener('click', async (e) => {
      const dockId = e.currentTarget.getAttribute('data-dock-id');
      try {
        const res = await shipDock(dockId);
        sound.playDecisionApproved();
        showToast(`Carrier truck dispatched from ${dockId} (${res.shipped_packages} parcels in-transit)!`, 'success');
      } catch (err) {
        showToast(err.message, 'danger');
      }
    });
  });
}
