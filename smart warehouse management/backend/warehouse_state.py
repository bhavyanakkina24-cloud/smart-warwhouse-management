"""
Warehouse State Manager & Seed Data for NEXUS WMS
"""
import uuid
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional, Any
from backend.models import (
    SKU, BatchInfo, WarehouseBin, Order, OrderItem,
    PickWave, PickItemTask, PickerWorker, WarehouseException,
    ConflictScenario, DecisionOption, DispatchDock, WarehouseMetrics
)

class WarehouseState:
    def __init__(self):
        self.skus: Dict[str, SKU] = {}
        self.bins: Dict[str, WarehouseBin] = {}
        self.orders: Dict[str, Order] = {}
        self.waves: Dict[str, PickWave] = {}
        self.pickers: Dict[str, PickerWorker] = {}
        self.exceptions: Dict[str, WarehouseException] = {}
        self.conflict_scenarios: Dict[str, ConflictScenario] = {}
        self.docks: Dict[str, DispatchDock] = {}
        self.event_logs: List[Dict[str, Any]] = []
        self.metrics: WarehouseMetrics = WarehouseMetrics()
        self.simulation_speed: int = 1 # 1x, 5x, 20x
        
        self.initialize_seed_data()

    def log_event(self, category: str, message: str, level: str = "INFO", details: Optional[Dict[str, Any]] = None):
        entry = {
            "id": f"EVT-{uuid.uuid4().hex[:6].upper()}",
            "timestamp": datetime.now(timezone.utc).strftime("%H:%M:%S"),
            "category": category,
            "message": message,
            "level": level,
            "details": details or {}
        }
        self.event_logs.insert(0, entry)
        if len(self.event_logs) > 200:
            self.event_logs.pop()

    def initialize_seed_data(self):
        now = datetime.now(timezone.utc)

        # --- 1. SKUs ---
        sku_data = [
            SKU(
                id="sku-1",
                sku_code="SKU-PRO-NVME",
                name="UltraPro 1TB Gen4 NVMe SSD",
                category="Electronics",
                unit_price=149.99,
                weight_kg=0.08,
                dimensions_cm={"length": 8.0, "width": 2.2, "height": 0.5},
                total_stock=12,
                allocated_stock=5, # 5 allocated to low priority order, leaving 7 unallocated
                quarantine_stock=0,
                reorder_point=15,
                safety_stock=8,
                lead_time_days=2,
                daily_velocity=6.5,
                zone_preference="ZONE_A_FAST_PICK",
                substitute_sku_ids=["sku-2", "sku-5"],
                batches=[
                    BatchInfo(batch_number="B-2026-NVM-01", quantity=7, expiry_date="2028-12-31", received_date="2026-06-01"),
                    BatchInfo(batch_number="B-2026-NVM-02", quantity=5, expiry_date="2028-10-15", received_date="2026-05-15") # FEFO prioritized
                ]
            ),
            SKU(
                id="sku-2",
                sku_code="SKU-PRO-NVME-2T",
                name="UltraPro 2TB Gen4 NVMe SSD (Premium Substitute)",
                category="Electronics",
                unit_price=229.99,
                weight_kg=0.09,
                dimensions_cm={"length": 8.0, "width": 2.2, "height": 0.5},
                total_stock=24,
                allocated_stock=2,
                quarantine_stock=0,
                reorder_point=10,
                safety_stock=5,
                lead_time_days=3,
                daily_velocity=3.2,
                zone_preference="ZONE_A_FAST_PICK",
                substitute_sku_ids=["sku-1"],
                batches=[
                    BatchInfo(batch_number="B-2026-2TB-01", quantity=24, expiry_date="2029-01-01", received_date="2026-07-01")
                ]
            ),
            SKU(
                id="sku-3",
                sku_code="SKU-COLD-BIOVEX",
                name="BioVex Thermal Vaccine Syringes (Cold Chain)",
                category="Pharmaceuticals",
                unit_price=420.00,
                weight_kg=0.35,
                dimensions_cm={"length": 15.0, "width": 10.0, "height": 6.0},
                total_stock=45,
                allocated_stock=10,
                quarantine_stock=2,
                reorder_point=20,
                safety_stock=15,
                lead_time_days=4,
                daily_velocity=8.0,
                zone_preference="COLD_STORAGE",
                requires_cold_storage=True,
                batches=[
                    BatchInfo(batch_number="B-BIO-901", quantity=25, expiry_date="2026-09-30", received_date="2026-06-10"), # Fast expiring!
                    BatchInfo(batch_number="B-BIO-902", quantity=20, expiry_date="2027-01-15", received_date="2026-07-01")
                ]
            ),
            SKU(
                id="sku-4",
                sku_code="SKU-ROBO-DRONE",
                name="AeroGlide Autonomous Inspection Drone",
                category="Robotics & Hardware",
                unit_price=899.00,
                weight_kg=2.40,
                dimensions_cm={"length": 35.0, "width": 35.0, "height": 18.0},
                total_stock=18,
                allocated_stock=4,
                quarantine_stock=0,
                reorder_point=8,
                safety_stock=4,
                lead_time_days=7,
                daily_velocity=2.0,
                zone_preference="HAZMAT_SECURED",
                is_hazmat=True,
                batches=[
                    BatchInfo(batch_number="B-DRN-2026", quantity=18, expiry_date="2030-01-01", received_date="2026-05-01")
                ]
            ),
            SKU(
                id="sku-5",
                sku_code="SKU-HYPER-DDR5",
                name="HyperSpeed 32GB DDR5 RAM Kit (2x16GB)",
                category="Electronics",
                unit_price=119.50,
                weight_kg=0.12,
                dimensions_cm={"length": 13.5, "width": 4.0, "height": 1.0},
                total_stock=60,
                allocated_stock=15,
                quarantine_stock=0,
                reorder_point=25,
                safety_stock=12,
                lead_time_days=3,
                daily_velocity=12.0,
                zone_preference="ZONE_A_FAST_PICK",
                batches=[
                    BatchInfo(batch_number="B-DDR5-88", quantity=60, expiry_date="2029-05-01", received_date="2026-06-20")
                ]
            ),
            SKU(
                id="sku-6",
                sku_code="SKU-IND-POWERHUB",
                name="Titan Industrial 1000W Power Station",
                category="Heavy Hardware",
                unit_price=650.00,
                weight_kg=14.2,
                dimensions_cm={"length": 45.0, "width": 30.0, "height": 32.0},
                total_stock=14,
                allocated_stock=6,
                quarantine_stock=0,
                reorder_point=10,
                safety_stock=5,
                lead_time_days=5,
                daily_velocity=1.8,
                zone_preference="ZONE_C_BULK",
                batches=[
                    BatchInfo(batch_number="B-PWR-041", quantity=14, expiry_date="2032-01-01", received_date="2026-04-10")
                ]
            ),
            SKU(
                id="sku-7",
                sku_code="SKU-OPTIC-SENS",
                name="Precision LiDAR Spatial Optical Sensor",
                category="Robotics & Hardware",
                unit_price=320.00,
                weight_kg=0.45,
                dimensions_cm={"length": 10.0, "width": 8.0, "height": 5.0},
                total_stock=32,
                allocated_stock=8,
                quarantine_stock=1,
                reorder_point=12,
                safety_stock=6,
                lead_time_days=4,
                daily_velocity=4.0,
                zone_preference="ZONE_B_STANDARD",
                batches=[
                    BatchInfo(batch_number="B-LDR-701", quantity=32, expiry_date="2029-09-01", received_date="2026-07-15")
                ]
            )
        ]
        self.skus = {s.id: s for s in sku_data}

        # --- 2. Warehouse Bins Layout (Digital Twin Grid) ---
        # Grid: 10 columns (X: 0..9) x 6 rows (Y: 0..5)
        # Layout:
        # Aisle A (X: 1, 2) - Fast Pick (Zone A)
        # Aisle B (X: 4, 5) - Standard (Zone B)
        # Aisle C (X: 7, 8) - Bulk / Heavy (Zone C)
        # Cold Storage (X: 1..3, Y: 0)
        # Hazmat / High-Value (X: 4..6, Y: 0)
        # Quarantine Bay (X: 8..9, Y: 0)
        # Packing Tables (X: 2..5, Y: 5)
        # Loading Docks (X: 6..9, Y: 5)

        bins_init = [
            # Aisle A - Fast Pick
            WarehouseBin(bin_id="A1-01-A", zone="ZONE_A_FAST_PICK", aisle="A", bay=1, shelf_level=1, grid_x=1, grid_y=1, capacity_units=100, sku_id="sku-1", sku_code="SKU-PRO-NVME", quantity=7, pick_frequency_score=94.0),
            WarehouseBin(bin_id="A1-01-B", zone="ZONE_A_FAST_PICK", aisle="A", bay=1, shelf_level=2, grid_x=1, grid_y=2, capacity_units=100, sku_id="sku-1", sku_code="SKU-PRO-NVME", quantity=5, pick_frequency_score=88.0), # Reserve/Allocated
            WarehouseBin(bin_id="A1-02-A", zone="ZONE_A_FAST_PICK", aisle="A", bay=2, shelf_level=1, grid_x=2, grid_y=1, capacity_units=100, sku_id="sku-2", sku_code="SKU-PRO-NVME-2T", quantity=24, pick_frequency_score=76.0),
            WarehouseBin(bin_id="A1-02-B", zone="ZONE_A_FAST_PICK", aisle="A", bay=2, shelf_level=2, grid_x=2, grid_y=2, capacity_units=100, sku_id="sku-5", sku_code="SKU-HYPER-DDR5", quantity=30, pick_frequency_score=91.0),
            WarehouseBin(bin_id="A1-03-A", zone="ZONE_A_FAST_PICK", aisle="A", bay=3, shelf_level=1, grid_x=1, grid_y=3, capacity_units=100, sku_id="sku-5", sku_code="SKU-HYPER-DDR5", quantity=30, pick_frequency_score=85.0),
            WarehouseBin(bin_id="A1-03-B", zone="ZONE_A_FAST_PICK", aisle="A", bay=3, shelf_level=2, grid_x=2, grid_y=3, capacity_units=100, sku_id=None, sku_code=None, quantity=0, pick_frequency_score=10.0),

            # Aisle B - Standard Zone
            WarehouseBin(bin_id="B2-01-A", zone="ZONE_B_STANDARD", aisle="B", bay=1, shelf_level=1, grid_x=4, grid_y=1, capacity_units=100, sku_id="sku-7", sku_code="SKU-OPTIC-SENS", quantity=16, pick_frequency_score=62.0),
            WarehouseBin(bin_id="B2-01-B", zone="ZONE_B_STANDARD", aisle="B", bay=1, shelf_level=2, grid_x=4, grid_y=2, capacity_units=100, sku_id="sku-7", sku_code="SKU-OPTIC-SENS", quantity=16, pick_frequency_score=58.0),
            WarehouseBin(bin_id="B2-02-A", zone="ZONE_B_STANDARD", aisle="B", bay=2, shelf_level=1, grid_x=5, grid_y=1, capacity_units=100, sku_id=None, sku_code=None, quantity=0, pick_frequency_score=15.0),
            WarehouseBin(bin_id="B2-02-B", zone="ZONE_B_STANDARD", aisle="B", bay=2, shelf_level=2, grid_x=5, grid_y=2, capacity_units=100, sku_id=None, sku_code=None, quantity=0, pick_frequency_score=12.0),
            WarehouseBin(bin_id="B2-03-A", zone="ZONE_B_STANDARD", aisle="B", bay=3, shelf_level=1, grid_x=4, grid_y=3, capacity_units=100, sku_id=None, sku_code=None, quantity=0, pick_frequency_score=20.0),
            WarehouseBin(bin_id="B2-03-B", zone="ZONE_B_STANDARD", aisle="B", bay=3, shelf_level=2, grid_x=5, grid_y=3, capacity_units=100, sku_id=None, sku_code=None, quantity=0, pick_frequency_score=18.0),

            # Aisle C - Bulk Heavy
            WarehouseBin(bin_id="C3-01-A", zone="ZONE_C_BULK", aisle="C", bay=1, shelf_level=1, grid_x=7, grid_y=1, capacity_units=50, sku_id="sku-6", sku_code="SKU-IND-POWERHUB", quantity=14, pick_frequency_score=45.0),
            WarehouseBin(bin_id="C3-01-B", zone="ZONE_C_BULK", aisle="C", bay=1, shelf_level=2, grid_x=7, grid_y=2, capacity_units=50, sku_id=None, sku_code=None, quantity=0, pick_frequency_score=15.0),
            WarehouseBin(bin_id="C3-02-A", zone="ZONE_C_BULK", aisle="C", bay=2, shelf_level=1, grid_x=8, grid_y=1, capacity_units=50, sku_id=None, sku_code=None, quantity=0, pick_frequency_score=10.0),
            WarehouseBin(bin_id="C3-02-B", zone="ZONE_C_BULK", aisle="C", bay=2, shelf_level=2, grid_x=8, grid_y=2, capacity_units=50, sku_id=None, sku_code=None, quantity=0, pick_frequency_score=12.0),

            # Cold Storage Zone (Y = 0)
            WarehouseBin(bin_id="COLD-01-A", zone="COLD_STORAGE", aisle="Z-COLD", bay=1, shelf_level=1, grid_x=1, grid_y=0, capacity_units=60, sku_id="sku-3", sku_code="SKU-COLD-BIOVEX", quantity=25, temperature_celsius=3.4, pick_frequency_score=78.0),
            WarehouseBin(bin_id="COLD-01-B", zone="COLD_STORAGE", aisle="Z-COLD", bay=1, shelf_level=2, grid_x=2, grid_y=0, capacity_units=60, sku_id="sku-3", sku_code="SKU-COLD-BIOVEX", quantity=20, temperature_celsius=3.6, pick_frequency_score=71.0),

            # Hazmat / Secured Zone (Y = 0)
            WarehouseBin(bin_id="HAZ-01-A", zone="HAZMAT_SECURED", aisle="Z-HAZ", bay=1, shelf_level=1, grid_x=4, grid_y=0, capacity_units=40, sku_id="sku-4", sku_code="SKU-ROBO-DRONE", quantity=18, pick_frequency_score=52.0),
            WarehouseBin(bin_id="HAZ-01-B", zone="HAZMAT_SECURED", aisle="Z-HAZ", bay=1, shelf_level=2, grid_x=5, grid_y=0, capacity_units=40, sku_id=None, sku_code=None, quantity=0, pick_frequency_score=10.0),

            # Quarantine Bay (Y = 0)
            WarehouseBin(bin_id="QR-01-A", zone="QUARANTINE", aisle="Z-QR", bay=1, shelf_level=1, grid_x=8, grid_y=0, capacity_units=30, sku_id="sku-3", sku_code="SKU-COLD-BIOVEX", quantity=2, is_quarantined=True, pick_frequency_score=5.0),
            WarehouseBin(bin_id="QR-01-B", zone="QUARANTINE", aisle="Z-QR", bay=1, shelf_level=2, grid_x=9, grid_y=0, capacity_units=30, sku_id="sku-7", sku_code="SKU-OPTIC-SENS", quantity=1, is_quarantined=True, pick_frequency_score=5.0),
        ]
        self.bins = {b.bin_id: b for b in bins_init}

        # --- 3. Seed Orders (Including the Hackathon Competitive Conflict Scenario) ---
        # Urgent Order ORD-901: Needs 10x SKU-PRO-NVME (Only 7 available unallocated)
        # Low-Priority Order ORD-402: Currently allocated 5x SKU-PRO-NVME
        
        ord_urgent = Order(
            order_id="ORD-901-URGENT",
            customer_name="Apex Global Cloud Datacenters (Tier 1 VIP)",
            customer_tier="ENTERPRISE_VIP",
            priority_tier="CRITICAL",
            priority_score=96.5,
            status="PENDING_ALLOCATION",
            created_at=(now - timedelta(minutes=15)).isoformat(),
            sla_deadline=(now + timedelta(hours=2)).isoformat(), # SLA breach in 2h!
            shipping_method="EXPRESS_SAME_DAY",
            destination_city="San Jose, CA",
            total_weight_kg=0.8,
            total_value=1499.90,
            allocation_notes=[
                "🚨 STOCK DEFICIT: Requested 10 units of SKU-PRO-NVME. Only 7 unallocated units in bin A1-01-A.",
                "⚡ Conflict Detected: Competing standard order ORD-402 holds 5 units."
            ],
            items=[
                OrderItem(
                    sku_id="sku-1",
                    sku_code="SKU-PRO-NVME",
                    product_name="UltraPro 1TB Gen4 NVMe SSD",
                    quantity_requested=10,
                    quantity_allocated=0,
                    status="SHORTAGE",
                    unit_price=149.99,
                    weight_kg=0.08
                )
            ]
        )

        ord_low = Order(
            order_id="ORD-402-STD",
            customer_name="NexGen Hobbyist DIY Labs",
            customer_tier="STANDARD",
            priority_tier="LOW",
            priority_score=32.0,
            status="ALLOCATED",
            created_at=(now - timedelta(hours=3)).isoformat(),
            sla_deadline=(now + timedelta(hours=48)).isoformat(), # Plenty of time (48h)
            shipping_method="STANDARD_GROUND",
            destination_city="Austin, TX",
            total_weight_kg=0.4,
            total_value=749.95,
            items=[
                OrderItem(
                    sku_id="sku-1",
                    sku_code="SKU-PRO-NVME",
                    product_name="UltraPro 1TB Gen4 NVMe SSD",
                    quantity_requested=5,
                    quantity_allocated=5,
                    assigned_bin_id="A1-01-B",
                    assigned_batch="B-2026-NVM-02",
                    status="ALLOCATED",
                    unit_price=149.99,
                    weight_kg=0.08
                )
            ]
        )

        ord_cold = Order(
            order_id="ORD-781-MED",
            customer_name="St. Jude BioMed Research",
            customer_tier="PRIORITY",
            priority_tier="HIGH",
            priority_score=88.0,
            status="BATCH_WAVE_READY",
            created_at=(now - timedelta(minutes=45)).isoformat(),
            sla_deadline=(now + timedelta(hours=4)).isoformat(),
            shipping_method="EXPRESS_NEXT_DAY",
            destination_city="Boston, MA",
            total_weight_kg=3.5,
            total_value=4200.00,
            items=[
                OrderItem(
                    sku_id="sku-3",
                    sku_code="SKU-COLD-BIOVEX",
                    product_name="BioVex Thermal Vaccine Syringes (Cold Chain)",
                    quantity_requested=10,
                    quantity_allocated=10,
                    assigned_bin_id="COLD-01-A",
                    assigned_batch="B-BIO-901",
                    status="ALLOCATED",
                    unit_price=420.00,
                    weight_kg=0.35
                )
            ]
        )

        ord_robotics = Order(
            order_id="ORD-550-DRN",
            customer_name="SkyPulse Surveying Ltd",
            customer_tier="PRIORITY",
            priority_tier="HIGH",
            priority_score=84.0,
            status="PICKING",
            created_at=(now - timedelta(hours=1)).isoformat(),
            sla_deadline=(now + timedelta(hours=6)).isoformat(),
            shipping_method="EXPRESS_NEXT_DAY",
            destination_city="Seattle, WA",
            total_weight_kg=4.8,
            total_value=1798.00,
            assigned_wave_id="WAVE-01",
            assigned_picker_id="pkr-1",
            items=[
                OrderItem(
                    sku_id="sku-4",
                    sku_code="SKU-ROBO-DRONE",
                    product_name="AeroGlide Autonomous Inspection Drone",
                    quantity_requested=2,
                    quantity_allocated=2,
                    assigned_bin_id="HAZ-01-A",
                    assigned_batch="B-DRN-2026",
                    status="ALLOCATED",
                    unit_price=899.00,
                    weight_kg=2.40
                )
            ]
        )

        ord_packed = Order(
            order_id="ORD-319-RAM",
            customer_name="MetaCore Compute Solutions",
            customer_tier="ENTERPRISE_VIP",
            priority_tier="HIGH",
            priority_score=89.0,
            status="DISPATCH_READY",
            created_at=(now - timedelta(hours=2)).isoformat(),
            sla_deadline=(now + timedelta(hours=3)).isoformat(),
            shipping_method="EXPRESS_SAME_DAY",
            destination_city="New York, NY",
            total_weight_kg=1.8,
            total_value=1792.50,
            tracking_number="FDX-9982-1049-US",
            carrier="FedEx Express",
            dock_assigned="DOCK-1",
            box_recommendation={
                "box_type": "BOX-M",
                "dimensions": "30x20x15 cm",
                "volumetric_weight_kg": 1.8,
                "void_fill_percentage": "12%"
            },
            items=[
                OrderItem(
                    sku_id="sku-5",
                    sku_code="SKU-HYPER-DDR5",
                    product_name="HyperSpeed 32GB DDR5 RAM Kit (2x16GB)",
                    quantity_requested=15,
                    quantity_allocated=15,
                    quantity_picked=15,
                    assigned_bin_id="A1-02-B",
                    status="PICKED",
                    unit_price=119.50,
                    weight_kg=0.12
                )
            ]
        )

        self.orders = {
            ord_urgent.order_id: ord_urgent,
            ord_low.order_id: ord_low,
            ord_cold.order_id: ord_cold,
            ord_robotics.order_id: ord_robotics,
            ord_packed.order_id: ord_packed
        }

        # --- 4. Conflict Scenario Definition ---
        scenario_1 = ConflictScenario(
            scenario_id="SCENARIO-DEFICIT-01",
            title="Urgent Enterprise VIP vs Standard Order Stock Contention",
            trigger_reason="Urgent order ORD-901-URGENT needs 10x SKU-PRO-NVME (SLA: 2h). Only 7 available unallocated. Standard order ORD-402-STD (SLA: 48h) holds 5 allocated units.",
            urgent_order_id="ORD-901-URGENT",
            competing_order_id="ORD-402-STD",
            sku_id="sku-1",
            sku_code="SKU-PRO-NVME",
            product_name="UltraPro 1TB Gen4 NVMe SSD",
            required_qty=10,
            available_qty=7,
            shortfall_qty=3,
            competing_allocated_qty=5,
            options=[
                DecisionOption(
                    strategy_id="PREEMPTION",
                    title="Strategy 1: Priority Stock Preemption (Automated Re-allocation)",
                    description="Re-allocate 3 units from low-priority ORD-402-STD to satisfy 100% of ORD-901-URGENT immediately. Automatically trigger expedited replenishment PO for ORD-402.",
                    confidence_score=98.5,
                    customer_satisfaction_impact="HIGH (99% - Zero VIP delay)",
                    cost_impact_usd=12.50, # Expedited supplier freight for replenishment
                    time_to_fulfill_hours=0.5,
                    recommended=True,
                    rationale=[
                        "Protects $1,499 Enterprise VIP revenue and avoids SLA breach penalty ($250/hr).",
                        "ORD-402 has 48h SLA buffer; inbound shipment arriving in 24h will fulfill it on time.",
                        "Maintains 98.4% On-Time In-Full (OTIF) warehouse benchmark."
                    ],
                    action_payload={"reallocate_qty": 3, "target_order": "ORD-901-URGENT", "source_order": "ORD-402-STD"}
                ),
                DecisionOption(
                    strategy_id="PARTIAL_SPLIT",
                    title="Strategy 2: Fair-Share Split / Partial Dispatch",
                    description="Allocate the 7 available units to ORD-901-URGENT for immediate dispatch; generate priority backorder #BO-901 for remaining 3 units.",
                    confidence_score=82.0,
                    customer_satisfaction_impact="MEDIUM (80% - Customer accepts partial batch)",
                    cost_impact_usd=28.00, # 2 separate shipping labels
                    time_to_fulfill_hours=1.0,
                    recommended=False,
                    rationale=[
                        "Leaves ORD-402 untouched.",
                        "Requires VIP customer consent for split shipments and doubles shipping dispatch costs.",
                        "Minor risk of SLA dispute."
                    ],
                    action_payload={"partial_qty": 7, "backorder_qty": 3}
                ),
                DecisionOption(
                    strategy_id="SKU_SUBSTITUTE",
                    title="Strategy 3: Smart SKU Upgrade Substitution",
                    description="Fulfill ORD-901-URGENT with 10x SKU-PRO-NVME-2T (2TB UltraPro Upgrade) from Bin A1-02-A at no additional charge to VIP customer.",
                    confidence_score=94.0,
                    customer_satisfaction_impact="EXCEPTIONAL (100% - Free enterprise upgrade)",
                    cost_impact_usd=80.00, # Margin difference
                    time_to_fulfill_hours=0.5,
                    recommended=False,
                    rationale=[
                        "Delivers immediate 100% fulfillment with zero waiting time.",
                        "High-value VIP delight opportunity for enterprise account retention.",
                        "Costs $80 in component margin difference."
                    ],
                    action_payload={"substitute_sku_id": "sku-2", "substitute_qty": 10}
                )
            ]
        )
        self.conflict_scenarios[scenario_1.scenario_id] = scenario_1

        # --- 5. Pick Waves & Workers ---
        self.pickers = {
            "pkr-1": PickerWorker(id="pkr-1", name="Alex Rivera", status="PICKING", current_wave_id="WAVE-01", current_bin_id="HAZ-01-A", grid_x=4, grid_y=0, items_picked_shift=64, avg_pick_time_sec=22.4),
            "pkr-2": PickerWorker(id="pkr-2", name="Elena Chen", status="AVAILABLE", grid_x=2, grid_y=5, items_picked_shift=78, avg_pick_time_sec=19.8),
            "pkr-3": PickerWorker(id="pkr-3", name="Marcus Vance", status="PACKING", grid_x=3, grid_y=5, items_picked_shift=52, avg_pick_time_sec=26.1)
        }

        wave_1 = PickWave(
            wave_id="WAVE-01",
            order_ids=["ORD-550-DRN"],
            assigned_picker_id="pkr-1",
            picker_name="Alex Rivera",
            status="IN_PROGRESS",
            total_steps=1,
            completed_steps=0,
            tasks=[
                PickItemTask(
                    order_id="ORD-550-DRN",
                    sku_id="sku-4",
                    sku_code="SKU-ROBO-DRONE",
                    product_name="AeroGlide Autonomous Inspection Drone",
                    bin_id="HAZ-01-A",
                    quantity=2,
                    sequence_order=1,
                    grid_x=4,
                    grid_y=0
                )
            ]
        )
        self.waves[wave_1.wave_id] = wave_1

        # --- 6. Docks & Carriers ---
        self.docks = {
            "DOCK-1": DispatchDock(dock_id="DOCK-1", carrier_name="FedEx Express Priority", max_capacity_packages=50, current_packages=38, next_departure="00:35:00", status="LOADING", assigned_orders=["ORD-319-RAM"]),
            "DOCK-2": DispatchDock(dock_id="DOCK-2", carrier_name="DHL Global Cargo", max_capacity_packages=60, current_packages=24, next_departure="01:45:00", status="LOADING", assigned_orders=[]),
            "DOCK-3": DispatchDock(dock_id="DOCK-3", carrier_name="BlueDart / Freight Express", max_capacity_packages=80, current_packages=62, next_departure="03:00:00", status="LOADING", assigned_orders=[])
        }

        # --- 7. Seed Exceptions ---
        exc_1 = WarehouseException(
            exception_id="EXC-10492",
            order_id="ORD-781-MED",
            sku_id="sku-3",
            sku_code="SKU-COLD-BIOVEX",
            bin_id="COLD-01-A",
            type="DAMAGED_ITEM",
            status="QUARANTINED",
            affected_quantity=2,
            reported_by="Handheld Scanner #02 (Cold Bay)",
            details="Minor seal compromise on 2 vials during visual quality inspection.",
            auto_decision_taken="Quarantined 2 units into QR-01-A. Auto-reallocated 2 fresh units from reserve Bin COLD-01-B. Zero delay to order.",
            alternative_bin_id="COLD-01-B"
        )
        self.exceptions[exc_1.exception_id] = exc_1

        # Initial Log Events
        self.log_event("SYSTEM", "NEXUS Autonomous WMS Engine Initialized. Real-time telemetry online.", "INFO")
        self.log_event("CONFLICT", "Stock contention detected: Urgent Order ORD-901 requires 10x SKU-PRO-NVME. Decision Matrix active.", "WARNING", {"scenario_id": "SCENARIO-DEFICIT-01"})
        self.log_event("ROUTING", "Optimal TSP wave path calculated for WAVE-01 (1 pick stop).", "INFO")
        self.log_event("QUALITY", "Exception EXC-10492 auto-resolved: 2 damaged vials quarantined, replacement re-routed from COLD-01-B.", "SUCCESS")

# Global singleton state instance
state = WarehouseState()
