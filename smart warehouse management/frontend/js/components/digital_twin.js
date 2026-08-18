/**
 * Interactive 2D Warehouse Digital Twin Component (HTML5 Canvas)
 */

import { store } from '../state.js';

export function renderDigitalTwin(container) {
  const state = store.get();

  container.innerHTML = `
    <div class="glass-panel" style="margin-bottom: 16px;">
      <div class="panel-header">
        <div>
          <h3 class="panel-title">🗺️ Warehouse Digital Twin & Real-time Spatial Telemetry</h3>
          <p style="color: var(--text-secondary); font-size: 0.8rem; margin-top: 4px;">
            Interactive spatial layout of Aisles, Zones, Live Picker Pathfinding, Bin Occupancy, and Loading Docks.
          </p>
        </div>
        <div class="map-overlay-controls" style="position: static;">
          <button id="btn-mode-standard" class="map-btn active">Standard Map</button>
          <button id="btn-mode-heatmap" class="map-btn">🔥 Velocity Heatmap</button>
          <button id="btn-mode-zones" class="map-btn">❄️ Environmental Zones</button>
        </div>
      </div>

      <!-- Canvas Container -->
      <div class="warehouse-canvas-container">
        <canvas id="warehouse-canvas" width="1000" height="540"></canvas>
      </div>

      <!-- Live Zone Legend & Status Strip -->
      <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 14px; padding: 10px 14px; background: rgba(0,0,0,0.3); border-radius: var(--radius-md); font-size: 0.78rem;">
        <div style="display: flex; gap: 16px; align-items: center;">
          <span style="display: flex; align-items: center; gap: 6px;">
            <span style="width: 12px; height: 12px; background: #3b82f6; border-radius: 2px;"></span> Zone A (Fast Pick)
          </span>
          <span style="display: flex; align-items: center; gap: 6px;">
            <span style="width: 12px; height: 12px; background: #8b5cf6; border-radius: 2px;"></span> Zone B (Standard)
          </span>
          <span style="display: flex; align-items: center; gap: 6px;">
            <span style="width: 12px; height: 12px; background: #f59e0b; border-radius: 2px;"></span> Zone C (Bulk Heavy)
          </span>
          <span style="display: flex; align-items: center; gap: 6px;">
            <span style="width: 12px; height: 12px; background: #06b6d4; border-radius: 2px;"></span> Cold Chain (<4°C)
          </span>
          <span style="display: flex; align-items: center; gap: 6px;">
            <span style="width: 12px; height: 12px; background: #ef4444; border-radius: 2px;"></span> Quarantine Bay
          </span>
        </div>
        <div style="font-family: var(--font-mono); color: #94a3b8;">
          Click any bin for live HUD diagnostic
        </div>
      </div>
    </div>

    <!-- Inspector Modal / Drawer -->
    <div id="bin-inspector-card" class="glass-panel" style="display: none; border-color: var(--color-primary); box-shadow: var(--shadow-glow);">
      <div class="panel-header">
        <div class="panel-title" id="inspector-title">Bin Diagnostic</div>
        <button id="btn-close-inspector" style="background: transparent; border: none; color: #94a3b8; font-size: 1.1rem; cursor: pointer;">✕</button>
      </div>
      <div id="inspector-content" style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px;"></div>
    </div>
  `;

  const canvas = container.querySelector('#warehouse-canvas');
  const ctx = canvas.getContext('2d');
  let viewMode = 'STANDARD'; // 'STANDARD', 'HEATMAP', 'ZONES'
  let selectedBin = null;

  // Mode buttons
  container.querySelector('#btn-mode-standard').addEventListener('click', (e) => {
    setActiveBtn(e.target);
    viewMode = 'STANDARD';
    draw();
  });
  container.querySelector('#btn-mode-heatmap').addEventListener('click', (e) => {
    setActiveBtn(e.target);
    viewMode = 'HEATMAP';
    draw();
  });
  container.querySelector('#btn-mode-zones').addEventListener('click', (e) => {
    setActiveBtn(e.target);
    viewMode = 'ZONES';
    draw();
  });

  function setActiveBtn(btn) {
    container.querySelectorAll('.map-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
  }

  // Canvas Geometry
  const GRID_COLS = 10;
  const GRID_ROWS = 6;
  const CELL_WIDTH = 90;
  const CELL_HEIGHT = 70;
  const OFFSET_X = 50;
  const OFFSET_Y = 40;

  function gridToCanvas(gx, gy) {
    return {
      x: OFFSET_X + gx * CELL_WIDTH,
      y: OFFSET_Y + gy * CELL_HEIGHT
    };
  }

  function draw() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // 1. Draw Grid Lines
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.04)';
    ctx.lineWidth = 1;
    for (let x = 0; x <= GRID_COLS; x++) {
      ctx.beginPath();
      ctx.moveTo(OFFSET_X + x * CELL_WIDTH, OFFSET_Y);
      ctx.lineTo(OFFSET_X + x * CELL_WIDTH, OFFSET_Y + GRID_ROWS * CELL_HEIGHT);
      ctx.stroke();
    }
    for (let y = 0; y <= GRID_ROWS; y++) {
      ctx.beginPath();
      ctx.moveTo(OFFSET_X, OFFSET_Y + y * CELL_HEIGHT);
      ctx.lineTo(OFFSET_X + GRID_COLS * CELL_WIDTH, OFFSET_Y + y * CELL_HEIGHT);
      ctx.stroke();
    }

    // 2. Draw Aisles Labels
    ctx.font = 'bold 12px Inter';
    ctx.fillStyle = 'rgba(255, 255, 255, 0.3)';
    ctx.fillText('AISLE A (Fast-Pick)', OFFSET_X + 1.2 * CELL_WIDTH, OFFSET_Y - 12);
    ctx.fillText('AISLE B (Standard)', OFFSET_X + 4.2 * CELL_WIDTH, OFFSET_Y - 12);
    ctx.fillText('AISLE C (Bulk)', OFFSET_X + 7.2 * CELL_WIDTH, OFFSET_Y - 12);

    // 3. Draw Environmental Zones Highlights
    if (viewMode === 'ZONES' || viewMode === 'STANDARD') {
      // Cold Storage Zone
      ctx.fillStyle = 'rgba(6, 182, 212, 0.08)';
      ctx.fillRect(OFFSET_X + 1 * CELL_WIDTH, OFFSET_Y + 0 * CELL_HEIGHT, 2 * CELL_WIDTH, CELL_HEIGHT);
      ctx.strokeStyle = 'rgba(6, 182, 212, 0.4)';
      ctx.strokeRect(OFFSET_X + 1 * CELL_WIDTH, OFFSET_Y + 0 * CELL_HEIGHT, 2 * CELL_WIDTH, CELL_HEIGHT);

      // Hazmat Zone
      ctx.fillStyle = 'rgba(245, 158, 11, 0.08)';
      ctx.fillRect(OFFSET_X + 4 * CELL_WIDTH, OFFSET_Y + 0 * CELL_HEIGHT, 2 * CELL_WIDTH, CELL_HEIGHT);
      ctx.strokeStyle = 'rgba(245, 158, 11, 0.4)';
      ctx.strokeRect(OFFSET_X + 4 * CELL_WIDTH, OFFSET_Y + 0 * CELL_HEIGHT, 2 * CELL_WIDTH, CELL_HEIGHT);

      // Quarantine Zone
      ctx.fillStyle = 'rgba(239, 68, 68, 0.12)';
      ctx.fillRect(OFFSET_X + 8 * CELL_WIDTH, OFFSET_Y + 0 * CELL_HEIGHT, 2 * CELL_WIDTH, CELL_HEIGHT);
      ctx.strokeStyle = 'rgba(239, 68, 68, 0.5)';
      ctx.strokeRect(OFFSET_X + 8 * CELL_WIDTH, OFFSET_Y + 0 * CELL_HEIGHT, 2 * CELL_WIDTH, CELL_HEIGHT);
    }

    // 4. Draw Warehouse Bins
    state.bins.forEach(bin => {
      const pos = gridToCanvas(bin.grid_x, bin.grid_y);
      const isSelected = selectedBin && selectedBin.bin_id === bin.bin_id;

      // Color selection based on viewMode
      let fillColor = 'rgba(30, 41, 59, 0.8)';
      let borderColor = 'rgba(255, 255, 255, 0.1)';

      if (viewMode === 'HEATMAP') {
        const score = bin.pick_frequency_score || 0;
        if (score > 80) fillColor = 'rgba(239, 68, 68, 0.65)';
        else if (score > 50) fillColor = 'rgba(245, 158, 11, 0.55)';
        else if (score > 20) fillColor = 'rgba(59, 130, 246, 0.45)';
        else fillColor = 'rgba(30, 41, 59, 0.5)';
      } else {
        if (bin.is_quarantined) {
          fillColor = 'rgba(239, 68, 68, 0.25)';
          borderColor = '#ef4444';
        } else if (bin.zone === 'COLD_STORAGE') {
          fillColor = 'rgba(6, 182, 212, 0.2)';
          borderColor = '#06b6d4';
        } else if (bin.zone === 'HAZMAT_SECURED') {
          fillColor = 'rgba(245, 158, 11, 0.2)';
          borderColor = '#f59e0b';
        } else if (bin.zone === 'ZONE_A_FAST_PICK') {
          fillColor = 'rgba(59, 130, 246, 0.2)';
          borderColor = '#3b82f6';
        }
      }

      if (isSelected) {
        fillColor = 'rgba(59, 130, 246, 0.6)';
        borderColor = '#ffffff';
      }

      // Draw Bin Box
      ctx.fillStyle = fillColor;
      ctx.fillRect(pos.x + 6, pos.y + 6, CELL_WIDTH - 12, CELL_HEIGHT - 12);
      ctx.strokeStyle = borderColor;
      ctx.lineWidth = isSelected ? 2 : 1;
      ctx.strokeRect(pos.x + 6, pos.y + 6, CELL_WIDTH - 12, CELL_HEIGHT - 12);

      // Text labels
      ctx.fillStyle = '#ffffff';
      ctx.font = 'bold 11px JetBrains Mono';
      ctx.fillText(bin.bin_id, pos.x + 12, pos.y + 22);

      ctx.fillStyle = '#94a3b8';
      ctx.font = '10px Inter';
      if (bin.sku_code) {
        ctx.fillText(bin.sku_code.replace('SKU-', ''), pos.x + 12, pos.y + 38);
        ctx.fillStyle = bin.quantity > 0 ? '#34d399' : '#f87171';
        ctx.fillText(`${bin.quantity} units`, pos.x + 12, pos.y + 52);
      } else {
        ctx.fillText('Empty', pos.x + 12, pos.y + 38);
      }

      if (bin.temperature_celsius) {
        ctx.fillStyle = '#06b6d4';
        ctx.font = 'bold 9px JetBrains Mono';
        ctx.fillText(`${bin.temperature_celsius}°C`, pos.x + CELL_WIDTH - 38, pos.y + 22);
      }
    });

    // 5. Draw Packing Stations (Y = 5, X = 2..4)
    ctx.fillStyle = 'rgba(139, 92, 246, 0.2)';
    ctx.strokeStyle = '#8b5cf6';
    const packPos = gridToCanvas(2, 5);
    ctx.fillRect(packPos.x + 6, packPos.y + 6, CELL_WIDTH * 3 - 12, CELL_HEIGHT - 12);
    ctx.strokeRect(packPos.x + 6, packPos.y + 6, CELL_WIDTH * 3 - 12, CELL_HEIGHT - 12);
    ctx.fillStyle = '#c084fc';
    ctx.font = 'bold 12px Outfit';
    ctx.fillText('📦 PACKING BENCHES 1-3 & VOLUMETRIC SCANNER', packPos.x + 16, packPos.y + 32);

    // 6. Draw Loading Docks (Y = 5, X = 6..8)
    const dockPos = gridToCanvas(6, 5);
    ctx.fillStyle = 'rgba(16, 185, 129, 0.15)';
    ctx.strokeStyle = '#10b981';
    ctx.fillRect(dockPos.x + 6, dockPos.y + 6, CELL_WIDTH * 3 - 12, CELL_HEIGHT - 12);
    ctx.strokeRect(dockPos.x + 6, dockPos.y + 6, CELL_WIDTH * 3 - 12, CELL_HEIGHT - 12);
    ctx.fillStyle = '#34d399';
    ctx.font = 'bold 12px Outfit';
    ctx.fillText('🚚 DISPATCH GATES 1-3 (FedEx / DHL Staging)', dockPos.x + 16, dockPos.y + 32);

    // 7. Draw Picker Avatars & Active TSP Routes
    state.pickers.forEach((picker, idx) => {
      const pPos = gridToCanvas(picker.grid_x, picker.grid_y);
      const colors = ['#3b82f6', '#10b981', '#f59e0b'];
      const pColor = colors[idx % colors.length];

      // Draw avatar circle
      ctx.beginPath();
      ctx.arc(pPos.x + CELL_WIDTH / 2, pPos.y + CELL_HEIGHT / 2, 14, 0, Math.PI * 2);
      ctx.fillStyle = pColor;
      ctx.fill();
      ctx.strokeStyle = '#ffffff';
      ctx.lineWidth = 2;
      ctx.stroke();

      // Picker Label
      ctx.fillStyle = '#ffffff';
      ctx.font = 'bold 10px Inter';
      ctx.fillText(picker.name.split(' ')[0], pPos.x + CELL_WIDTH / 2 - 12, pPos.y + CELL_HEIGHT / 2 + 26);
    });
  }

  // Click handler to inspect bin
  canvas.addEventListener('click', (e) => {
    const rect = canvas.getBoundingClientRect();
    const clickX = e.clientX - rect.left;
    const clickY = e.clientY - rect.top;

    const clickedBin = state.bins.find(bin => {
      const pos = gridToCanvas(bin.grid_x, bin.grid_y);
      return (
        clickX >= pos.x + 6 &&
        clickX <= pos.x + CELL_WIDTH - 6 &&
        clickY >= pos.y + 6 &&
        clickY <= pos.y + CELL_HEIGHT - 6
      );
    });

    if (clickedBin) {
      selectedBin = clickedBin;
      showInspector(clickedBin);
      draw();
    }
  });

  function showInspector(bin) {
    const drawer = container.querySelector('#bin-inspector-card');
    const title = container.querySelector('#inspector-title');
    const content = container.querySelector('#inspector-content');

    title.innerHTML = `🔍 Bin Diagnostic: <strong>${bin.bin_id}</strong> (${bin.zone})`;
    content.innerHTML = `
      <div style="background: rgba(0,0,0,0.3); padding: 12px; border-radius: var(--radius-md);">
        <small style="color: #94a3b8;">STORED SKU</small>
        <div style="font-weight: 700; font-size: 1rem; color: #60a5fa;">${bin.sku_code || 'Empty'}</div>
      </div>
      <div style="background: rgba(0,0,0,0.3); padding: 12px; border-radius: var(--radius-md);">
        <small style="color: #94a3b8;">PHYSICAL COUNT</small>
        <div style="font-weight: 700; font-size: 1.1rem; color: ${bin.quantity > 0 ? '#34d399' : '#f87171'};">
          ${bin.quantity} / ${bin.capacity_units} units
        </div>
      </div>
      <div style="background: rgba(0,0,0,0.3); padding: 12px; border-radius: var(--radius-md);">
        <small style="color: #94a3b8;">TEMPERATURE</small>
        <div style="font-weight: 700; font-size: 1rem; color: #06b6d4;">
          ${bin.temperature_celsius ? `${bin.temperature_celsius}°C (Monitored)` : 'Ambient (21°C)'}
        </div>
      </div>
      <div style="background: rgba(0,0,0,0.3); padding: 12px; border-radius: var(--radius-md);">
        <small style="color: #94a3b8;">AISLE VELOCITY SCORE</small>
        <div style="font-weight: 700; font-size: 1rem; color: #fbbf24;">
          ${bin.pick_frequency_score || 20}% Frequency
        </div>
      </div>
    `;

    drawer.style.display = 'block';
  }

  container.querySelector('#btn-close-inspector').addEventListener('click', () => {
    container.querySelector('#bin-inspector-card').style.display = 'none';
    selectedBin = null;
    draw();
  });

  // Initial draw
  draw();
}
