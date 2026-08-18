/**
 * Inventory, Batches & Replenishment Component
 */

import { store, showToast } from '../state.js';
import { sound } from '../sound.js';

export function renderInventory(container) {
  const state = store.get();
  const replenishAlerts = state.replenish_alerts || [];

  container.innerHTML = `
    <!-- Top Low Stock Alerts Banner (if any) -->
    ${replenishAlerts.length > 0 ? `
      <div class="glass-panel" style="border-color: rgba(245, 158, 11, 0.4); background: rgba(245, 158, 11, 0.08); margin-bottom: 20px;">
        <div class="panel-header" style="margin-bottom: 10px;">
          <div class="panel-title" style="color: #fbbf24;">
            <span>⚠️</span>
            <span>Predictive Reorder Point (ROP) & Safety Stock Alerts (${replenishAlerts.length} SKUs)</span>
          </div>
        </div>
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 12px;">
          ${replenishAlerts.map(alert => `
            <div style="background: rgba(0,0,0,0.3); padding: 12px 14px; border-radius: var(--radius-md); border: 1px solid rgba(245, 158, 11, 0.2);">
              <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
                <strong style="color: #f1f5f9; font-size: 0.85rem;">${alert.name}</strong>
                <span class="badge ${alert.urgency.includes('CRITICAL') ? 'badge-critical' : 'badge-high'}">${alert.days_of_supply}d Supply</span>
              </div>
              <div style="font-size: 0.75rem; color: #94a3b8; font-family: var(--font-mono); margin-bottom: 8px;">
                Avail: ${alert.available_stock} | ROP: ${alert.reorder_point} | Safety Buffer: ${alert.safety_stock}
              </div>
              <button class="btn-action btn-primary btn-quick-po" data-sku-code="${alert.sku_code}" style="padding: 4px 8px; font-size: 0.72rem; width: 100%; justify-content: center;">
                <span>📦 Create PO for +${alert.recommended_po_qty} Units (Est. $${alert.supplier_cost_est})</span>
              </button>
            </div>
          `).join('')}
        </div>
      </div>
    ` : ''}

    <!-- Main Inventory Ledger -->
    <div class="glass-panel">
      <div class="panel-header">
        <div>
          <h3 class="panel-title">📦 Real-time SKU Catalog & Multi-Bin Batch Tracker</h3>
          <p style="color: var(--text-secondary); font-size: 0.8rem; margin-top: 4px;">
            FEFO (First-Expired-First-Out) batch control, quarantine tracking, and environmental zone allocation.
          </p>
        </div>
      </div>

      <div class="table-container">
        <table class="nexus-table">
          <thead>
            <tr>
              <th>SKU Code</th>
              <th>Product Name</th>
              <th>Category & Zone</th>
              <th>Stock (Total / Avail / Quarantined)</th>
              <th>ROP & Safety</th>
              <th>Batches (FEFO Expiry)</th>
              <th>Unit Price</th>
            </tr>
          </thead>
          <tbody>
            ${state.skus.map(sku => `
              <tr>
                <td><strong style="font-family: var(--font-mono); color: #60a5fa;">${sku.sku_code}</strong></td>
                <td>
                  <div style="font-weight: 600; color: #f1f5f9;">${sku.name}</div>
                  ${sku.requires_cold_storage ? '<small style="color: #06b6d4;">❄️ Cold Chain (<4°C)</small>' : ''}
                  ${sku.is_hazmat ? '<small style="color: #f59e0b;">⚠️ Hazmat / Secured</small>' : ''}
                </td>
                <td>
                  <span style="font-size: 0.75rem; color: #cbd5e1;">${sku.category}</span><br>
                  <span class="badge badge-low" style="margin-top: 2px;">${sku.zone_preference}</span>
                </td>
                <td>
                  <div style="font-family: var(--font-mono); font-size: 0.82rem;">
                    <strong>${sku.total_stock}</strong> total / 
                    <span style="color: #34d399;">${sku.available_stock} avail</span> / 
                    <span style="color: ${sku.quarantine_stock > 0 ? '#f87171' : '#64748b'};">${sku.quarantine_stock} quarantined</span>
                  </div>
                  <div style="background: rgba(255,255,255,0.06); height: 4px; border-radius: 2px; margin-top: 6px; overflow: hidden; width: 100px;">
                    <div style="background: ${sku.available_stock <= sku.safety_stock ? '#ef4444' : '#3b82f6'}; width: ${Math.min(100, (sku.available_stock / sku.total_stock) * 100)}%; height: 100%;"></div>
                  </div>
                </td>
                <td>
                  <div style="font-family: var(--font-mono); font-size: 0.78rem;">
                    ROP: <strong>${sku.reorder_point}</strong><br>
                    Safety: ${sku.safety_stock}
                  </div>
                </td>
                <td>
                  <div style="font-size: 0.75rem; font-family: var(--font-mono);">
                    ${sku.batches && sku.batches.length > 0 ? sku.batches.map(b => `
                      <div>🏷️ ${b.batch_number} (${b.quantity}u) - Exp: <span style="color: #fbbf24;">${b.expiry_date}</span></div>
                    `).join('') : '<span style="color: #64748b;">No active batches</span>'}
                  </div>
                </td>
                <td>
                  <strong style="font-family: var(--font-mono);">$${sku.unit_price.toFixed(2)}</strong>
                </td>
              </tr>
            `).join('')}
          </tbody>
        </table>
      </div>
    </div>
  `;

  // Quick PO Buttons
  container.querySelectorAll('.btn-quick-po').forEach(btn => {
    btn.addEventListener('click', (e) => {
      const skuCode = e.currentTarget.getAttribute('data-sku-code');
      sound.playScanSuccess();
      showToast(`Supplier Purchase Order PO-${Math.floor(Math.random()*89999+10000)} generated for ${skuCode}! Lead time countdown active.`, 'success');
    });
  });
}
