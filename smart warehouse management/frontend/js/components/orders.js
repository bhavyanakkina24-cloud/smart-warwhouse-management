/**
 * Order Management & Prioritization Component
 */

import { store, showToast } from '../state.js';
import { createOrder, createWave } from '../api.js';
import { sound } from '../sound.js';

export function renderOrders(container, options = {}) {
  const state = store.get();
  let currentFilter = 'ALL';

  function renderTable(filter) {
    let filtered = state.orders;
    if (filter !== 'ALL') {
      if (filter === 'CRITICAL') filtered = state.orders.filter(o => o.priority_tier === 'CRITICAL');
      else if (filter === 'ALLOCATED') filtered = state.orders.filter(o => o.status === 'ALLOCATED');
      else if (filter === 'PENDING') filtered = state.orders.filter(o => o.status === 'PENDING_ALLOCATION');
      else if (filter === 'PICKING') filtered = state.orders.filter(o => o.status === 'PICKING' || o.status === 'BATCH_WAVE_READY');
      else if (filter === 'DISPATCH_READY') filtered = state.orders.filter(o => o.status === 'DISPATCH_READY' || o.status === 'DISPATCHED');
    }

    const tbody = container.querySelector('#orders-tbody');
    if (!tbody) return;

    tbody.innerHTML = filtered.map(o => `
      <tr>
        <td>
          <strong style="font-family: var(--font-mono); color: #60a5fa;">${o.order_id}</strong>
          ${o.preempted_from_order_id ? `<br><small style="color: #c084fc; font-size: 0.7rem;">⚡ Preempted from ${o.preempted_from_order_id}</small>` : ''}
          ${o.is_backordered ? `<br><small style="color: #fbbf24; font-size: 0.7rem;">📦 Backorder: ${o.backorder_qty} units</small>` : ''}
        </td>
        <td>
          <div style="font-weight: 600; color: #f1f5f9;">${o.customer_name}</div>
          <small style="color: #94a3b8; font-size: 0.72rem;">${o.destination_city} • ${o.shipping_method}</small>
        </td>
        <td>
          <span class="badge badge-${o.priority_tier.toLowerCase()}">
            ${o.priority_tier} (${o.priority_score.toFixed(0)})
          </span>
          <br>
          <small style="color: #94a3b8; font-size: 0.7rem; font-family: var(--font-mono);">
            SLA: ${formatSLA(o.sla_deadline)}
          </small>
        </td>
        <td>
          <div style="font-family: var(--font-mono); font-size: 0.8rem;">
            ${o.items.map(i => `
              <div>• ${i.quantity_allocated}/${i.quantity_requested}x <strong>${i.sku_code}</strong> <small style="color: #94a3b8;">(${i.assigned_bin_id || 'No Bin'})</small></div>
            `).join('')}
          </div>
        </td>
        <td>
          <span class="badge badge-status badge-${getStatusClass(o.status)}">
            ${o.status.replace(/_/g, ' ')}
          </span>
        </td>
        <td>
          <strong style="font-family: var(--font-mono);">$${o.total_value.toFixed(2)}</strong>
        </td>
        <td>
          ${o.status === 'ALLOCATED' ? `
            <button class="btn-action btn-wave-single" data-order-id="${o.order_id}" style="padding: 4px 8px; font-size: 0.75rem;">
              <span>⚡ Pick Wave</span>
            </button>
          ` : o.status === 'DISPATCH_READY' ? `
            <span style="color: #34d399; font-size: 0.75rem; font-family: var(--font-mono);">✅ Dock Staged</span>
          ` : `
            <span style="color: #64748b; font-size: 0.75rem;">—</span>
          `}
        </td>
      </tr>
    `).join('');

    // Attach single wave click handlers
    container.querySelectorAll('.btn-wave-single').forEach(btn => {
      btn.addEventListener('click', async (e) => {
        const orderId = e.currentTarget.getAttribute('data-order-id');
        try {
          await createWave([orderId], 'pkr-2');
          sound.playScanSuccess();
          showToast(`Pick Wave created for Order ${orderId}`, 'success');
        } catch (err) {
          showToast(err.message, 'danger');
        }
      });
    });
  }

  container.innerHTML = `
    <div class="glass-panel">
      <div class="panel-header">
        <div>
          <h3 class="panel-title">🛒 Smart Order Ledger & Prioritization Matrix</h3>
          <p style="color: var(--text-secondary); font-size: 0.8rem; margin-top: 4px;">
            Dynamic scoring based on SLA deadlines, Enterprise VIP tiers, and real-time stock allocation.
          </p>
        </div>
        <div style="display: flex; gap: 10px;">
          <button class="btn-action" id="btn-batch-wave-all">
            <span>⚡ Batch All Allocated Waves</span>
          </button>
          <button class="btn-action btn-primary" id="btn-open-create-order-modal">
            <span>+ Create New Order</span>
          </button>
        </div>
      </div>

      <!-- Filter Tabs -->
      <div style="display: flex; gap: 8px; margin-bottom: 18px; border-bottom: 1px solid var(--border-subtle); padding-bottom: 12px;">
        <button class="sim-btn active filter-tab" data-filter="ALL">All (${state.orders.length})</button>
        <button class="sim-btn filter-tab" data-filter="CRITICAL">Critical SLA</button>
        <button class="sim-btn filter-tab" data-filter="ALLOCATED">Allocated</button>
        <button class="sim-btn filter-tab" data-filter="PENDING">Pending Allocation</button>
        <button class="sim-btn filter-tab" data-filter="PICKING">In Picking</button>
        <button class="sim-btn filter-tab" data-filter="DISPATCH_READY">Dock Staged</button>
      </div>

      <div class="table-container">
        <table class="nexus-table">
          <thead>
            <tr>
              <th>Order ID</th>
              <th>Customer & Shipping</th>
              <th>Priority & SLA</th>
              <th>Line Items (Alloc / Req)</th>
              <th>Status</th>
              <th>Value</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody id="orders-tbody">
            <!-- Rendered dynamically -->
          </tbody>
        </table>
      </div>
    </div>

    <!-- Create Order Modal -->
    <div id="create-order-modal" class="modal-overlay">
      <div class="modal-card">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 18px;">
          <h3 style="font-family: var(--font-heading); font-size: 1.15rem;">➕ Ingest New Warehouse Order</h3>
          <button id="btn-close-modal" style="background: transparent; border: none; color: #94a3b8; font-size: 1.2rem; cursor: pointer;">✕</button>
        </div>

        <form id="create-order-form">
          <div class="form-group">
            <label>Customer / Enterprise Account</label>
            <input type="text" id="inp-customer-name" class="form-control" placeholder="e.g. Tesla Energy Systems" required value="Tesla Energy Systems">
          </div>

          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px;">
            <div class="form-group">
              <label>Customer Tier</label>
              <select id="inp-customer-tier" class="form-control">
                <option value="ENTERPRISE_VIP">Enterprise VIP (Highest Weight)</option>
                <option value="PRIORITY">Priority Partner</option>
                <option value="STANDARD" selected>Standard Customer</option>
              </select>
            </div>
            <div class="form-group">
              <label>Shipping Method</label>
              <select id="inp-shipping-method" class="form-control">
                <option value="EXPRESS_SAME_DAY">Express Same-Day Air</option>
                <option value="EXPRESS_NEXT_DAY">Express Next-Day</option>
                <option value="STANDARD_GROUND" selected>Standard Ground</option>
                <option value="FREIGHT">Freight Pallet</option>
              </select>
            </div>
          </div>

          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px;">
            <div class="form-group">
              <label>Destination Hub</label>
              <input type="text" id="inp-destination" class="form-control" value="San Francisco, CA" required>
            </div>
            <div class="form-group">
              <label>SLA Delivery Window (Hours)</label>
              <input type="number" id="inp-sla-hours" class="form-control" value="4" min="1" max="168" required>
            </div>
          </div>

          <div class="form-group">
            <label>Select Product SKU</label>
            <select id="inp-sku-select" class="form-control">
              ${state.skus.map(s => `
                <option value="${s.id}">
                  ${s.sku_code} - ${s.name} ($${s.unit_price}) [Avail: ${s.available_stock} units]
                </option>
              `).join('')}
            </select>
          </div>

          <div class="form-group">
            <label>Quantity Requested</label>
            <input type="number" id="inp-quantity" class="form-control" value="4" min="1" max="100" required>
          </div>

          <div style="display: flex; justify-content: flex-end; gap: 12px; margin-top: 24px;">
            <button type="button" id="btn-cancel-modal" class="btn-action">Cancel</button>
            <button type="submit" class="btn-action btn-primary">Score & Ingest Order</button>
          </div>
        </form>
      </div>
    </div>
  `;

  renderTable(currentFilter);

  // Filter Buttons
  container.querySelectorAll('.filter-tab').forEach(btn => {
    btn.addEventListener('click', (e) => {
      container.querySelectorAll('.filter-tab').forEach(b => b.classList.remove('active'));
      e.currentTarget.classList.add('active');
      currentFilter = e.currentTarget.getAttribute('data-filter');
      renderTable(currentFilter);
    });
  });

  // Modal Open/Close
  const modal = container.querySelector('#create-order-modal');
  const btnOpenModal = container.querySelector('#btn-open-create-order-modal');
  const btnCloseModal = container.querySelector('#btn-close-modal');
  const btnCancelModal = container.querySelector('#btn-cancel-modal');

  function openModal() { modal.classList.add('open'); }
  function closeModal() { modal.classList.remove('open'); }

  btnOpenModal.addEventListener('click', openModal);
  btnCloseModal.addEventListener('click', closeModal);
  btnCancelModal.addEventListener('click', closeModal);

  if (options.openCreateModal) {
    openModal();
  }

  // Form Submit
  const form = container.querySelector('#create-order-form');
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const skuId = container.querySelector('#inp-sku-select').value;
    const quantity = parseInt(container.querySelector('#inp-quantity').value, 10);

    const payload = {
      customer_name: container.querySelector('#inp-customer-name').value,
      customer_tier: container.querySelector('#inp-customer-tier').value,
      shipping_method: container.querySelector('#inp-shipping-method').value,
      destination_city: container.querySelector('#inp-destination').value,
      sla_hours: parseFloat(container.querySelector('#inp-sla-hours').value),
      items: [{ sku_id: skuId, quantity: quantity }]
    };

    try {
      const res = await createOrder(payload);
      sound.playScanSuccess();
      closeModal();
      showToast(`Order ${res.order.order_id} created (${res.order.priority_tier} priority score: ${res.order.priority_score.toFixed(0)})`, 'success');
      renderTable(currentFilter);
    } catch (err) {
      showToast(err.message, 'danger');
    }
  });

  // Batch Wave All Allocated
  const btnBatchAll = container.querySelector('#btn-batch-wave-all');
  btnBatchAll.addEventListener('click', async () => {
    const allocatedOrders = state.orders.filter(o => o.status === 'ALLOCATED').map(o => o.order_id);
    if (allocatedOrders.length === 0) {
      showToast('No allocated orders available to batch into a wave.', 'warning');
      return;
    }
    try {
      const res = await createWave(allocatedOrders, 'pkr-2');
      sound.playScanSuccess();
      showToast(`Optimized Wave ${res.wave.wave_id} created for ${allocatedOrders.length} orders!`, 'success');
    } catch (err) {
      showToast(err.message, 'danger');
    }
  });
}

function formatSLA(isoString) {
  try {
    const diffHours = (new Date(isoString) - new Date()) / (1000 * 3600);
    if (diffHours < 0) return 'BREACHED';
    if (diffHours < 2) return `⚡ ${diffHours.toFixed(1)}h remaining`;
    return `${diffHours.toFixed(1)}h`;
  } catch (e) {
    return '24h';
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
