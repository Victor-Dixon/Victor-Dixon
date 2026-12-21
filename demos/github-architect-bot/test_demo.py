import json
import unittest
from pathlib import Path
from relationship_graph import build_graph

SAMPLE = Path(__file__).with_name("sample_inventory.json")

class RelationshipGraphTests(unittest.TestCase):
    def setUp(self):
        self.records = json.loads(SAMPLE.read_text())

    def test_sample_counts(self):
        graph = build_graph(self.records)
        self.assertEqual(graph["node_count"], 4)
        self.assertEqual(graph["edge_count"], 8)
        self.assertTrue(graph["advisory_only"])

    def test_inverse_dependency(self):
        graph = build_graph(self.records)
        self.assertTrue(any(e["source"] == "example/reporting" and e["target"] == "example/collector" and e["relationship"] == "depends_on" for e in graph["edges"]))

    def test_blocked_source(self):
        graph = build_graph(self.records)
        blocks = [e for e in graph["edges"] if e["relationship"] == "blocks"]
        self.assertEqual(len(blocks), 1)
        self.assertEqual(blocks[0]["criticality"], 1.0)

    def test_deterministic_order(self):
        self.assertEqual(build_graph(self.records), build_graph(list(reversed(self.records))))

    def test_duplicate_and_self_edges(self):
        self.records[0]["supports"] *= 2
        self.records[0]["supports"].append("example/collector")
        self.assertEqual(build_graph(self.records)["edge_count"], 8)

    def test_unresolved_target(self):
        self.records[0]["supports"].append("example/not-in-inventory")
        graph = build_graph(self.records)
        self.assertEqual(graph["edge_count"], 8)
        self.assertEqual(graph["unresolved"], [{"source":"example/collector","target":"example/not-in-inventory","relationship":"supports"}])

    def test_duplicate_record_rejected(self):
        with self.assertRaises(ValueError):
            build_graph(self.records + [self.records[0]])

    def test_bad_tier_rejected(self):
        for invalid in [0, 6, True, "1", None]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                build_graph([{"repo":"example/a","canonical_tier":invalid}])

    def test_bad_target_list_rejected(self):
        with self.assertRaises(ValueError):
            build_graph([{"repo":"example/a","supports":"example/b"}])

if __name__ == "__main__":
    unittest.main(verbosity=2)
