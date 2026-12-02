import json

from django.test import TestCase
from django.urls import reverse

from apps.cart.models import CartItem
from apps.core.testing import ids, make_product, pc_parts

from .compatibility import analyze
from .models import PCBuild


def codes(report, level=None):
    return {i.code for i in report.issues if level is None or i.level == level}


class CompatibilityTests(TestCase):
    def test_compatible_build_has_no_errors(self):
        report = analyze(ids(pc_parts()))
        self.assertTrue(report.can_order, codes(report))
        self.assertTrue(report.is_complete)

    def test_total_and_power(self):
        parts = pc_parts()
        report = analyze(ids(parts))
        expected = sum(p.price for p in parts.values())
        self.assertEqual(report.total, expected)
        # 30 W overhead + CPU 88 + MB 45 + RAM 6 + GPU 220 + SSD 7 + cooler 5
        self.assertEqual(report.power, 401)
        self.assertGreaterEqual(report.recommended_psu, 650)  # GPU recommends 650 W

    def test_ram_quantity_multiplies_price(self):
        parts = pc_parts()
        r1, r2 = analyze(ids(parts), 1), analyze(ids(parts), 2)
        self.assertEqual(r2.total - r1.total, parts["ram"].price)

    def test_socket_mismatch(self):
        cpu = make_product("cpu", compat={"socket": "LGA1700", "tdp": 125, "igpu": True})
        self.assertIn("socket_mismatch", codes(analyze(ids(pc_parts(cpu=cpu))), "error"))

    def test_memory_type_mismatch(self):
        ram = make_product("ram", compat={"memory_type": "DDR4", "modules": 2, "capacity_gb": 16})
        self.assertIn("memory_type_mismatch", codes(analyze(ids(pc_parts(ram=ram))), "error"))

    def test_too_many_ram_modules(self):
        report = analyze(ids(pc_parts()), ram_qty=3)  # 6 sticks, 4 slots
        self.assertIn("ram_slots", codes(report, "error"))

    def test_form_factor_and_gpu_length(self):
        case = make_product("case", compat={"form_factors": ["ITX"], "max_gpu_length": 200,
                                            "max_cooler_height": 170})
        c = codes(analyze(ids(pc_parts(case=case))), "error")
        self.assertIn("form_factor", c)
        self.assertIn("gpu_length", c)

    def test_cooler_socket_and_height(self):
        cooler = make_product("cooler", compat={"type": "air", "sockets": ["LGA1700"], "tdp_rating": 200,
                                                "height_mm": 180})
        c = codes(analyze(ids(pc_parts(cooler=cooler))), "error")
        self.assertIn("cooler_socket", c)
        self.assertIn("cooler_height", c)

    def test_weak_psu_error_and_suggestion(self):
        weak = make_product("psu", "500", compat={"wattage": 350})
        good = make_product("psu", "900", compat={"wattage": 850})
        report = analyze(ids(pc_parts(psu=weak)))
        self.assertIn("psu_too_weak", codes(report, "error"))
        self.assertIsNotNone(report.suggested_psu)
        self.assertGreaterEqual(report.suggested_psu.compat["wattage"], report.recommended_psu)
        self.assertNotEqual(report.suggested_psu.pk, weak.pk)
        del good

    def test_low_headroom_warning(self):
        psu = make_product("psu", compat={"wattage": 450})
        report = analyze(ids(pc_parts(psu=psu)))
        self.assertIn("psu_low_headroom", codes(report, "warning"))
        self.assertTrue(report.can_order)

    def test_no_integrated_graphics_requires_gpu(self):
        cpu = make_product("cpu", compat={"socket": "AM5", "tdp": 65, "igpu": False, "box_cooler": True})
        report = analyze(ids(pc_parts(cpu=cpu, gpu=None)))
        self.assertIn("no_video", codes(report, "error"))

    def test_cooler_required_without_box_cooler(self):
        cpu = make_product("cpu", compat={"socket": "AM5", "tdp": 120, "igpu": True, "box_cooler": False})
        report = analyze(ids(pc_parts(cpu=cpu, cooler=None)))
        self.assertIn("missing_cooler", codes(report, "error"))

    def test_out_of_stock_component(self):
        gpu = make_product("gpu", stock=0, compat={"length_mm": 250, "tdp": 200})
        self.assertIn("out_of_stock", codes(analyze(ids(pc_parts(gpu=gpu))), "error"))

    def test_wrong_slot_product_ignored(self):
        parts = pc_parts()
        sel = ids(parts)
        sel["gpu"] = parts["cpu"].pk  # a CPU can't go into the GPU slot
        report = analyze(sel)
        self.assertNotIn("gpu", report.parts)


class BuilderApiTests(TestCase):
    def post(self, name, payload):
        return self.client.post(reverse(name), json.dumps(payload), content_type="application/json")

    def test_page_renders(self):
        self.assertEqual(self.client.get(reverse("builder:page")).status_code, 200)

    def test_check_endpoint_returns_report(self):
        parts = pc_parts()
        r = self.post("builder:check", {"slots": ids(parts), "ram_qty": 1})
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertTrue(data["can_order"])
        self.assertEqual(set(data["parts"]), set(parts))

    def test_options_flag_incompatible(self):
        parts = pc_parts()
        self.post("builder:check", {"slots": {"cpu": parts["cpu"].pk}})
        intel_board = make_product("motherboard", compat={"socket": "LGA1700", "memory_type": "DDR5",
                                                         "form_factor": "ATX"})
        data = self.client.get(reverse("builder:options", args=["motherboard"])).json()
        flags = {i["id"]: i["compatible"] for i in data["items"]}
        self.assertTrue(flags[parts["motherboard"].pk])
        self.assertFalse(flags[intel_board.pk])

    def test_add_complete_build_to_cart(self):
        parts = pc_parts()
        r = self.post("builder:add_to_cart", {"slots": ids(parts), "ram_qty": 1, "name": "Test PC"})
        self.assertEqual(r.status_code, 200, r.content)
        build = PCBuild.objects.get(name="Test PC")
        self.assertEqual(build.status, PCBuild.Status.IN_CART)
        self.assertEqual(build.items.count(), 8)
        self.assertEqual(build.items.get(slot="cpu").price_snapshot, parts["cpu"].price)
        self.assertTrue(CartItem.objects.filter(build=build).exists())

    def test_incompatible_build_rejected(self):
        cpu = make_product("cpu", compat={"socket": "LGA1700", "igpu": True, "box_cooler": True})
        r = self.post("builder:add_to_cart", {"slots": ids(pc_parts(cpu=cpu))})
        self.assertEqual(r.status_code, 400)
        self.assertFalse(CartItem.objects.exists())

    def test_incomplete_build_rejected(self):
        r = self.post("builder:add_to_cart", {"slots": {"cpu": pc_parts()["cpu"].pk}})
        self.assertEqual(r.status_code, 400)

    def test_save_requires_login(self):
        r = self.post("builder:save", {"slots": ids(pc_parts())})
        self.assertEqual(r.status_code, 401)
