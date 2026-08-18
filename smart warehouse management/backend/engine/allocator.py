"""
Dynamic Priority Scoring & Intelligent Stock Allocator (FIFO/FEFO)
"""
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional, Tuple
from backend.models import Order, OrderItem, SKU, WarehouseBin, OrderPriority

# Dynamic Priority Weight Configuration
WEIGHT_SLA = 0.40       # Urgency / remaining time to SLA deadline
WEIGHT_TIER = 0.30      # Customer relationship tier
WEIGHT_VALUE = 0.15     # Total economic order value
WEIGHT_SHIPPING = 0.15  # Express vs Standard

TIER_SCORES = {
    "ENTERPRISE_VIP": 100.0,
    "PRIORITY": 75.0,
    "STANDARD": 40.0
}

SHIPPING_SCORES = {
    "EXPRESS_SAME_DAY": 100.0,
    "EXPRESS_NEXT_DAY": 80.0,
    "STANDARD_GROUND": 40.0,
    "FREIGHT": 50.0
}

def calculate_priority_score(order: Order) -> Tuple[float, OrderPriority]:
    """
    Computes a normalized dynamic priority score (0 to 100) and assigns priority tier.
    """
    now = datetime.now(timezone.utc)
    try:
        sla_dt = datetime.fromisoformat(order.sla_deadline)
        hours_remaining = max(0.1, (sla_dt - now).total_seconds() / 3600.0)
    except Exception:
        hours_remaining = 24.0

    # Urgency curve: <= 2 hours is 100, 24 hours is 50, > 72 hours is 10
    if hours_remaining <= 2.0:
        sla_score = 100.0
    elif hours_remaining <= 6.0:
        sla_score = 90.0
    elif hours_remaining <= 12.0:
        sla_score = 75.0
    elif hours_remaining <= 24.0:
        sla_score = 55.0
    elif hours_remaining <= 48.0:
        sla_score = 35.0
    else:
        sla_score = 15.0

    tier_score = TIER_SCORES.get(order.customer_tier, 40.0)
    shipping_score = SHIPPING_SCORES.get(order.shipping_method, 40.0)
    
    # Value score: maxed at $2,000 order
    val_score = min(100.0, (order.total_value / 2000.0) * 100.0)

    raw_score = (
        (sla_score * WEIGHT_SLA) +
        (tier_score * WEIGHT_TIER) +
        (val_score * WEIGHT_VALUE) +
        (shipping_score * WEIGHT_SHIPPING)
    )
    final_score = round(max(5.0, min(100.0, raw_score)), 1)

    if final_score >= 85.0:
        tier = "CRITICAL"
    elif final_score >= 65.0:
        tier = "HIGH"
    elif final_score >= 40.0:
        tier = "MEDIUM"
    else:
        tier = "LOW"

    return final_score, tier

def allocate_order_stock(
    order: Order,
    skus: Dict[str, SKU],
    bins: Dict[str, WarehouseBin]
) -> Tuple[bool, List[str]]:
    """
    Attempts to allocate stock for all items in an order using FEFO (First-Expired-First-Out).
    Returns (success: bool, allocation_logs: List[str]).
    """
    logs = []
    all_allocated = True

    # 1. Update priority score first
    score, tier = calculate_priority_score(order)
    order.priority_score = score
    order.priority_tier = tier

    # 2. Check each requested item
    for item in order.items:
        sku = skus.get(item.sku_id)
        if not sku:
            logs.append(f"❌ SKU {item.sku_code} not found in inventory catalog.")
            all_allocated = False
            item.status = "SHORTAGE"
            continue

        needed = item.quantity_requested - item.quantity_allocated
        if needed <= 0:
            continue

        # Check unallocated available stock
        avail = sku.available_stock
        if avail < needed:
            logs.append(f"⚠️ Stock Shortage for {sku.name} ({sku.sku_code}): Needed {needed}, Available unallocated {avail}.")
            all_allocated = False
            item.status = "SHORTAGE"
            continue

        # Find best bin using FEFO & Proximity
        # Sort batches by expiry date
        sorted_batches = sorted(sku.batches, key=lambda b: b.expiry_date)
        target_batch = sorted_batches[0].batch_number if sorted_batches else "DEFAULT-BATCH"

        # Find candidate bins with available stock
        candidate_bins = [
            b for b in bins.values()
            if b.sku_id == sku.id and not b.is_quarantined and not b.is_blocked and b.quantity >= needed
        ]
        if not candidate_bins:
            # Check any bin with at least 1 unit
            candidate_bins = [
                b for b in bins.values()
                if b.sku_id == sku.id and not b.is_quarantined and not b.is_blocked and b.quantity > 0
            ]

        if not candidate_bins:
            logs.append(f"⚠️ No active bins found with physical stock for {sku.sku_code}.")
            all_allocated = False
            item.status = "SHORTAGE"
            continue

        chosen_bin = candidate_bins[0]
        # Reserve stock on SKU
        sku.allocated_stock += needed
        item.quantity_allocated += needed
        item.assigned_bin_id = chosen_bin.bin_id
        item.assigned_batch = target_batch
        item.status = "ALLOCATED"
        logs.append(f"✅ Allocated {needed}x {sku.sku_code} from Bin {chosen_bin.bin_id} (Batch: {target_batch}, Zone: {chosen_bin.zone}).")

    if all_allocated:
        order.status = "ALLOCATED"
        logs.append("📦 All line items successfully allocated. Order ready for wave generation.")
    else:
        order.status = "PENDING_ALLOCATION"
        order.allocation_notes.extend(logs)

    return all_allocated, logs
