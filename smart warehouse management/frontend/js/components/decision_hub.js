/**
 * Autonomous Decision & Conflict Resolution Hub (The Hackathon Competitive Showcase)
 */

import { store, showToast } from '../state.js';
import { resolveDecision, resetSimulation } from '../api.js';
import { sound } from '../sound.js';

export function renderDecisionHub(container) {
  const state = store.get();
  const scenarios = state.scenarios || [];
  const activeScenario = scenarios.find(s => s.status === 'ACTIVE') || scenarios[0];

  if (!activeScenario) {
    container.innerHTML = `
      <div class="glass-panel" style="text-align: center; padding: 48px 24px;">
        <div style="font-size: 3rem; margin-bottom: 16px;">✨</div>
        <h3 style="font-family: var(--font-heading); font-size: 1.3rem;">All Stock Conflicts Resolved</h3>
        <p style="color: var(--text-secondary); margin: 8px 0 24px;">Warehouse operations are running with zero inventory bottlenecks.</p>
        <button id="btn-reset-scenario" class="btn-action btn-ai" style="margin: 0 auto;">
          <span>⚡ Reset Benchmark Conflict Scenario</span>
        </button>
      </div>
    `;

    container.querySelector('#btn-reset-scenario').addEventListener('click', async () => {
      await resetSimulation();
      showToast('Benchmark scenario reset!', 'info');
    });
    return;
  }

  const urgentOrder = state.orders.find(o => o.order_id === activeScenario.urgent_order_id);
  const compOrder = state.orders.find(o => o.order_id === activeScenario.competing_order_id);

  container.innerHTML = `
    <!-- Hub Header -->
    <div class="glass-panel" style="margin-bottom: 20px; border-color: rgba(139, 92, 246, 0.4); background: linear-gradient(135deg, rgba(139, 92, 246, 0.12), rgba(17, 25, 45, 0.85));">
      <div class="panel-header" style="margin-bottom: 8px;">
        <div>
          <h3 class="panel-title" style="color: #c084fc;">
            <span>🧠</span>
            <span>Autonomous Decision Engine & Stock Contention Resolver</span>
          </h3>
          <p style="color: var(--text-secondary); font-size: 0.82rem; margin-top: 4px;">
            Real-time algorithmic decision-making for order prioritization, stock preemption, and edge-case exceptions.
          </p>
        </div>
        <button id="btn-reset-conflict" class="btn-action" style="font-size: 0.75rem;">
          <span>🔄 Reset Scenario</span>
        </button>
      </div>
    </div>

    <!-- Active Contention Showcase Grid -->
    <div class="decision-showcase-grid">
      <!-- Left: Conflict Context & Order Dilemma -->
      <div class="scenario-card-active">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px;">
          <span class="badge badge-critical">CRITICAL ALLOCATION CONFLICT</span>
          <span style="font-family: var(--font-mono); font-size: 0.75rem; color: #fca5a5;">
            ${activeScenario.scenario_id}
          </span>
        </div>

        <h3 style="font-family: var(--font-heading); font-size: 1.15rem; color: #f1f5f9; margin-bottom: 8px;">
          ${activeScenario.title}
        </h3>
        <p style="font-size: 0.85rem; color: var(--text-secondary); line-height: 1.5; margin-bottom: 18px;">
          ${activeScenario.trigger_reason}
        </p>

        <!-- Visual Stock Allocation Breakdown -->
        <div style="background: rgba(0,0,0,0.35); padding: 14px; border-radius: var(--radius-md); border: 1px solid var(--border-subtle); margin-bottom: 18px;">
          <div style="display: flex; justify-content: space-between; font-size: 0.8rem; margin-bottom: 6px;">
            <span>Target SKU: <strong>${activeScenario.product_name}</strong></span>
            <span style="font-family: var(--font-mono); color: #60a5fa;">${activeScenario.sku_code}</span>
          </div>

          <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; text-align: center; margin-top: 10px;">
            <div style="background: rgba(239, 68, 68, 0.15); padding: 8px; border-radius: var(--radius-sm); border: 1px solid rgba(239, 68, 68, 0.3);">
              <small style="color: #fca5a5; font-size: 0.68rem;">URGENT NEED</small>
              <div style="font-family: var(--font-mono); font-size: 1.1rem; font-weight: 700; color: #f87171;">${activeScenario.required_qty} units</div>
            </div>
            <div style="background: rgba(59, 130, 246, 0.15); padding: 8px; border-radius: var(--radius-sm); border: 1px solid rgba(59, 130, 246, 0.3);">
              <small style="color: #93c5fd; font-size: 0.68rem;">UNALLOCATED</small>
              <div style="font-family: var(--font-mono); font-size: 1.1rem; font-weight: 700; color: #60a5fa;">${activeScenario.available_qty} units</div>
            </div>
            <div style="background: rgba(245, 158, 11, 0.15); padding: 8px; border-radius: var(--radius-sm); border: 1px solid rgba(245, 158, 11, 0.3);">
              <small style="color: #fde68a; font-size: 0.68rem;">SHORTFALL DEFICIT</small>
              <div style="font-family: var(--font-mono); font-size: 1.1rem; font-weight: 700; color: #fbbf24;">${activeScenario.shortfall_qty} units</div>
            </div>
          </div>
        </div>

        <!-- Competing Orders Comparison Card -->
        <div style="display: flex; flex-direction: column; gap: 10px;">
          <!-- Urgent Order Profile -->
          <div style="background: rgba(239, 68, 68, 0.1); border-left: 4px solid #ef4444; padding: 10px 14px; border-radius: var(--radius-sm);">
            <div style="display: flex; justify-content: space-between;">
              <strong style="color: #f87171; font-size: 0.85rem;">🔴 Urgent: ${urgentOrder ? urgentOrder.order_id : activeScenario.urgent_order_id}</strong>
              <span class="badge badge-critical">${urgentOrder ? urgentOrder.customer_tier : 'VIP'}</span>
            </div>
            <div style="font-size: 0.78rem; color: #e2e8f0; margin-top: 4px;">
              ${urgentOrder ? urgentOrder.customer_name : 'Enterprise VIP'} • SLA: <strong>2.0 hours</strong> • $1,499.90
            </div>
          </div>

          <!-- Competing Low Priority Order Profile -->
          ${compOrder ? `
            <div style="background: rgba(100, 116, 139, 0.15); border-left: 4px solid #64748b; padding: 10px 14px; border-radius: var(--radius-sm);">
              <div style="display: flex; justify-content: space-between;">
                <strong style="color: #94a3b8; font-size: 0.85rem;">⚪ Competing: ${compOrder.order_id}</strong>
                <span class="badge badge-low">${compOrder.customer_tier}</span>
              </div>
              <div style="font-size: 0.78rem; color: #cbd5e1; margin-top: 4px;">
                ${compOrder.customer_name} • SLA: <strong>48.0 hours</strong> • Holds 5 allocated units
              </div>
            </div>
          ` : ''}
        </div>
      </div>

      <!-- Right: AI Decision Strategy Matrix -->
      <div class="strategy-cards-container">
        <h4 style="font-family: var(--font-heading); font-size: 1rem; color: var(--text-primary); margin-bottom: 2px;">
          Select Autonomous Resolution Strategy:
        </h4>

        ${activeScenario.options.map(opt => `
          <div class="strategy-card ${opt.recommended ? 'recommended' : ''}" data-strategy-id="${opt.strategy_id}">
            <div class="strategy-header">
              <div>
                ${opt.recommended ? `<span class="badge badge-wave" style="margin-bottom: 6px; display: inline-block;">⭐ RECOMMENDED BY DECISION ENGINE</span>` : ''}
                <div class="strategy-title">${opt.title}</div>
              </div>
              <div class="strategy-confidence">${opt.confidence_score}% Confidence</div>
            </div>

            <p style="font-size: 0.82rem; color: var(--text-secondary); line-height: 1.4; margin-bottom: 10px;">
              ${opt.description}
            </p>

            <!-- Metrics Trade-off Grid -->
            <div class="strategy-metrics">
              <div class="metric-item">
                <div class="metric-label">Customer Satisfaction</div>
                <div class="metric-val" style="color: #34d399;">${opt.customer_satisfaction_impact}</div>
              </div>
              <div class="metric-item">
                <div class="metric-label">Cost Impact</div>
                <div class="metric-val" style="color: ${opt.cost_impact_usd > 50 ? '#f87171' : '#60a5fa'};">+$${opt.cost_impact_usd.toFixed(2)}</div>
              </div>
              <div class="metric-item">
                <div class="metric-label">Fulfillment Lead</div>
                <div class="metric-val" style="color: #fbbf24;">${opt.time_to_fulfill_hours} hrs</div>
              </div>
            </div>

            <!-- Algorithmic Rationale -->
            <ul class="rationale-list">
              ${opt.rationale.map(r => `<li>${r}</li>`).join('')}
            </ul>

            <div style="display: flex; justify-content: flex-end;">
              <button class="btn-action ${opt.recommended ? 'btn-ai' : 'btn-primary'} btn-apply-strategy" data-strategy="${opt.strategy_id}">
                <span>⚡ Apply ${opt.strategy_id} Strategy</span>
              </button>
            </div>
          </div>
        `).join('')}
      </div>
    </div>
  `;

  // Attach Resolution Click Handlers
  container.querySelectorAll('.btn-apply-strategy').forEach(btn => {
    btn.addEventListener('click', async (e) => {
      const stratId = e.currentTarget.getAttribute('data-strategy');
      try {
        const res = await resolveDecision(activeScenario.scenario_id, stratId);
        sound.playDecisionApproved();
        showToast(res.message, 'success');
      } catch (err) {
        showToast(err.message, 'danger');
      }
    });
  });

  // Reset button
  const btnReset = container.querySelector('#btn-reset-conflict');
  if (btnReset) {
    btnReset.addEventListener('click', async () => {
      await resetSimulation();
      showToast('Warehouse state reset to benchmark scenario.', 'info');
    });
  }
}
