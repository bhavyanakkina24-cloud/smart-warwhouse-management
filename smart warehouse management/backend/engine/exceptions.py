"""
Warehouse Anomaly & Exception Resolution Pipeline
Handles Damaged, Missing, Mismatched, or Expired Items with automated quarantine & re-allocation.
"""
from typing import Dict, Tuple, Optional, Any
from datetime import datetime, timezone
import uuid

from backend.models import (
    WarehouseException, ExceptionType, Order, SKU, WarehouseBin, PickWave
)

def report_and_resolve_exception(
    exception_type: ExceptionType,
    order_id: Optional[str],
    sku_id: str,
    bin_id: str,
    quantity: int,
    reported_by: str,
    details: str,
    orders: Dict[str, Order],
    skus: Dict[str, SKU],
    bins: Dict[str, WarehouseBin],
    waves: Dict[str, PickWave]
) -> Tuple[WarehouseException, Dict[str, Any]]:
    """
    Executes the Exception -> Decision -> Resolution workflow:
    1. Records exception with timestamp and worker ID.
    2. Moves affected inventory to quarantine stock.
    3. Finds alternative backup bin for active orders/waves.
    4. Updates active wave pick tasks with zero downtime.
    """
    now = datetime.now(timezone.utc)
    sku = skus.get(sku_id)
    bin_obj = bins.get(bin_id)
    sku_code = sku.sku_code if sku else "UNKNOWN"

    exc_id = f"EXC-{uuid.uuid4().hex[:6].upper()}"
    resolution_data = {}

    # 1. Adjust inventory: isolate damaged/missing units
    if sku:
        sku.quarantine_stock += quantity
        sku.total_stock = max(0, sku.total_stock)

    if bin_obj:
        bin_obj.quantity = max(0, bin_obj.quantity - quantity)
        if bin_obj.quantity == 0 and exception_type == "DAMAGED_ITEM":
            bin_obj.is_quarantined = True

    # 2. Put into Quarantine bay
    quarantine_bin = next((b for b in bins.values() if b.zone == "QUARANTINE" and b.quantity + quantity <= b.capacity_units), None)
    if quarantine_bin:
        quarantine_bin.quantity += quantity
        quarantine_bin.sku_id = sku_id
        quarantine_bin.sku_code = sku_code

    # 3. If tied to an active order/wave, find alternative stock
    alternate_bin = None
    if sku:
        candidate_bins = [
            b for b in bins.values()
            if b.sku_id == sku.id and b.bin_id != bin_id and not b.is_quarantined and not b.is_blocked and b.quantity >= quantity
        ]
        if candidate_bins:
            alternate_bin = candidate_bins[0]

    decision_summary = ""
    if alternate_bin:
        decision_summary = f"Automated Resolution: Quarantined {quantity} units to {quarantine_bin.bin_id if quarantine_bin else 'QR-01'}. Auto-reassigned pick path to backup Bin {alternate_bin.bin_id} (Zone: {alternate_bin.zone}). Zero delivery delay."
        status = "AUTO_RESOLVED"
        resolution_data = {
            "action": "AUTO_REASSIGN_BACKUP_BIN",
            "backup_bin_id": alternate_bin.bin_id,
            "backup_grid": (alternate_bin.grid_x, alternate_bin.grid_y)
        }

        # Update order item bin assignment
        if order_id and order_id in orders:
            ord_obj = orders[order_id]
            for itm in ord_obj.items:
                if itm.sku_id == sku_id:
                    itm.assigned_bin_id = alternate_bin.bin_id
            ord_obj.allocation_notes.append(f"🔄 [{now.strftime('%H:%M:%S')}] Exception Resolved: Pick location shifted to {alternate_bin.bin_id}.")

        # Update active wave task if exists
        for wave in waves.values():
            if wave.status in ["QUEUED", "IN_PROGRESS"]:
                for task in wave.tasks:
                    if task.bin_id == bin_id and task.sku_id == sku_id:
                        task.bin_id = alternate_bin.bin_id
                        task.grid_x = alternate_bin.grid_x
                        task.grid_y = alternate_bin.grid_y
                        task.exception_reported = True
    else:
        decision_summary = f"Stock Shortage Alert: Quarantined {quantity} units. No backup bin in warehouse. Order placed on EXCEPTION_HOLD for supervisor review / supplier rush PO."
        status = "DETECTED"
        resolution_data = {
            "action": "HOLD_FOR_DECISION_ENGINE",
            "stockout_shortfall": quantity
        }
        if order_id and order_id in orders:
            orders[order_id].status = "EXCEPTION_HOLD"

    exception_record = WarehouseException(
        exception_id=exc_id,
        timestamp=now.isoformat(),
        order_id=order_id,
        sku_id=sku_id,
        sku_code=sku_code,
        bin_id=bin_id,
        type=exception_type,
        status=status,
        affected_quantity=quantity,
        reported_by=reported_by,
        details=details,
        auto_decision_taken=decision_summary,
        alternative_bin_id=alternate_bin.bin_id if alternate_bin else None
    )

    return exception_record, resolution_data
