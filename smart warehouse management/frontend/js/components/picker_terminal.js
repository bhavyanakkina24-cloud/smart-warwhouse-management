/**
 * Handheld Picker Terminal & Packing Station Simulator Component
 */

import { store, showToast } from '../state.js';
import { progressWaveTask, reportException } from '../api.js';
import { sound } from '../sound.js';

export function renderPickerTerminal(container) {
  const state = store.get();
  const activeWaves = state.waves.filter(w => w.status === 'IN_PROGRESS' || w.status === 'QUEUED');
  const currentWave = activeWaves[0];

  if (!currentWave) {
    container.innerHTML = `
      <div class="glass-panel" style="text-align: center; padding: 48px 24px; max-width: 540px; margin: 0 auto;">
        <div style="font-size: 3rem; margin-bottom: 16px;">👷</div>
        <h3 style="font-family: var(--font-heading); font-size: 1.25rem;">No Active Pick Waves</h3>
        <p style="color: var(--text-secondary); margin: 8px 0 20px; font-size: 0.85rem;">
          All wave picking tasks are currently completed or staged at packing stations.
        </p>
        <button id="btn-create-sample-wave" class="btn-action btn-primary" style="margin: 0 auto;">
          <span>⚡ Auto-Generate Wave from Allocated Orders</span>
        </button>
      </div>
    `;

    container.querySelector('#btn-create-sample-wave').addEventListener('click', async () => {
      const allocatedOrders = state.orders.filter(o => o.status === 'ALLOCATED').map(o => o.order_id);
      if (allocatedOrders.length === 0) {
        showToast('No allocated orders available. Create or allocate an order first.', 'warning');
        return;
      }
      const { createWave } = await import('../api.js');
      await createWave(allocatedOrders, 'pkr-1');
      sound.playScanSuccess();
    });
    return;
  }

  const currentTaskIndex = currentWave.tasks.findIndex(t => !t.is_completed);
  const currentTask = currentTaskIndex !== -1 ? currentWave.tasks[currentTaskIndex] : null;

  container.innerHTML = `
    <div class="terminal-simulator">
      <!-- Terminal Header / Status Bar -->
      <div class="terminal-header">
        <div>
          <div style="font-family: var(--font-mono); font-size: 0.72rem; color: #60a5fa;">
            TERMINAL #PKR-04 • ${currentWave.picker_name || 'Alex Rivera'}
          </div>
          <div style="font-family: var(--font-heading); font-size: 0.95rem; font-weight: 700;">
            Wave ${currentWave.wave_id} (${currentWave.completed_steps}/${currentWave.total_steps} Completed)
          </div>
        </div>
        <span class="badge badge-picking">LIVE PICKING</span>
      </div>

      <!-- Terminal Body -->
      <div class="terminal-body">
        ${currentTask ? `
          <!-- Navigation Directive -->
          <div style="background: rgba(59, 130, 246, 0.12); border-left: 4px solid var(--color-primary); padding: 12px 14px; border-radius: var(--radius-sm); margin-bottom: 16px;">
            <small style="color: #93c5fd; font-size: 0.7rem; text-transform: uppercase;">NEXT WAYPOINT INSTRUCTION</small>
            <div style="font-size: 1.1rem; font-weight: 800; color: #ffffff; margin-top: 2px;">
              📍 Navigate to Bin <span style="color: #60a5fa; font-family: var(--font-mono);">${currentTask.bin_id}</span>
            </div>
            <div style="font-size: 0.78rem; color: #cbd5e1; margin-top: 4px;">
              Pick <strong>${currentTask.quantity} units</strong> of <strong>${currentTask.product_name}</strong>
            </div>
          </div>

          <!-- Simulated Laser Barcode Scanner -->
          <div class="barcode-scanner-view">
            <div class="laser-line"></div>
            <div style="font-size: 2.2rem; margin-bottom: 6px;">📷</div>
            <div style="font-family: var(--font-mono); font-size: 0.85rem; color: #94a3b8;">
              ALIGN BARCODE: <strong>${currentTask.sku_code}</strong>
            </div>
            <div style="font-size: 0.72rem; color: #64748b; margin-top: 4px;">
              Location Barcode: [BIN-${currentTask.bin_id}]
            </div>
          </div>

          <!-- Action Controls -->
          <div style="display: flex; flex-direction: column; gap: 10px;">
            <button id="btn-scan-confirm" class="btn-action btn-primary" style="justify-content: center; padding: 14px; font-size: 0.95rem;">
              <span>⚡ Simulate Barcode Scan & Confirm Pick</span>
            </button>

            <button id="btn-report-damaged" class="btn-action" style="justify-content: center; border-color: rgba(239, 68, 68, 0.4); color: #f87171;">
              <span>⚠️ Report Damaged / Missing Item at this Bin</span>
            </button>
          </div>
        ` : `
          <!-- Wave Completed -> Packing Station -->
          <div style="text-align: center; padding: 24px 10px;">
            <div style="font-size: 2.5rem; margin-bottom: 10px;">📦</div>
            <h4 style="font-family: var(--font-heading); font-size: 1.15rem; color: #34d399;">
              Wave ${currentWave.wave_id} Picks Complete!
            </h4>
            <p style="font-size: 0.82rem; color: var(--text-secondary); margin: 6px 0 18px;">
              All items verified. Proceeding to Packing Station & Box Size Optimization.
            </p>

            <!-- Box Dimension Optimization -->
            <div style="background: rgba(0,0,0,0.3); border: 1px solid var(--border-subtle); border-radius: var(--radius-md); padding: 14px; text-align: left; margin-bottom: 18px;">
              <small style="color: #c084fc; font-size: 0.7rem;">🤖 AI PACKAGING OPTIMIZER</small>
              <div style="font-weight: 700; font-size: 0.95rem; margin-top: 2px;">Recommended: BOX-ECO-M (28x22x14 cm)</div>
              <div style="font-size: 0.75rem; color: #94a3b8; margin-top: 4px;">
                Volumetric Weight: 1.8 kg • Void Fill Efficiency: <strong>92% Optimal</strong>
              </div>
            </div>

            <!-- Printable Shipping Label Preview -->
            <div class="shipping-label">
              <div class="label-header">
                <div>
                  <strong style="font-size: 1.1rem;">PRIORITY EXPRESS</strong><br>
                  <small>FEDEX 2-DAY AIR</small>
                </div>
                <div style="text-align: right; font-family: var(--font-mono); font-size: 0.8rem;">
                  TRK: 9982-1049-US
                </div>
              </div>
              <div style="font-size: 0.8rem; text-align: left; margin-bottom: 8px;">
                <strong>SHIP TO:</strong><br>
                Apex Global Cloud Datacenters<br>
                100 Innovation Way, Suite 400<br>
                San Jose, CA 95134
              </div>
              <div class="barcode-box">
                <div style="letter-spacing: 4px; font-weight: 700;">|||||| | |||||||| |||||||| |</div>
                <small>*ORD-901-URGENT*</small>
              </div>
              <div style="display: flex; justify-content: space-between; font-size: 0.7rem; border-top: 1px solid #000; padding-top: 4px;">
                <span>WEIGHT: 1.8 KG</span>
                <span>GATE: DOCK-1</span>
              </div>
            </div>
          </div>
        `}
      </div>
    </div>
  `;

  // Scan Confirm Handler
  const btnScan = container.querySelector('#btn-scan-confirm');
  if (btnScan && currentTask) {
    btnScan.addEventListener('click', async () => {
      try {
        await progressWaveTask(currentWave.wave_id, currentTaskIndex, currentTask.sku_code);
        sound.playScanSuccess();
        showToast(`Scan Confirmed! Picked ${currentTask.quantity}x ${currentTask.sku_code}`, 'success');
      } catch (err) {
        showToast(err.message, 'danger');
      }
    });
  }

  // Damaged Item Exception Handler
  const btnDamaged = container.querySelector('#btn-report-damaged');
  if (btnDamaged && currentTask) {
    btnDamaged.addEventListener('click', async () => {
      try {
        const payload = {
          exception_type: 'DAMAGED_ITEM',
          order_id: currentTask.order_id,
          sku_id: currentTask.sku_id,
          bin_id: currentTask.bin_id,
          quantity: 1,
          reported_by: `Picker ${currentWave.picker_name || 'Worker #04'}`,
          details: `Picker reported damaged unit during wave pick at ${currentTask.bin_id}.`
        };
        const res = await reportException(payload);
        sound.playAlertWarning();
        showToast(`Exception Reported! ${res.exception.auto_decision_taken}`, 'warning');
      } catch (err) {
        showToast(err.message, 'danger');
      }
    });
  }
}
