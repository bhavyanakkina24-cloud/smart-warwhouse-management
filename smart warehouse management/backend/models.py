"""
Data Models for NEXUS Smart Warehouse Operations Platform
"""
from typing import List, Dict, Optional, Any, Literal
from pydantic import BaseModel, Field
from datetime import datetime, timezone
import uuid

# --- Enums & Literals ---
OrderPriority = Literal["CRITICAL", "HIGH", "MEDIUM", "LOW"]
OrderStatus = Literal[
    "PENDING_ALLOCATION",
    "ALLOCATED",
    "BATCH_WAVE_READY",
    "PICKING",
    "PACKED",
    "QA_PASSED",
    "DISPATCH_READY",
    "DISPATCHED",
    "EXCEPTION_HOLD",
    "CANCELLED"
]
CustomerTier = Literal["ENTERPRISE_VIP", "PRIORITY", "STANDARD"]
ShippingMethod = Literal["EXPRESS_SAME_DAY", "EXPRESS_NEXT_DAY", "STANDARD_GROUND", "FREIGHT"]
ZoneType = Literal["ZONE_A_FAST_PICK", "ZONE_B_STANDARD", "ZONE_C_BULK", "COLD_STORAGE", "HAZMAT_SECURED", "QUARANTINE"]
ExceptionType = Literal["DAMAGED_ITEM", "MISSING_ITEM", "BARCODE_MISMATCH", "EXPIRED_BATCH", "BIN_BLOCKED"]
ExceptionStatus = Literal["DETECTED", "EVALUATING", "AUTO_RESOLVED", "MANUALLY_RESOLVED", "QUARANTINED"]

# --- Inventory & Bins ---
class BatchInfo(BaseModel):
    batch_number: str
    quantity: int
    expiry_date: str # YYYY-MM-DD
    received_date: str # YYYY-MM-DD
    quality_grade: str = "A"

class SKU(BaseModel):
    id: str
    sku_code: str
    name: str
    category: str
    unit_price: float
    weight_kg: float
    dimensions_cm: Dict[str, float] = Field(default_factory=lambda: {"length": 10.0, "width": 10.0, "height": 10.0})
    total_stock: int
    allocated_stock: int = 0
    quarantine_stock: int = 0
    reorder_point: int
    safety_stock: int
    lead_time_days: int = 3
    daily_velocity: float = 5.0 # avg units sold/day
    batches: List[BatchInfo] = Field(default_factory=list)
    substitute_sku_ids: List[str] = Field(default_factory=list)
    zone_preference: ZoneType = "ZONE_A_FAST_PICK"
    requires_cold_storage: bool = False
    is_hazmat: bool = False

    @property
    def available_stock(self) -> int:
        return max(0, self.total_stock - self.allocated_stock - self.quarantine_stock)

class WarehouseBin(BaseModel):
    bin_id: str # e.g. A1-02-B (Aisle A, Bay 1, Shelf 2, Level B)
    zone: ZoneType
    aisle: str
    bay: int
    shelf_level: int
    grid_x: int # X coordinate for 2D/3D Map
    grid_y: int # Y coordinate for 2D/3D Map
    capacity_units: int = 100
    sku_id: Optional[str] = None
    sku_code: Optional[str] = None
    quantity: int = 0
    is_quarantined: bool = False
    is_blocked: bool = False
    temperature_celsius: Optional[float] = None
    pick_frequency_score: float = 0.0 # for heatmaps

# --- Orders ---
class OrderItem(BaseModel):
    sku_id: str
    sku_code: str
    product_name: str
    quantity_requested: int
    quantity_allocated: int = 0
    quantity_picked: int = 0
    assigned_bin_id: Optional[str] = None
    assigned_batch: Optional[str] = None
    status: Literal["PENDING", "ALLOCATED", "PICKED", "SHORTAGE", "SUBSTITUTED"] = "PENDING"
    unit_price: float = 0.0
    weight_kg: float = 0.5

class Order(BaseModel):
    order_id: str = Field(default_factory=lambda: f"ORD-{uuid.uuid4().hex[:6].upper()}")
    customer_name: str
    customer_tier: CustomerTier = "STANDARD"
    items: List[OrderItem]
    status: OrderStatus = "PENDING_ALLOCATION"
    priority_tier: OrderPriority = "MEDIUM"
    priority_score: float = 50.0 # 0 to 100 calculated dynamically
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    sla_deadline: str # ISO Timestamp
    shipping_method: ShippingMethod = "STANDARD_GROUND"
    destination_city: str = "New York, NY"
    total_weight_kg: float = 0.0
    total_value: float = 0.0
    assigned_wave_id: Optional[str] = None
    assigned_picker_id: Optional[str] = None
    assigned_packer_id: Optional[str] = None
    box_recommendation: Optional[Dict[str, Any]] = None
    tracking_number: Optional[str] = None
    carrier: Optional[str] = None
    dock_assigned: Optional[str] = None
    allocation_notes: List[str] = Field(default_factory=list)
    preempted_from_order_id: Optional[str] = None
    is_backordered: bool = False
    backorder_qty: int = 0
    resolved_conflict_strategy: Optional[str] = None

# --- Picking & Packing ---
class PickItemTask(BaseModel):
    order_id: str
    sku_id: str
    sku_code: str
    product_name: str
    bin_id: str
    quantity: int
    picked_qty: int = 0
    sequence_order: int
    grid_x: int
    grid_y: int
    is_completed: bool = False
    exception_reported: bool = False

class PickWave(BaseModel):
    wave_id: str = Field(default_factory=lambda: f"WAVE-{uuid.uuid4().hex[:5].upper()}")
    order_ids: List[str]
    tasks: List[PickItemTask]
    assigned_picker_id: Optional[str] = None
    picker_name: Optional[str] = None
    status: Literal["QUEUED", "IN_PROGRESS", "COMPLETED", "EXCEPTION"] = "QUEUED"
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    total_steps: int = 0
    completed_steps: int = 0
    estimated_duration_mins: int = 15

class PickerWorker(BaseModel):
    id: str
    name: str
    status: Literal["AVAILABLE", "PICKING", "PACKING", "ON_BREAK"] = "AVAILABLE"
    current_wave_id: Optional[str] = None
    current_bin_id: Optional[str] = None
    grid_x: int = 0
    grid_y: int = 0
    items_picked_shift: int = 0
    avg_pick_time_sec: float = 24.0

# --- Exceptions & Quality Check ---
class WarehouseException(BaseModel):
    exception_id: str = Field(default_factory=lambda: f"EXC-{uuid.uuid4().hex[:6].upper()}")
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    order_id: Optional[str] = None
    sku_id: str
    sku_code: str
    bin_id: str
    type: ExceptionType
    status: ExceptionStatus = "DETECTED"
    affected_quantity: int
    reported_by: str = "Worker Scanner #04"
    details: str
    auto_decision_taken: Optional[str] = None
    alternative_bin_id: Optional[str] = None
    replacement_sku_id: Optional[str] = None

# --- Decision Engine Models ---
class DecisionOption(BaseModel):
    strategy_id: str # PREEMPTION, PARTIAL_SPLIT, SKU_SUBSTITUTE, CROSS_DOCK
    title: str
    description: str
    confidence_score: float # 0 to 100%
    customer_satisfaction_impact: str # "HIGH (98%)", "MEDIUM (85%)"
    cost_impact_usd: float
    time_to_fulfill_hours: float
    recommended: bool = False
    action_payload: Dict[str, Any] = Field(default_factory=dict)
    rationale: List[str] = Field(default_factory=list)

class ConflictScenario(BaseModel):
    scenario_id: str
    title: str
    trigger_reason: str
    urgent_order_id: str
    competing_order_id: Optional[str] = None
    sku_id: str
    sku_code: str
    product_name: str
    required_qty: int
    available_qty: int
    shortfall_qty: int
    competing_allocated_qty: int
    options: List[DecisionOption]
    status: Literal["ACTIVE", "RESOLVED", "IGNORED"] = "ACTIVE"
    chosen_strategy: Optional[str] = None
    resolved_at: Optional[str] = None

# --- Dispatch & Docks ---
class DispatchDock(BaseModel):
    dock_id: str # DOCK-1, DOCK-2, DOCK-3
    carrier_name: str # FedEx Express, DHL Worldwide, Ground Logistics
    max_capacity_packages: int = 50
    current_packages: int = 0
    next_departure: str # ISO or HH:MM countdown
    status: Literal["OPEN", "LOADING", "DEPARTING", "CLOSED"] = "OPEN"
    assigned_orders: List[str] = Field(default_factory=list)

# --- System Analytics & Telemetry ---
class WarehouseMetrics(BaseModel):
    total_orders_today: int = 142
    fulfilled_orders: int = 118
    active_orders: int = 24
    otif_rate: float = 98.4 # On-Time In-Full percentage
    avg_cycle_time_mins: float = 34.2
    active_exceptions: int = 2
    quarantined_items: int = 8
    inventory_accuracy: float = 99.6
    dock_utilization_pct: float = 72.0
    bottlenecks: List[Dict[str, Any]] = Field(default_factory=list)
