"""
NEXUS Warehouse Simulation & Stress-Testing Engine
Allows real-time playback, scenario injection, and shift progression.
"""
from typing import Dict, List, Any
import random
import uuid
from datetime import datetime, timedelta, timezone
from backend.models import Order, OrderItem, SKU, WarehouseBin, PickerWorker, PickWave, WarehouseException
from backend.warehouse_state import WarehouseState
from backend.engine.allocator import allocate_order_stock
from backend.engine.routing import generate_optimized_wave
from backend.engine.exceptions import report_and_resolve_exception

def inject_black_friday_surge(state: WarehouseState) -> List[str]:
    """
    Injects 6 rapid high-priority e-commerce orders into the system to test load allocation & bottlenecks.
    """
    now = datetime.now(timezone.utc)
    created_order_ids = []

    customers = [
        ("QuantumCloud Corp", "ENTERPRISE_VIP", "EXPRESS_SAME_DAY", 1.5),
        ("Apex BioPharma", "PRIORITY", "EXPRESS_NEXT_DAY", 3.0),
        ("CyberDyne Tech", "ENTERPRISE_VIP", "EXPRESS_SAME_DAY", 2.0),
        ("Global Logistics Inc", "STANDARD", "STANDARD_GROUND", 24.0),
        ("RoboWorks Lab", "PRIORITY", "EXPRESS_NEXT_DAY", 4.0),
        ("Metro Fast Delivery", "STANDARD", "STANDARD_GROUND", 36.0)
    ]

    sku_list = list(state.skus.values())

    for idx, (cust_name, tier, ship_method, sla_hrs) in enumerate(customers):
        sku = random.choice(sku_list)
        qty = random.randint(2, 6)
        
        ord_id = f"ORD-SURGE-{uuid.uuid4().hex[:4].upper()}"
        new_order = Order(
            order_id=ord_id,
            customer_name=cust_name,
            customer_tier=tier,
            status="PENDING_ALLOCATION",
            created_at=now.isoformat(),
            sla_deadline=(now + timedelta(hours=sla_hrs)).isoformat(),
            shipping_method=ship_method,
            destination_city=random.choice(["New York, NY", "Chicago, IL", "Austin, TX", "Seattle, WA"]),
            total_weight_kg=round(qty * sku.weight_kg, 2),
            total_value=round(qty * sku.unit_price, 2),
            items=[
                OrderItem(
                    sku_id=sku.id,
                    sku_code=sku.sku_code,
                    product_name=sku.name,
                    quantity_requested=qty,
                    status="PENDING",
                    unit_price=sku.unit_price,
                    weight_kg=sku.weight_kg
                )
            ]
        )
        state.orders[ord_id] = new_order
        created_order_ids.append(ord_id)
        
        # Try allocating immediately
        allocate_order_stock(new_order, state.skus, state.bins)

    state.log_event("SIMULATION", f"🔥 Black Friday Surge Injected: {len(created_order_ids)} orders created.", "WARNING")
    return created_order_ids

def trigger_pallet_damage_anomaly(state: WarehouseState) -> WarehouseException:
    """
    Simulates a forklift pallet collision or packaging damage in Aisle A.
    """
    target_bin = state.bins.get("A1-01-A")
    sku_id = target_bin.sku_id if target_bin else "sku-1"
    
    exc, res = report_and_resolve_exception(
        exception_type="DAMAGED_ITEM",
        order_id="ORD-901-URGENT",
        sku_id=sku_id,
        bin_id="A1-01-A",
        quantity=2,
        reported_by="Autonomous Forklift Sensor #03",
        details="Pallet collision detected during transfer: 2 units dented/damaged.",
        orders=state.orders,
        skus=state.skus,
        bins=state.bins,
        waves=state.waves
    )
    state.exceptions[exc.exception_id] = exc
    state.log_event("EXCEPTION", f"🚨 Forklift Damage Anomaly triggered: {exc.details} -> {exc.auto_decision_taken}", "DANGER")
    return exc

def step_warehouse_simulation(state: WarehouseState) -> Dict[str, Any]:
    """
    Advances the physical state of the warehouse by 1 simulation tick:
    - Moves active pickers towards their next waypoint
    - Completes pick tasks
    - Moves picked orders to packing and dispatch
    """
    events = []

    # 1. Update In-Progress Waves & Pickers
    for wave in state.waves.values():
        if wave.status == "IN_PROGRESS":
            uncompleted_tasks = [t for t in wave.tasks if not t.is_completed]
            if uncompleted_tasks:
                current_task = uncompleted_tasks[0]
                picker = state.pickers.get(wave.assigned_picker_id)
                if picker:
                    # Move picker toward task
                    picker.grid_x = current_task.grid_x
                    picker.grid_y = current_task.grid_y
                    picker.current_bin_id = current_task.bin_id
                    
                    # Complete task
                    current_task.is_completed = True
                    current_task.picked_qty = current_task.quantity
                    picker.items_picked_shift += current_task.quantity
                    wave.completed_steps += 1
                    events.append(f"Picker {picker.name} picked {current_task.quantity}x {current_task.sku_code} at {current_task.bin_id}")

            # Check if all tasks in wave completed
            if all(t.is_completed for t in wave.tasks):
                wave.status = "COMPLETED"
                picker = state.pickers.get(wave.assigned_picker_id)
                if picker:
                    picker.status = "AVAILABLE"
                    picker.current_wave_id = None
                
                # Move orders to PACKED
                for ord_id in wave.order_ids:
                    if ord_id in state.orders:
                        state.orders[ord_id].status = "PACKED"
                        events.append(f"Order {ord_id} moved to Packing Bench 1.")

    # 2. Advance Packed orders to QA and DISPATCH_READY
    for order in state.orders.values():
        if order.status == "PACKED":
            order.status = "QA_PASSED"
            order.status = "DISPATCH_READY"
            if not order.tracking_number:
                order.tracking_number = f"TRK-{uuid.uuid4().hex[:8].upper()}"
                order.carrier = "FedEx Express" if order.priority_tier == "CRITICAL" else "Standard Ground"
                order.dock_assigned = "DOCK-1"
                state.docks["DOCK-1"].current_packages = min(50, state.docks["DOCK-1"].current_packages + 1)
                events.append(f"Order {order.order_id} QA verified & staged at Dock 1 ({order.tracking_number}).")

    return {"events": events}
