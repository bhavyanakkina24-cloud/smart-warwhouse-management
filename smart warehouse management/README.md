# ⚡ NEXUS WMS — Autonomous Warehouse & Fulfillment Intelligence Platform

> **Next-Generation Smart Warehouse Operations Platform featuring Real-Time Decision Making, Stock Preemption, 2D Digital Twin Spatial Mapping, FEFO Batch Control, and Handheld Worker Terminal Simulation.**

[![Python 3.12](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg)](https://fastapi.tiangolo.com/)
[![WebSockets](https://img.shields.io/badge/WebSockets-Real--Time-success.svg)]()
[![Tests](https://img.shields.io/badge/Tests-7%20Passed%20(100%25)-brightgreen.svg)]()
[![License](https://img.shields.io/badge/license-MIT-purple.svg)]()

---

## 🎯 The Challenge & Hackathon Problem Statement

Modern warehouses manage hundreds of concurrent product SKUs and volatile order volumes. Traditional Warehouse Management Systems (WMS) function as passive CRUD dashboards—failing when stock allocation bottlenecks, damaged items, or conflicting order priorities arise.

### 🔥 The Competitive Twist: Autonomous Decision-Making
**NEXUS WMS does not just display data—it makes decisions.**

#### 💡 The Benchmark Dilemma:
> *An urgent Enterprise VIP order requires 10 units of high-speed NVMe SSDs (`SKU-PRO-NVME`) with an SLA deadline in 2 hours. Only 7 units are unallocated in inventory. Meanwhile, a lower-priority standard order holds 5 allocated units with a 48-hour SLA deadline.*
>
> **What should the system do?**

### 🧠 NEXUS Autonomous Decision Engine:
NEXUS evaluates trade-offs in real time and offers 3 concrete resolution strategies:
1. **Priority Stock Preemption (Recommended)**: Safely pre-empts 3 units from low-priority order `ORD-402-STD` to fulfill 100% of urgent order `ORD-901-URGENT` immediately. Triggers an automated priority replenishment Purchase Order for `ORD-402-STD` that arrives within 24 hours—well before its 48-hour SLA window.
2. **Fair-Share Split / Partial Dispatch**: Ships the 7 available units immediately and generates priority backorder ticket `#BO-901` for the remaining 3 units.
3. **Smart SKU Upgrade Substitution**: Upgrades the VIP order to 10x 2TB Gen4 SSDs (`SKU-PRO-NVME-2T`) from available inventory at no extra charge to maximize customer retention.

---

## 🏗️ System Architecture & Workflow

```mermaid
graph TD
    UI[Frontend: Dark Industrial Glassmorphism SPA] <-->|WebSocket & REST API| API[FastAPI Orchestrator]
    API --> DecisionEngine[Decision & Conflict Resolution Engine]
    API --> AllocEngine[FEFO/FIFO Batch Allocator]
    API --> RouteEngine[Warehouse Digital Twin & TSP Route Solver]
    API --> ReplenishEngine[Predictive ROP & Safety Stock Forecaster]
    API --> ExceptionEngine[Quarantine & Anomaly Resolver]
    API --> SimEngine[Time-Warp Shift Simulator]

    subgraph "Complete Order Fulfillment Lifecycle"
        O[1. Order Ingested] --> P[2. Priority Scored]
        P --> A[3. FEFO Stock Allocated]
        A --> W[4. TSP Wave Batching]
        W --> PK[5. Picker Terminal Navigation]
        PK --> BX[6. 3D Box & Volumetric Optimization]
        BX --> QA[7. Barcode Scan & Quality Check]
        QA --> D[8. Carrier Gate Staging & Dispatch]
    end
```

---

## 🌟 Key Features

### 1. 📊 Executive Command Center
- Real-time KPIs: **On-Time In-Full (OTIF) rate (98.4%)**, active orders, average cycle time, and stock deficit alerts.
- Live **Order Fulfillment Lifecycle Funnel** (Ingested ➔ Allocated ➔ Wave ➔ Picking ➔ Packed ➔ Staged ➔ Dispatched).
- Real-time WebSocket audit log and event stream.

### 2. 🛒 Smart Order Matrix & Dynamic Prioritization
- Multi-criteria dynamic scoring:
  $$\text{Score} = (w_{\text{SLA}} \cdot \text{Urgency}) + (w_{\text{Tier}} \cdot \text{CustomerTier}) + (w_{\text{Val}} \cdot \text{Value}) + (w_{\text{Ship}} \cdot \text{Speed})$$
- Real-time SLA breach countdowns.
- Dynamic order creation modal with instant inventory availability probes.

### 3. 🗺️ Interactive 2D Digital Twin Warehouse Map
- Interactive HTML5 Canvas spatial grid:
  - **Aisles A, B, C**: Fast-Pick, Standard, and Bulk Racks.
  - **Environmental Zones**: Cold Storage ($<4^\circ\text{C}$), Hazmat / High-Value Secured, and Quarantine Bay.
  - **Packing Benches & Loading Gates**.
- **Live Picker Avatars**: Renders real-time movement of warehouse operators along optimal TSP paths.
- **Velocity Heatmap Mode**: Identifies high-density pick locations for ABC inventory slot rebalancing.
- **Interactive Bin Click HUD**: Inspect stored SKU, available count, FEFO batch expiry, and temperature telemetry.

### 4. 👷 Handheld Mobile Picker Terminal & Packing Simulator
- Mobile-optimized operator view with step-by-step route guidance (*"Navigate to Bin A1-01-A"*).
- **Simulated Laser Barcode Scanner** with animated laser overlay and Web Audio synthesizer bleeps.
- **Exception Reporting Trigger**: Report damaged or missing units to immediately quarantine defective stock and reroute the picker to a backup bin with zero downtime.
- **AI Packaging Optimizer**: Volumetric calculation recommending optimal carton sizes (`BOX-ECO-M`) to reduce void fill.
- **Printable Shipping Manifest & Label** generator with scannable QR and barcodes.

### 5. 📦 Inventory, FEFO Batches & Predictive Replenishment
- Expiry date tracking (First-Expired-First-Out) for pharmaceuticals and perishable items.
- Dynamic Reorder Point ($ROP$) calculation:
  $$\text{ROP} = (\text{Daily Velocity} \times \text{Lead Time}) + (Z \times \sigma)$$
- 1-Click Purchase Order generation for low-stock SKUs.

### 6. 🚚 Carrier Dispatch & Gate Logistics
- Loading docks (Dock 1: FedEx Express, Dock 2: DHL Air, Dock 3: Freight Logistics).
- Truck load capacity gauges and departure countdowns.
- 1-Click truck dispatch and real-time carrier tracking timeline.

### 7. ⚡ Stress-Testing Sandbox
- **Black Friday Surge Trigger**: Injects 6 rapid high-priority e-commerce orders to test automated allocation and queue handling.
- **Forklift Pallet Damage Anomaly Trigger**: Simulates damaged inventory in Aisle A, testing the quarantine and auto-reallocation pipeline.

---

## 💻 Technology Stack

- **Backend**: Python 3.12+, FastAPI, Uvicorn, Pydantic v2, WebSockets.
- **Algorithms**:
  - Multi-Criteria Decision Analysis (MCDA)
  - TSP Nearest-Neighbor Heuristic Route Optimizer
  - FEFO/FIFO Inventory Allocation Engine
  - Dynamic Safety Stock & Reorder Point (ROP) Forecaster
- **Frontend**: Pure Vanilla Modern JavaScript (ES6 Modules), HTML5 Canvas 2D Digital Twin, Web Audio API Sound Synthesizer.
- **Styling**: Vanilla CSS3 with Dark Industrial Glassmorphism Design System, responsive grid layouts, and custom animations.

---

## 🚀 Quick Start & Installation

### Prerequisites
- Python 3.10+ installed on your system.

### 1. Clone or Open the Repository
```bash
cd "smart warehouse management"
```

### 2. Install Python Dependencies
```bash
pip install fastapi uvicorn pydantic requests
```

### 3. Run Automated Unit Tests
```bash
python -m unittest test_system.py
```
*Output: `Ran 7 tests in 0.003s — OK`*

### 4. Start the Application Server
```bash
python run.py
```

### 5. Open in Your Browser
Visit: **[http://localhost:8000](http://localhost:8000)**

---

## 📂 Project Structure

```
smart warehouse management/
├── backend/
│   ├── __init__.py
│   ├── models.py              # Pydantic models (SKU, Bin, Order, Wave, Exception, Decision)
│   ├── warehouse_state.py     # Central state store with seed data & conflict scenarios
│   ├── server.py              # FastAPI application, REST endpoints & WebSocket hub
│   └── engine/
│       ├── __init__.py
│       ├── allocator.py       # Dynamic priority scoring & FEFO/FIFO stock allocator
│       ├── decision_engine.py # Autonomous preemption, split & substitution resolver
│       ├── routing.py         # Warehouse graph & TSP shortest path solver
│       ├── forecasting.py     # Predictive safety stock & Reorder Point (ROP) calculator
│       ├── exceptions.py      # Damaged/missing item quarantine & alternate bin resolver
│       └── simulator.py       # Time-warp simulation, surge generator & anomaly injector
├── frontend/
│   ├── index.html             # Main HTML5 shell
│   ├── css/
│   │   └── styles.css         # Dark Industrial glassmorphism design system
│   └── js/
│       ├── app.js             # Application bootstrapper & tab router
│       ├── api.js             # REST API client
│       ├── ws.js              # Real-time WebSocket connection manager
│       ├── state.js           # Central reactive state store & toast notifications
│       ├── sound.js           # Web Audio API sound synthesizer
│       └── components/
│           ├── dashboard.js       # Executive Command Center & funnel
│           ├── orders.js          # Order ledger, priority matrix & creation modal
│           ├── digital_twin.js    # Interactive 2D canvas warehouse map
│           ├── decision_hub.js    # The Decision Engine showcase & strategy matrix
│           ├── picker_terminal.js # Mobile handheld terminal & barcode scanner
│           ├── inventory.js       # SKU catalog, FEFO batch tracker & PO generator
│           ├── dispatch.js        # Loading docks, carrier gates & shipment tracking
│           └── analytics.js       # Bottleneck diagnostics & stress-test sandbox
├── test_system.py             # Complete backend unit & integration test suite
├── run.py                     # Application startup script
└── README.md                  # Project documentation
```

---

## 📡 REST API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/state` | Retrieves complete real-time warehouse state and telemetry |
| `POST` | `/api/orders` | Ingests new order, computes priority score, and runs stock allocation |
| `POST` | `/api/decisions/resolve` | Executes selected decision strategy (`PREEMPTION`, `PARTIAL_SPLIT`, `SKU_SUBSTITUTE`) |
| `POST` | `/api/waves/create` | Generates a TSP-optimized wave for selected allocated orders |
| `POST` | `/api/waves/progress-task` | Verifies barcode scan and completes a pick waypoint |
| `POST` | `/api/exceptions/report` | Reports damaged/missing item, triggers quarantine and dynamic alternate bin rerouting |
| `POST` | `/api/dispatch/ship` | Dispatches carrier truck from specified dock gate |
| `POST` | `/api/simulation/surge` | Injects Black Friday rush (6 rapid orders) |
| `POST` | `/api/simulation/anomaly` | Triggers forklift pallet damage exception |
| `POST` | `/api/simulation/reset` | Resets warehouse state to benchmark dilemma scenario |
| `WS` | `/ws` | Real-time bidirectional WebSocket telemetry stream |

---

## 👥 Hackathon Submission Details

- **Problem Statement**: Smart Warehouse Operations & Order Fulfillment System
- **Core Focus**: Autonomous decision-making, stock allocation conflicts, edge-case resolution, digital twin spatial awareness, and realistic warehouse workflows.
- **License**: MIT
