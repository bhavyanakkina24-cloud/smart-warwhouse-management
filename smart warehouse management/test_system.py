"""
Unit & Integration Tests for NEXUS Smart Warehouse Operations Platform
"""
import unittest
from datetime import datetime, timezone, timedelta
from backend.models import Order, OrderItem, SKU, WarehouseBin
from backend.warehouse_state import WarehouseState
from backend.engine.allocator import calculate_priority_score, allocate_order_stock
from backend.engine.decision_engine import evaluate_and_generate_scenarios, execute_resolution_strategy
from backend.engine.routing import solve_tsp_nearest_neighbor, generate_optimized_wave
from backend.engine.forecasting import calculate_reorder_point, check_low_stock_and_replenish
from backend.engine.exceptions import report_and_resolve_exception
from backend.engine.simulator import inject_black_friday_surge, trigger_pallet_damage_anomaly

class TestNexusWMS(unittest.TestCase):

    def setUp(self):
        self.state = WarehouseState()

    def test_priority_scoring(self):
        """Tests dynamic multi-criteria priority scoring."""
        now = datetime.now(timezone.utc)
        urgent_order = Order(
            order_id="TEST-URGENT",
            customer_name="VIP Client",
            customer_tier="ENTERPRISE_VIP",
            shipping_method="EXPRESS_SAME_DAY",
            sla_deadline=(now + timedelta(hours=1)).isoformat(),
            total_value=1800.0,
            items=[]
        )
        score, tier = calculate_priority_score(urgent_order)
        self.assertGreaterEqual(score, 85.0)
        self.assertEqual(tier, "CRITICAL")

        std_order = Order(
            order_id="TEST-STD",
            customer_name="Regular Client",
            customer_tier="STANDARD",
            shipping_method="STANDARD_GROUND",
            sla_deadline=(now + timedelta(hours=48)).isoformat(),
            total_value=120.0,
            items=[]
        )
        score_std, tier_std = calculate_priority_score(std_order)
        self.assertLess(score_std, 60.0)
        self.assertEqual(tier_std, "LOW")

    def test_stock_allocation_and_conflict_detection(self):
        """Tests the hackathon core scenario: 10 units needed, only 7 available unallocated."""
        scenarios = evaluate_and_generate_scenarios(self.state.orders, self.state.skus, self.state.bins)
        self.assertGreaterEqual(len(scenarios), 1)
        
        target_scenario = next((s for s in scenarios if s.urgent_order_id == "ORD-901-URGENT"), None)
        self.assertIsNotNone(target_scenario)
        self.assertEqual(target_scenario.required_qty, 10)
        self.assertEqual(target_scenario.available_qty, 7)
        self.assertEqual(target_scenario.shortfall_qty, 3)
        self.assertEqual(len(target_scenario.options), 3) # Preemption, Partial Split, SKU Upgrade

    def test_preemption_resolution_strategy(self):
        """Tests executing Priority Preemption on ORD-901-URGENT."""
        scenario = self.state.conflict_scenarios["SCENARIO-DEFICIT-01"]
        success, msg, details = execute_resolution_strategy(
            "PREEMPTION",
            scenario,
            self.state.orders,
            self.state.skus,
            self.state.bins
        )
        self.assertTrue(success)
        
        # Verify urgent order is now fully ALLOCATED
        urgent_order = self.state.orders["ORD-901-URGENT"]
        self.assertEqual(urgent_order.status, "ALLOCATED")
        self.assertEqual(urgent_order.items[0].quantity_allocated, 10)
        self.assertEqual(urgent_order.items[0].status, "ALLOCATED")

        # Verify competing order had 3 units preempted
        competing_order = self.state.orders["ORD-402-STD"]
        self.assertEqual(competing_order.items[0].quantity_allocated, 2)
        self.assertEqual(competing_order.status, "PENDING_ALLOCATION")

    def test_tsp_routing_optimization(self):
        """Tests that nearest neighbor TSP orders stops properly."""
        stops = [
            {"order_id": "O1", "sku_id": "S1", "sku_code": "SKU1", "product_name": "P1", "bin_id": "B1", "quantity": 1, "grid_x": 8, "grid_y": 2},
            {"order_id": "O2", "sku_id": "S2", "sku_code": "SKU2", "product_name": "P2", "bin_id": "B2", "quantity": 1, "grid_x": 1, "grid_y": 1},
            {"order_id": "O3", "sku_id": "S3", "sku_code": "SKU3", "product_name": "P3", "bin_id": "B3", "quantity": 1, "grid_x": 2, "grid_y": 1}
        ]
        start_pos = (1, 1)
        route = solve_tsp_nearest_neighbor(start_pos, stops)
        self.assertEqual(len(route), 3)
        # First stop should be at (1,1) or (2,1)
        self.assertEqual(route[0]["grid_x"], 1)
        self.assertEqual(route[1]["grid_x"], 2)
        self.assertEqual(route[2]["grid_x"], 8)

    def test_forecasting_rop(self):
        """Tests dynamic Reorder Point (ROP) and safety stock."""
        rop_calc = calculate_reorder_point(daily_velocity=10.0, lead_time_days=3)
        self.assertIn("reorder_point", rop_calc)
        self.assertIn("safety_stock", rop_calc)
        self.assertGreater(rop_calc["reorder_point"], rop_calc["lead_time_demand"])

    def test_exception_quarantine_and_reallocation(self):
        """Tests reporting damaged item -> auto quarantine -> auto backup bin reallocation."""
        exc, res = report_and_resolve_exception(
            exception_type="DAMAGED_ITEM",
            order_id="ORD-781-MED",
            sku_id="sku-3",
            bin_id="COLD-01-A",
            quantity=2,
            reported_by="Inspector #01",
            details="Cracked vial",
            orders=self.state.orders,
            skus=self.state.skus,
            bins=self.state.bins,
            waves=self.state.waves
        )
        self.assertEqual(exc.status, "AUTO_RESOLVED")
        self.assertEqual(exc.alternative_bin_id, "COLD-01-B")
        self.assertEqual(res["action"], "AUTO_REASSIGN_BACKUP_BIN")

    def test_black_friday_surge_simulation(self):
        """Tests surge order injection."""
        initial_order_count = len(self.state.orders)
        order_ids = inject_black_friday_surge(self.state)
        self.assertEqual(len(order_ids), 6)
        self.assertEqual(len(self.state.orders), initial_order_count + 6)

if __name__ == "__main__":
    unittest.main()
