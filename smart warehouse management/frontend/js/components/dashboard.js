/**
 * Dashboard & Executive Command Center Component
 */

import { store } from '../state.js';

export function renderDashboard(container, switchTab) {
  const state = store.get();
  const metrics = state.metrics || {};
  const activeScenarios = state.scenarios.filter(s => s.status === 'ACTIVE');
  const activeExceptions = state.exceptions.filter(e => e.status !== 'AUTO_RESOLVED' && e.status !== 'MANUALLY_RESOLVED');

  // Pipeline Counts
  const counts = {
    pending: state.orders.filter(o => o.status === 'PENDING_ALLOCATION').length,
    allocated: state.orders.filter(o => o.status === 'ALLOCATED').length,
    wave: state.orders.filter(o => o.status === 'BATCH_WAVE_READY').length,
    picking: state.orders.filter(o => o.status === 'PICKING').length,
    packed: state.orders.filter(o => o.status === 'PACKED' || o.status === 'QA_PASSED').length,
    dispatch_ready: state.orders.filter(o => o.status === 'DISPATCH_READY').length,
    dispatched: state.orders.filter(o => o.status === 'DISPATCHED').length
  };

  container.innerHTML = `
    <!-- Top KPI Grid -->
    <div class="grid-cards">
      <div class="kpi-card">
        <div class="kpi-header">
          <span class="kpi-title">OTIF Fulfillment Rate</span>
          <span class="kpi-icon">🎯</span>
        </div>
        <div class="kpi-value" style="color: #34d399;">${metrics.otif_rate || 98.4}%</div>
        <div class="kpi-subtext">
          <span class="kpi-badge up">▲ +1.2%</span>
          <span>Target benchmark: 98.0%</span>
        </div>
      </div>

      <div class="kpi-card">
        <div class="kpi-header">
          <span class="kpi-title">Active Orders in Pipeline</span>
          <span class="kpi-icon">📦</span>
        </div>
        <div class="kpi-value">${state.orders.length}</div>
        <div class="kpi-subtext">
          <span class="kpi-badge up">${counts.dispatch_ready} Ready to Ship</span>
          <span>${counts.pending} Pending Alloc</span>
        </div>
      </div>

      <div class="kpi-card">
        <div class="kpi-header">
          <span class="kpi-title">Avg Cycle Time</span>
          <span class="kpi-icon">⚡</span>
        </div>
        <div class="kpi-value">${metrics.avg_cycle_time_mins || 34.2} <small style="font-size: 1rem;">min</small></div>
        <div class="kpi-subtext">
          <span class="kpi-badge up">▼ -4.5m</span>
          <span>Order receipt to dock staging</span>
        </div>
      </div>

      <div class="kpi-card">
        <div class="kpi-header">
          <span class="kpi-title">Decision Conflicts</span>
          <span class="kpi-icon">⚖️</span>
        </div>
        <div class="kpi-value" style="color: ${activeScenarios.length > 0 ? '#f87171' : '#34d399'};">
          ${activeScenarios.length} <small style="font-size: 1rem;">Active</small>
        </div>
        <div class="kpi-subtext">
          <span class="kpi-badge ${activeScenarios.length > 0 ? 'danger' : 'up'}">
            ${activeScenarios.length > 0 ? 'Action Required' : 'Optimal'}
          </span>
          <span>Autonomous resolver active</span>
        </div>
      </div>
    </div>

    <!-- Active Conflict Alert Banner (If Any) -->
    ${activeScenarios.length > 0 ? `
      <div class="conflict-alert-banner">
        <div class="conflict-info">
          <div class="conflict-icon">🚨</div>
          <div class="conflict-text">
            <h4>CRITICAL STOCK ALLOCATION CONFLICT DETECTED</h4>
            <p>${activeScenarios[0].trigger_reason}</p>
          </div>
        </div>
        <button id="btn-open-decision-hub" class="btn-action btn-ai">
          <span>⚖️ Resolve in Decision Hub</span>
        </button>
      </div>
    ` : ''}

    <!-- Order Fulfillment Pipeline Funnel -->
    <div class="glass-panel">
      <div class="panel-header">
        <div class="panel-title">
          <span>🔄</span>
          <span>Live Order Fulfillment Lifecycle Pipeline</span>
        </div>
        <button class="btn-action" id="btn-create-order-dash">
          <span>+ Create Test Order</span>
        </button>
      </div>

      <div class="pipeline-funnel">
        <div class="pipeline-step ${counts.pending > 0 ? 'active' : ''}">
          <div class="step-label">1. Ingested</div>
          <div class="step-count">${counts.pending}</div>
          <small style="font-size: 0.65rem; color: #94a3b8;">Pending Alloc</small>
        </div>
        <div class="pipeline-step ${counts.allocated > 0 ? 'active' : ''}">
          <div class="step-label">2. Allocated</div>
          <div class="step-count">${counts.allocated}</div>
          <small style="font-size: 0.65rem; color: #94a3b8;">FEFO Verified</small>
        </div>
        <div class="pipeline-step ${counts.wave > 0 ? 'active' : ''}">
          <div class="step-label">3. Wave Batch</div>
          <div class="step-count">${counts.wave}</div>
          <small style="font-size: 0.65rem; color: #94a3b8;">TSP Optimized</small>
        </div>
        <div class="pipeline-step ${counts.picking > 0 ? 'active' : ''}">
          <div class="step-label">4. Picking</div>
          <div class="step-count">${counts.picking}</div>
          <small style="font-size: 0.65rem; color: #94a3b8;">Worker Terminal</small>
        </div>
        <div class="pipeline-step ${counts.packed > 0 ? 'active' : ''}">
          <div class="step-label">5. Packed & QA</div>
          <div class="step-count">${counts.packed}</div>
          <small style="font-size: 0.65rem; color: #94a3b8;">3D Box Selected</small>
        </div>
        <div class="pipeline-step ${counts.dispatch_ready > 0 ? 'active' : ''}">
          <div class="step-label">6. Dock Staged</div>
          <div class="step-count">${counts.dispatch_ready}</div>
          <small style="font-size: 0.65rem; color: #94a3b8;">Gate Loading</small>
        </div>
        <div class="pipeline-step ${counts.dispatched > 0 ? 'active' : ''}">
          <div class="step-label">7. Dispatched</div>
          <div class="step-count">${counts.dispatched}</div>
          <small style="font-size: 0.65rem; color: #94a3b8;">Carrier In-Transit</small>
        </div>
      </div>
    </div>

    <!-- Two-Column Operations View -->
    <div style="display: grid; grid-template-columns: 1.2fr 1fr; gap: 24px;">
      <!-- Active Orders Feed -->
      <div class="glass-panel" style="margin-bottom: 0;">
        <div class="panel-header">
          <div class="panel-title">
            <span>📋</span>
            <span>Priority Order Queue</span>
          </div>
          <button class="btn-action" id="btn-view-all-orders">View All →</button>
        </div>
        
        <div class="table-container">
          <table class="nexus-table">
            <thead>
              <tr>
                <th>Order ID</th>
                <th>Customer</th>
                <th>Priority</th>
                <th>Items</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              ${state.orders.slice(0, 5).map(o => `
                <tr>
                  <td><strong style="font-family: var(--font-mono); color: #60a5fa;">${o.order_id}</strong></td>
                  <td>
                    <div style="font-weight: 600; color: #f1f5f9;">${o.customer_name}</div>
                    <small style="color: #94a3b8; font-size: 0.72rem;">${o.destination_city}</small>
                  </td>
                  <td>
                    <span class="badge badge-${o.priority_tier.toLowerCase()}">
                      ${o.priority_tier} (${o.priority_score.toFixed(0)})
                    </span>
                  </td>
                  <td>${o.items.length} line(s)</td>
                  <td>
                    <span class="badge badge-status badge-${getStatusClass(o.status)}">
                      ${formatStatus(o.status)}
                    </span>
                  </td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
      </div>

      <!-- Live Warehouse Event Stream & Audit Log -->
      <div class="glass-panel" style="margin-bottom: 0;">
        <div class="panel-header">
          <div class="panel-title">
            <span>📡</span>
            <span>Real-time Audit & Telemetry Stream</span>
          </div>
          <span style="font-size: 0.72rem; color: var(--text-muted); font-family: var(--font-mono);">
            LIVE FEED
          </span>
        </div>

        <div style="display: flex; flex-direction: column; gap: 10px; max-height: 280px; overflow-y: auto;">
          ${state.logs.slice(0, 10).map(log => `
            <div style="padding: 8px 12px; background: rgba(0,0,0,0.25); border-left: 3px solid ${getLogColor(log.level)}; border-radius: var(--radius-sm); font-size: 0.8rem;">
              <div style="display: flex; justify-content: space-between; margin-bottom: 3px;">
                <span style="font-weight: 700; font-family: var(--font-mono); color: ${getLogColor(log.level)};">${log.category}</span>
                <span style="color: var(--text-muted); font-family: var(--font-mono); font-size: 0.7rem;">${log.timestamp}</span>
              </div>
              <div style="color: var(--text-primary);">${log.message}</div>
            </div>
          `).join('')}
        </div>
      </div>
    </div>
  `;

  // Event Listeners
  const btnDecision = container.querySelector('#btn-open-decision-hub');
  if (btnDecision) {
    btnDecision.addEventListener('click', () => switchTab('decisions'));
  }

  const btnAllOrders = container.querySelector('#btn-view-all-orders');
  if (btnAllOrders) {
    btnAllOrders.addEventListener('click', () => switchTab('orders'));
  }

  const btnCreate = container.querySelector('#btn-create-order-dash');
  if (btnCreate) {
    btnCreate.addEventListener('click', () => switchTab('orders', { openCreateModal: true }));
  }
}

function getStatusClass(status) {
  if (status === 'ALLOCATED') return 'allocated';
  if (status === 'PENDING_ALLOCATION') return 'pending';
  if (status === 'BATCH_WAVE_READY') return 'wave';
  if (status === 'PICKING') return 'picking';
  if (status === 'DISPATCH_READY' || status === 'DISPATCHED') return 'dispatched';
  return 'exception';
}

function formatStatus(status) {
  return status.replace(/_/g, ' ');
}

function getLogColor(level) {
  if (level === 'SUCCESS') return '#10b981';
  if (level === 'WARNING') return '#f59e0b';
  if (level === 'DANGER' || level === 'ERROR') return '#ef4444';
  return '#3b82f6';
}
