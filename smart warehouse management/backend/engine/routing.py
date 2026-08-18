"""
Warehouse Routing, Wave Clustering & TSP Shortest Path Solver
Optimizes pick sequences and calculates worker navigation routes across warehouse aisles.
"""
from typing import Dict, List, Tuple, Optional
import math
import uuid
from backend.models import Order, PickWave, PickItemTask, WarehouseBin, PickerWorker

def calculate_manhattan_distance(x1: int, y1: int, x2: int, y2: int) -> int:
    """Computes Manhattan grid travel steps between two warehouse coordinates."""
    return abs(x1 - x2) + abs(y1 - y2)

def solve_tsp_nearest_neighbor(
    start_pos: Tuple[int, int],
    pick_stops: List[Dict]
) -> List[Dict]:
    """
    Greedy Nearest Neighbor heuristic to solve Travelling Salesperson Problem (TSP)
    for picker travel minimization through warehouse aisles.
    """
    if not pick_stops:
        return []

    unvisited = list(pick_stops)
    current_pos = start_pos
    route = []
    seq = 1

    while unvisited:
        # Find nearest stop
        best_stop = None
        min_dist = float('inf')
        for stop in unvisited:
            dist = calculate_manhattan_distance(current_pos[0], current_pos[1], stop["grid_x"], stop["grid_y"])
            if dist < min_dist:
                min_dist = dist
                best_stop = stop

        unvisited.remove(best_stop)
        best_stop["sequence_order"] = seq
        best_stop["travel_distance_from_prev"] = min_dist
        route.append(best_stop)
        current_pos = (best_stop["grid_x"], best_stop["grid_y"])
        seq += 1

    return route

def generate_optimized_wave(
    order_ids: List[str],
    orders: Dict[str, Order],
    bins: Dict[str, WarehouseBin],
    available_picker: Optional[PickerWorker] = None
) -> Optional[PickWave]:
    """
    Batches allocated orders into a unified PickWave with an optimized travel route.
    """
    raw_stops = []

    for ord_id in order_ids:
        order = orders.get(ord_id)
        if not order or order.status not in ["ALLOCATED", "BATCH_WAVE_READY"]:
            continue

        for item in order.items:
            if item.status in ["ALLOCATED", "SUBSTITUTED"] and item.assigned_bin_id:
                bin_obj = bins.get(item.assigned_bin_id)
                grid_x = bin_obj.grid_x if bin_obj else 1
                grid_y = bin_obj.grid_y if bin_obj else 1

                raw_stops.append({
                    "order_id": order.order_id,
                    "sku_id": item.sku_id,
                    "sku_code": item.sku_code,
                    "product_name": item.product_name,
                    "bin_id": item.assigned_bin_id,
                    "quantity": item.quantity_allocated or item.quantity_requested,
                    "grid_x": grid_x,
                    "grid_y": grid_y
                })

    if not raw_stops:
        return None

    # Starting position (Packing desk at X=2, Y=5 if no picker, or picker current pos)
    start_pos = (available_picker.grid_x, available_picker.grid_y) if available_picker else (2, 5)

    # Solve TSP
    optimized_route = solve_tsp_nearest_neighbor(start_pos, raw_stops)

    tasks = [
        PickItemTask(
            order_id=stop["order_id"],
            sku_id=stop["sku_id"],
            sku_code=stop["sku_code"],
            product_name=stop["product_name"],
            bin_id=stop["bin_id"],
            quantity=stop["quantity"],
            sequence_order=stop["sequence_order"],
            grid_x=stop["grid_x"],
            grid_y=stop["grid_y"]
        )
        for stop in optimized_route
    ]

    wave_id = f"WAVE-{uuid.uuid4().hex[:5].upper()}"
    wave = PickWave(
        wave_id=wave_id,
        order_ids=order_ids,
        tasks=tasks,
        assigned_picker_id=available_picker.id if available_picker else "pkr-2",
        picker_name=available_picker.name if available_picker else "Elena Chen",
        status="QUEUED",
        total_steps=len(tasks),
        completed_steps=0,
        estimated_duration_mins=max(5, len(tasks) * 3)
    )

    # Update order statuses
    for ord_id in order_ids:
        if ord_id in orders:
            orders[ord_id].status = "BATCH_WAVE_READY"
            orders[ord_id].assigned_wave_id = wave_id

    return wave
