import os
import sys
import unittest

backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from pathway_mapper import PathwayMapper


class TestPathwayMapper(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mapper = PathwayMapper()

    def test_01_multiple_routes_to_software_developer(self):
        res = self.mapper.get_routes_for_career("software-developers", state_code="KA")
        self.assertTrue(res["found"])
        self.assertGreaterEqual(res["total_routes_found"], 3)
        starting_ids = {r["starting_pathway_id"] for r in res["routes"]}
        # Must include PUC Science (PCMC), Polytechnic Diploma CSE (lateral DCET), and Commerce CEBA (BCA)
        self.assertIn("ka_puc_sci_pcmc", starting_ids)
        self.assertIn("ka_dip_cse", starting_ids)
        self.assertIn("ka_puc_com_ceba", starting_ids)

        # Verify DCET entrance appears on Diploma CSE route
        dip_route = next(r for r in res["routes"] if r["starting_pathway_id"] == "ka_dip_cse")
        self.assertIn("Karnataka DCET (KEA)", dip_route["entrances_and_exams"])

    def test_02_strict_statutory_route_for_physician_no_pcmc_or_commerce(self):
        res = self.mapper.get_routes_for_career("general-internal-medicine-physicians", state_code="KA")
        self.assertTrue(res["found"])
        self.assertTrue(res["is_mandatory_statutory"])
        starting_ids = {r["starting_pathway_id"] for r in res["routes"]}
        self.assertEqual(starting_ids, {"ka_puc_sci_pcmb", "ka_puc_sci_pcbh"})
        for r in res["routes"]:
            self.assertIn("NEET-UG", r["entrances_and_exams"])

    def test_03_iti_two_hop_lateral_route_to_engineering_or_electrician(self):
        res_elec = self.mapper.get_routes_for_career("electricians", state_code="KA")
        self.assertTrue(res_elec["found"])
        starting_ids = {r["starting_pathway_id"] for r in res_elec["routes"]}
        self.assertIn("ka_iti_electrician_electronics", starting_ids)

    def test_04_multiple_careers_from_single_pathway_and_biology_exclusion(self):
        res_pcmc = self.mapper.get_careers_for_pathway("ka_puc_sci_pcmc", limit=40)
        self.assertTrue(res_pcmc["found"])
        self.assertGreater(res_pcmc["career_count"], 5)
        titles = {c["title"] for c in res_pcmc["careers"]}
        self.assertIn("Software Developers", titles)
        # PCMC has NO Biology -> Physicians / Nurses must NOT appear!
        self.assertNotIn("General Internal Medicine Physicians", titles)
        self.assertNotIn("Registered Nurses", titles)

    def test_05_nonexistent_career_fails_cleanly_without_inventing_routes(self):
        res = self.mapper.get_routes_for_career("nonexistent-unicorn-role-xyz")
        self.assertFalse(res["found"])
        self.assertEqual(res["routes"], [])


if __name__ == "__main__":
    unittest.main()
