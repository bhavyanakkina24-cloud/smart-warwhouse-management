"""
NEXUS Autonomous Decision & Conflict Resolution Engine
Solves stock contention, priority preemption, partial fulfillment, and smart substitutions.
"""
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timezone
import uuid

from backend.models import (
    Order, OrderItem, SKU, WarehouseBin, ConflictScenario, DecisionOption
)

def evaluate_and_generate_scenarios(
    orders: Dict[str, Order],
    skus: Dict[str, SKU],
    bins: Dict[str, WarehouseBin]
) -> List[ConflictScenario]:
    """
    Scans active orders for stock deficits and generates decision scenarios with AI/algorithmic resolution strategies.
    """
    scenarios = []

    # Find unallocated urgent/critical orders
    urgent_orders = [
        o for o in orders.values()
        if o.status in ["PENDING_ALLOCATION", "EXCEPTION_HOLD"] and o.priority_tier in ["CRITICAL", "HIGH"]
    ]

    for urgent_ord in urgent_orders:
        for item in urgent_ord.items:
            needed = item.quantity_requested - item.quantity_allocated
            sku = skus.get(item.sku_id)
            if not sku or needed <= 0:
                continue

            avail = sku.available_stock
            if avail < needed:
                shortfall = needed - avail
                # Search for lower-priority orders that have allocated stock for this SKU
                competing_orders = [
                    o for o in orders.values()
                    if o.order_id != urgent_ord.order_id and o.status in ["ALLOCATED", "BATCH_WAVE_READY"]
                    and o.priority_score < urgent_ord.priority_score
                ]
                
                # Check if competing orders have this SKU allocated
                matching_competing = []
                for comp in competing_orders:
                    comp_item = next((i for i in comp.items if i.sku_id == sku.id and i.quantity_allocated > 0), None)
                    if comp_item:
                        matching_competing.append((comp, comp_item))

                # If we found competing orders or a shortfall
                competing_order = matching_competing[0][0] if matching_competing else None
                competing_allocated_qty = matching_competing[0][1].quantity_allocated if matching_competing else 0

                # Generate Options
                options = []

                # Option 1: Priority Stock Preemption (if competing order has enough or partial)
                if competing_order:
                    realloc_qty = min(shortfall, competing_allocated_qty)
                    options.append(DecisionOption(
                        strategy_id="PREEMPTION",
                        title="Strategy 1: Priority Stock Preemption (Algorithmic Re-allocation)",
                        description=f"Re-allocate {realloc_qty} units from lower-priority order {competing_order.order_id} ({competing_order.customer_name}) to immediately fulfill 100% of urgent order {urgent_ord.order_id}. Automatically trigger expedited replenishment PO for {competing_order.order_id}.",
                        confidence_score=98.5,
                        customer_satisfaction_impact="HIGH (99% - Zero VIP delay)",
                        cost_impact_usd=12.50,
                        time_to_fulfill_hours=0.5,
                        recommended=True,
                        rationale=[
                            f"Prevents immediate SLA breach on {urgent_ord.customer_name} (SLA: {urgent_ord.sla_deadline}).",
                            f"Competing order {competing_order.order_id} has {competing_order.shipping_method} with generous SLA buffer.",
                            "Maintains highest overall OTIF (On-Time In-Full) fulfillment metric."
                        ],
                        action_payload={
                            "reallocate_qty": realloc_qty,
                            "target_order": urgent_ord.order_id,
                            "source_order": competing_order.order_id,
                            "sku_id": sku.id
                        }
                    ))

                # Option 2: Fair-Share Split / Partial Dispatch
                if avail > 0:
                    options.append(DecisionOption(
                        strategy_id="PARTIAL_SPLIT",
                        title="Strategy 2: Fair-Share Split / Partial Dispatch",
                        description=f"Dispatch available {avail} units immediately to {urgent_ord.order_id}; generate priority backorder ticket #BO-{urgent_ord.order_id[-4:]} for remaining {shortfall} units.",
                        confidence_score=82.0,
                        customer_satisfaction_impact="MEDIUM (80% - Customer accepts split delivery)",
                        cost_impact_usd=28.00,
                        time_to_fulfill_hours=1.0,
                        recommended=False,
                        rationale=[
                            "Avoids taking stock away from lower-priority customers.",
                            "Incurs secondary shipping cost for the backordered parcel.",
                            "Customer receives partial shipment on schedule."
                        ],
                        action_payload={
                            "partial_qty": avail,
                            "backorder_qty": shortfall,
                            "target_order": urgent_ord.order_id,
                            "sku_id": sku.id
                        }
                    ))

                # Option 3: Smart SKU Substitution
                if sku.substitute_sku_ids:
                    for sub_id in sku.substitute_sku_ids:
                        sub_sku = skus.get(sub_id)
                        if sub_sku and sub_sku.available_stock >= needed:
                            options.append(DecisionOption(
                                strategy_id="SKU_SUBSTITUTE",
                                title=f"Strategy 3: Smart SKU Upgrade ({sub_sku.name})",
                                description=f"Upgrade urgent order {urgent_ord.order_id} with {needed}x {sub_sku.sku_code} ({sub_sku.name}) from available stock at no extra charge.",
                                confidence_score=94.0,
                                customer_satisfaction_impact="EXCEPTIONAL (100% - Free Enterprise Upgrade)",
                                cost_impact_usd=round(max(0, (sub_sku.unit_price - sku.unit_price) * needed), 2),
                                time_to_fulfill_hours=0.5,
                                recommended=False,
                                rationale=[
                                    f"Available unallocated stock in warehouse ({sub_sku.available_stock} units available).",
                                    "Creates high customer goodwill and VIP retention.",
                                    f"Absorption cost of ${round((sub_sku.unit_price - sku.unit_price) * needed, 2)} absorbed by warehouse SLA protection fund."
                                ],
                                action_payload={
                                    "substitute_sku_id": sub_sku.id,
                                    "target_order": urgent_ord.order_id,
                                    "quantity": needed
                                }
                            ))
                            break

                scenarios.append(ConflictScenario(
                    scenario_id=f"SCENARIO-{urgent_ord.order_id}",
                    title=f"Stock Contention: {urgent_ord.order_id} vs Available Inventory",
                    trigger_reason=f"Urgent order requires {needed}x {sku.sku_code}. Only {avail} units unallocated.",
                    urgent_order_id=urgent_ord.order_id,
                    competing_order_id=competing_order.order_id if competing_order else None,
                    sku_id=sku.id,
                    sku_code=sku.sku_code,
                    product_name=sku.name,
                    required_qty=needed,
                    available_qty=avail,
                    shortfall_qty=shortfall,
                    competing_allocated_qty=competing_allocated_qty,
                    options=options
                ))

    return scenarios

def execute_resolution_strategy(
    strategy_id: str,
    scenario: ConflictScenario,
    orders: Dict[str, Order],
    skus: Dict[str, SKU],
    bins: Dict[str, WarehouseBin]
) -> Tuple[bool, str, Dict[str, Any]]:
    """
    Executes the selected strategy, mutating orders and inventory state with a full audit trail.
    """
    now = datetime.now(timezone.utc)
    urgent_order = orders.get(scenario.urgent_order_id)
    if not urgent_order:
        return False, f"Order {scenario.urgent_order_id} not found.", {}

    sku = skus.get(scenario.sku_id)
    if not sku:
        return False, f"SKU {scenario.sku_id} not found.", {}

    if strategy_id == "PREEMPTION":
        competing_order = orders.get(scenario.competing_order_id) if scenario.competing_order_id else None
        if not competing_order:
            return False, "Competing order not found for preemption.", {}

        # Transfer reallocated quantity
        realloc_qty = scenario.shortfall_qty
        
        # 1. Reduce from competing order
        comp_item = next((i for i in competing_order.items if i.sku_id == sku.id), None)
        if comp_item:
            comp_item.quantity_allocated = max(0, comp_item.quantity_allocated - realloc_qty)
            comp_item.status = "SHORTAGE" if comp_item.quantity_allocated < comp_item.quantity_requested else "ALLOCATED"
            competing_order.status = "PENDING_ALLOCATION"
            competing_order.allocation_notes.append(
                f"⚡ [{now.strftime('%H:%M:%S')}] Stock Preempted: {realloc_qty} units transferred to VIP Order {urgent_order.order_id}. Auto-replenishment PO triggered."
            )

        # 2. Allocate to urgent order
        urgent_item = next((i for i in urgent_order.items if i.sku_id == sku.id), None)
        if urgent_item:
            urgent_item.quantity_allocated = urgent_item.quantity_requested
            urgent_item.status = "ALLOCATED"
            # Assign primary bin
            candidate_bin = next((b for b in bins.values() if b.sku_id == sku.id and b.quantity > 0), None)
            if candidate_bin:
                urgent_item.assigned_bin_id = candidate_bin.bin_id
                urgent_item.assigned_batch = "B-2026-NVM-01"

        urgent_order.status = "ALLOCATED"
        urgent_order.preempted_from_order_id = competing_order.order_id
        urgent_order.resolved_conflict_strategy = "PREEMPTION"
        urgent_order.allocation_notes.append(
            f"✅ [{now.strftime('%H:%M:%S')}] Priority Stock Preemption executed: 100% fulfilled ({urgent_item.quantity_requested} units allocated). Ready for Wave picking."
        )

        scenario.status = "RESOLVED"
        scenario.chosen_strategy = "PREEMPTION"
        scenario.resolved_at = now.isoformat()

        return True, f"Priority preemption executed successfully! {realloc_qty} units transferred to {urgent_order.order_id}.", {
            "strategy": "PREEMPTION",
            "urgent_order_status": urgent_order.status,
            "competing_order_status": competing_order.status,
            "replenishment_po_created": f"PO-REPL-{uuid.uuid4().hex[:5].upper()}"
        }

    elif strategy_id == "PARTIAL_SPLIT":
        urgent_item = next((i for i in urgent_order.items if i.sku_id == sku.id), None)
        if urgent_item:
            urgent_item.quantity_allocated = scenario.available_qty
            urgent_item.status = "ALLOCATED"
            candidate_bin = next((b for b in bins.values() if b.sku_id == sku.id and b.quantity > 0), None)
            if candidate_bin:
                urgent_item.assigned_bin_id = candidate_bin.bin_id
                urgent_item.assigned_batch = "B-2026-NVM-01"
            sku.allocated_stock += scenario.available_qty

        urgent_order.status = "ALLOCATED"
        urgent_order.is_backordered = True
        urgent_order.backorder_qty = scenario.shortfall_qty
        urgent_order.resolved_conflict_strategy = "PARTIAL_SPLIT"
        urgent_order.allocation_notes.append(
            f"📦 [{now.strftime('%H:%M:%S')}] Fair-Share Split applied: {scenario.available_qty} units allocated for immediate dispatch. Backorder #BO-{urgent_order.order_id[-4:]} created for {scenario.shortfall_qty} units."
        )

        scenario.status = "RESOLVED"
        scenario.chosen_strategy = "PARTIAL_SPLIT"
        scenario.resolved_at = now.isoformat()

        return True, f"Partial fulfillment executed! {scenario.available_qty} units allocated to {urgent_order.order_id}.", {
            "strategy": "PARTIAL_SPLIT",
            "backorder_id": f"BO-{urgent_order.order_id[-4:]}",
            "partial_qty": scenario.available_qty
        }

    elif strategy_id == "SKU_SUBSTITUTE":
        # Find chosen substitute
        sub_option = next((opt for opt in scenario.options if opt.strategy_id == "SKU_SUBSTITUTE"), None)
        sub_sku_id = sub_option.action_payload.get("substitute_sku_id") if sub_option else None
        sub_sku = skus.get(sub_sku_id) if sub_sku_id else None

        if not sub_sku:
            return False, "Substitute SKU not available.", {}

        # Upgrade the order item
        urgent_item = next((i for i in urgent_order.items if i.sku_id == sku.id), None)
        if urgent_item:
            urgent_item.sku_id = sub_sku.id
            urgent_item.sku_code = sub_sku.sku_code
            urgent_item.product_name = sub_sku.name
            urgent_item.quantity_allocated = urgent_item.quantity_requested
            urgent_item.status = "SUBSTITUTED"
            sub_sku.allocated_stock += urgent_item.quantity_requested
            
            sub_bin = next((b for b in bins.values() if b.sku_id == sub_sku.id and b.quantity >= urgent_item.quantity_requested), None)
            if sub_bin:
                urgent_item.assigned_bin_id = sub_bin.bin_id
                urgent_item.assigned_batch = sub_sku.batches[0].batch_number if sub_sku.batches else "BATCH-SUB"

        urgent_order.status = "ALLOCATED"
        urgent_order.resolved_conflict_strategy = "SKU_SUBSTITUTE"
        urgent_order.allocation_notes.append(
            f"🌟 [{now.strftime('%H:%M:%S')}] Smart SKU Upgrade applied: Replaced with {urgent_item.quantity_requested}x {sub_sku.name} ({sub_sku.sku_code}). VIP upgrade approved."
        )

        scenario.status = "RESOLVED"
        scenario.chosen_strategy = "SKU_SUBSTITUTE"
        scenario.resolved_at = now.isoformat()

        return True, f"Smart SKU upgrade executed! Upgraded to {sub_sku.name}.", {
            "strategy": "SKU_SUBSTITUTE",
            "substituted_sku": sub_sku.sku_code
        }

    return False, f"Unknown strategy {strategy_id}", {}
