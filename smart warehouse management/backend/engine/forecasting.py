"""
Demand Forecasting, Reorder Point (ROP) & Predictive Replenishment Engine
"""
from typing import Dict, List, Any
import math
import uuid
from datetime import datetime, timedelta, timezone
from backend.models import SKU

# Standard normal service factor for 95% service level = 1.645, 99% = 2.33
SERVICE_LEVEL_Z = 1.65

def calculate_reorder_point(
    daily_velocity: float,
    lead_time_days: int,
    demand_std_dev: float = 1.2
) -> Dict[str, Any]:
    """
    Computes dynamic Reorder Point (ROP):
    Lead Time Demand (LTD) = d * L
    Safety Stock (SS) = Z * sqrt(L * sigma_d^2)
    ROP = LTD + SS
    """
    lead_time_demand = daily_velocity * lead_time_days
    safety_stock = math.ceil(SERVICE_LEVEL_Z * math.sqrt(lead_time_days * (demand_std_dev ** 2)))
    rop = math.ceil(lead_time_demand + safety_stock)

    return {
        "lead_time_demand": round(lead_time_demand, 1),
        "safety_stock": safety_stock,
        "reorder_point": rop,
        "recommended_order_qty": math.ceil(daily_velocity * 14) # 2-week economic batch
    }

def check_low_stock_and_replenish(skus: Dict[str, SKU]) -> List[Dict[str, Any]]:
    """
    Evaluates all SKUs against their ROP and returns replenishment alerts and PO recommendations.
    """
    alerts = []
    for sku in skus.values():
        avail = sku.available_stock
        is_low = avail <= sku.reorder_point
        is_critical = avail <= sku.safety_stock

        if is_low or is_critical:
            forecast = calculate_reorder_point(sku.daily_velocity, sku.lead_time_days)
            days_of_supply = round(avail / max(0.1, sku.daily_velocity), 1)

            alerts.append({
                "sku_id": sku.id,
                "sku_code": sku.sku_code,
                "name": sku.name,
                "available_stock": avail,
                "reorder_point": sku.reorder_point,
                "safety_stock": sku.safety_stock,
                "days_of_supply": days_of_supply,
                "urgency": "CRITICAL_STOCKOUT_RISK" if is_critical else "LOW_STOCK_REORDER",
                "recommended_po_qty": forecast["recommended_order_qty"],
                "estimated_lead_days": sku.lead_time_days,
                "supplier_cost_est": round(forecast["recommended_order_qty"] * sku.unit_price * 0.65, 2)
            })

    return alerts
