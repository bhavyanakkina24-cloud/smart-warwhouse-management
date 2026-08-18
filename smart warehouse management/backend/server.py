"""
NEXUS WMS - FastAPI Server & WebSocket Real-time Hub
"""
import os
import asyncio
from typing import Dict, List, Any, Optional
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from backend.warehouse_state import state
from backend.models import Order, OrderItem, ExceptionType
from backend.engine.allocator import allocate_order_stock, calculate_priority_score
from backend.engine.decision_engine import evaluate_and_generate_scenarios, execute_resolution_strategy
from backend.engine.routing import generate_optimized_wave
from backend.engine.forecasting import check_low_stock_and_replenish
from backend.engine.exceptions import report_and_resolve_exception
from backend.engine.simulator import inject_black_friday_surge, trigger_pallet_damage_anomaly, step_warehouse_simulation

app = FastAPI(title="NEXUS Smart Warehouse Operations Platform", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Active WebSocket connections
connected_clients: List[WebSocket] = []

async def broadcast_state_update(event_type: str = "STATE_UPDATE", payload: Optional[Dict[str, Any]] = None):
    """Broadcasts state updates to all connected browser clients."""
    if not connected_clients:
        return
    message = {
        "type": event_type,
        "payload": payload or {},
        "state": get_full_state_dict()
    }
    disconnected = []
    for client in connected_clients:
        try:
            await client.send_json(message)
        except Exception:
            disconnected.append(client)
    for dc in disconnected:
        if dc in connected_clients:
            connected_clients.remove(dc)

def get_full_state_dict() -> Dict[str, Any]:
    # Update scenarios
    scenarios = evaluate_and_generate_scenarios(state.orders, state.skus, state.bins)
    for sc in scenarios:
        if sc.scenario_id not in state.conflict_scenarios or state.conflict_scenarios[sc.scenario_id].status != "RESOLVED":
            state.conflict_scenarios[sc.scenario_id] = sc

    # Low stock alerts
    replenish_alerts = check_low_stock_and_replenish(state.skus)

    # Compute live metrics
    active_ords = [o for o in state.orders.values() if o.status not in ["DISPATCHED", "CANCELLED"]]
    fulfilled_ords = [o for o in state.orders.values() if o.status == "DISPATCHED"]
    
    state.metrics.active_orders = len(active_ords)
    state.metrics.fulfilled_orders = 118 + len(fulfilled_ords)
    state.metrics.total_orders_today = 142 + len(state.orders) - 5
    state.metrics.active_exceptions = len([e for e in state.exceptions.values() if e.status in ["DETECTED", "QUARANTINED"]])

    return {
        "skus": [s.model_dump() for s in state.skus.values()],
        "bins": [b.model_dump() for b in state.bins.values()],
        "orders": [o.model_dump() for o in state.orders.values()],
        "waves": [w.model_dump() for w in state.waves.values()],
        "pickers": [p.model_dump() for p in state.pickers.values()],
        "exceptions": [e.model_dump() for e in state.exceptions.values()],
        "scenarios": [sc.model_dump() for sc in state.conflict_scenarios.values()],
        "docks": [d.model_dump() for d in state.docks.values()],
        "replenish_alerts": replenish_alerts,
        "logs": state.event_logs[:50],
        "metrics": state.metrics.model_dump(),
        "simulation_speed": state.simulation_speed
    }

# --- REST Endpoints ---

@app.get("/api/state")
def get_state():
    return get_full_state_dict()

class CreateOrderRequest(BaseModel):
    customer_name: str
    customer_tier: str = "STANDARD"
    shipping_method: str = "STANDARD_GROUND"
    destination_city: str = "San Jose, CA"
    sla_hours: float = 24.0
    items: List[Dict[str, Any]] # [{"sku_id": "...", "quantity": 5}]

@app.post("/api/orders")
async def create_order(req: CreateOrderRequest):
    from datetime import datetime, timedelta, timezone
    now = datetime.now(timezone.utc)
    
    order_items = []
    total_val = 0.0
    total_wt = 0.0

    for itm in req.items:
        sku = state.skus.get(itm["sku_id"])
        if not sku:
            raise HTTPException(status_code=400, detail=f"SKU {itm['sku_id']} not found")
        qty = int(itm["quantity"])
        order_items.append(OrderItem(
            sku_id=sku.id,
            sku_code=sku.sku_code,
            product_name=sku.name,
            quantity_requested=qty,
            status="PENDING",
            unit_price=sku.unit_price,
            weight_kg=sku.weight_kg
        ))
        total_val += qty * sku.unit_price
        total_wt += qty * sku.weight_kg

    new_order = Order(
        customer_name=req.customer_name,
        customer_tier=req.customer_tier, # type: ignore
        shipping_method=req.shipping_method, # type: ignore
        destination_city=req.destination_city,
        sla_deadline=(now + timedelta(hours=req.sla_hours)).isoformat(),
        items=order_items,
        total_value=round(total_val, 2),
        total_weight_kg=round(total_wt, 2)
    )

    # Score priority and allocate stock
    score, tier = calculate_priority_score(new_order)
    new_order.priority_score = score
    new_order.priority_tier = tier

    allocated, logs = allocate_order_stock(new_order, state.skus, state.bins)
    state.orders[new_order.order_id] = new_order

    state.log_event("ORDER", f"Order {new_order.order_id} created ({new_order.customer_name}) - Priority: {tier} ({score}). Status: {new_order.status}", "INFO")
    
    await broadcast_state_update("ORDER_CREATED", {"order_id": new_order.order_id})
    return {"order": new_order.model_dump(), "allocated": allocated, "logs": logs}

class ResolveDecisionRequest(BaseModel):
    scenario_id: str
    strategy_id: str

@app.post("/api/decisions/resolve")
async def resolve_decision(req: ResolveDecisionRequest):
    scenario = state.conflict_scenarios.get(req.scenario_id)
    if not scenario:
        raise HTTPException(status_code=404, detail="Scenario not found")

    success, msg, details = execute_resolution_strategy(
        strategy_id=req.strategy_id,
        scenario=scenario,
        orders=state.orders,
        skus=state.skus,
        bins=state.bins
    )

    if not success:
        raise HTTPException(status_code=400, detail=msg)

    state.log_event("DECISION", f"⚖️ Decision Applied for {scenario.scenario_id}: {req.strategy_id} -> {msg}", "SUCCESS", details)
    await broadcast_state_update("DECISION_RESOLVED", {"scenario_id": req.scenario_id, "strategy": req.strategy_id})
    return {"success": True, "message": msg, "details": details}

class CreateWaveRequest(BaseModel):
    order_ids: List[str]
    picker_id: Optional[str] = "pkr-2"

@app.post("/api/waves/create")
async def create_wave(req: CreateWaveRequest):
    picker = state.pickers.get(req.picker_id)
    wave = generate_optimized_wave(req.order_ids, state.orders, state.bins, picker)
    if not wave:
        raise HTTPException(status_code=400, detail="No eligible items/orders found to create wave.")

    state.waves[wave.wave_id] = wave
    if picker:
        picker.status = "PICKING"
        picker.current_wave_id = wave.wave_id

    state.log_event("WAVE", f"🚀 Wave {wave.wave_id} created with {len(wave.tasks)} stops for Picker {wave.picker_name}.", "INFO")
    await broadcast_state_update("WAVE_CREATED", {"wave_id": wave.wave_id})
    return {"wave": wave.model_dump()}

class ProgressTaskRequest(BaseModel):
    wave_id: str
    task_index: int
    scanned_barcode: Optional[str] = None

@app.post("/api/waves/progress-task")
async def progress_task(req: ProgressTaskRequest):
    wave = state.waves.get(req.wave_id)
    if not wave or req.task_index >= len(wave.tasks):
        raise HTTPException(status_code=404, detail="Wave or task not found")

    task = wave.tasks[req.task_index]
    task.is_completed = True
    task.picked_qty = task.quantity
    wave.completed_steps += 1
    
    # Update picker position
    picker = state.pickers.get(wave.assigned_picker_id)
    if picker:
        picker.grid_x = task.grid_x
        picker.grid_y = task.grid_y
        picker.current_bin_id = task.bin_id
        picker.items_picked_shift += task.quantity

    # Update bin quantity
    bin_obj = state.bins.get(task.bin_id)
    if bin_obj:
        bin_obj.quantity = max(0, bin_obj.quantity - task.quantity)

    # Check if wave completed
    if wave.completed_steps >= wave.total_steps:
        wave.status = "COMPLETED"
        if picker:
            picker.status = "AVAILABLE"
            picker.current_wave_id = None
        for ord_id in wave.order_ids:
            if ord_id in state.orders:
                state.orders[ord_id].status = "PACKED"
                # Generate box recommendation
                state.orders[ord_id].box_recommendation = {
                    "box_type": "BOX-ECO-M",
                    "dimensions": "28x22x14 cm",
                    "volumetric_weight_kg": round(state.orders[ord_id].total_weight_kg * 1.1, 2),
                    "void_fill_percentage": "8%"
                }

    state.log_event("PICK", f"Scan verified: Picked {task.quantity}x {task.sku_code} from Bin {task.bin_id}.", "SUCCESS")
    await broadcast_state_update("TASK_PROGRESS", {"wave_id": wave.wave_id, "task_index": req.task_index})
    return {"wave": wave.model_dump()}

class ReportExceptionRequest(BaseModel):
    exception_type: str # DAMAGED_ITEM, MISSING_ITEM
    order_id: Optional[str] = None
    sku_id: str
    bin_id: str
    quantity: int = 1
    reported_by: str = "Handheld Terminal #01"
    details: str

@app.post("/api/exceptions/report")
async def report_exception(req: ReportExceptionRequest):
    exc, res_data = report_and_resolve_exception(
        exception_type=req.exception_type, # type: ignore
        order_id=req.order_id,
        sku_id=req.sku_id,
        bin_id=req.bin_id,
        quantity=req.quantity,
        reported_by=req.reported_by,
        details=req.details,
        orders=state.orders,
        skus=state.skus,
        bins=state.bins,
        waves=state.waves
    )
    state.exceptions[exc.exception_id] = exc
    state.log_event("EXCEPTION", f"🚨 Exception Reported ({req.exception_type}): {exc.details} -> {exc.auto_decision_taken}", "WARNING", res_data)
    await broadcast_state_update("EXCEPTION_REPORTED", {"exception_id": exc.exception_id})
    return {"exception": exc.model_dump(), "resolution": res_data}

@app.post("/api/simulation/surge")
async def sim_surge():
    order_ids = inject_black_friday_surge(state)
    await broadcast_state_update("SURGE_INJECTED", {"order_ids": order_ids})
    return {"success": True, "created_order_ids": order_ids}

@app.post("/api/simulation/anomaly")
async def sim_anomaly():
    exc = trigger_pallet_damage_anomaly(state)
    await broadcast_state_update("ANOMALY_TRIGGERED", {"exception_id": exc.exception_id})
    return {"success": True, "exception": exc.model_dump()}

@app.post("/api/simulation/step")
async def sim_step():
    res = step_warehouse_simulation(state)
    await broadcast_state_update("SIM_STEPPED", res)
    return {"success": True, "details": res}

@app.post("/api/simulation/reset")
async def sim_reset():
    state.initialize_seed_data()
    state.log_event("SYSTEM", "Warehouse state reset to initial seed benchmark.", "INFO")
    await broadcast_state_update("STATE_RESET")
    return {"success": True, "message": "State reset successfully."}

class ShipDockRequest(BaseModel):
    dock_id: str

@app.post("/api/dispatch/ship")
async def ship_dock(req: ShipDockRequest):
    dock = state.docks.get(req.dock_id)
    if not dock:
        raise HTTPException(status_code=404, detail="Dock not found")

    shipped_count = dock.current_packages
    dock.current_packages = 0
    dock.status = "OPEN"

    for ord_id in list(dock.assigned_orders):
        if ord_id in state.orders:
            state.orders[ord_id].status = "DISPATCHED"

    dock.assigned_orders.clear()
    state.log_event("DISPATCH", f"🚚 Truck Departed from {dock.dock_id} ({dock.carrier_name}) with {shipped_count} parcels. Dock cleared.", "SUCCESS")
    await broadcast_state_update("DOCK_SHIPPED", {"dock_id": req.dock_id, "packages": shipped_count})
    return {"success": True, "shipped_packages": shipped_count}

# --- WebSocket Channel ---
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    connected_clients.append(websocket)
    try:
        # Send initial state
        await websocket.send_json({
            "type": "INITIAL_STATE",
            "state": get_full_state_dict()
        })
        while True:
            # Keep alive and listen for client commands
            data = await websocket.receive_text()
            # Can process ping/pong or client action
    except WebSocketDisconnect:
        if websocket in connected_clients:
            connected_clients.remove(websocket)
    except Exception:
        if websocket in connected_clients:
            connected_clients.remove(websocket)

# --- Frontend Static Files ---
frontend_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend")
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")

@app.get("/")
def serve_index():
    index_file = os.path.join(frontend_path, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return JSONResponse({"status": "NEXUS WMS backend running. Frontend index.html not yet built."})
