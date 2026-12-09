import json
import unittest
from pathlib import Path
from prepmate.chat_engine import PrepMateEngine

DATA = json.loads((Path(__file__).resolve().parents[1] / "data" / "resources.json").read_text(encoding="utf-8"))

class CatalogueRetriever:
    def __init__(self):
        self.resources = DATA
    def search(self, query, top_k=5, level=None, category=None):
        rows = [dict(r, similarity=0.8) for r in self.resources]
        if level:
            rows = [r for r in rows if r["level"].lower() == level.lower()]
        if category:
            rows = [r for r in rows if r["category"].lower() == category.lower()]
        return rows[:top_k]

class FeatureV6Tests(unittest.TestCase):
    def setUp(self):
        self.engine = PrepMateEngine(CatalogueRetriever())
        self.profile = "v6-feature-tests"

    def test_unsupported_quantum_topic_does_not_fall_back_to_saved_role(self):
        self.engine.respond(self.profile, "I am preparing for a Data Scientist role.")
        out = self.engine.respond(self.profile, "Suggest resources for quantum computing.")
        self.assertEqual(out["resources"], [])
        self.assertIn("couldn't find resources for", out["text"])
        self.assertNotIn("for the Data Scientist role", out["text"])

    def test_quantum_computing_request_with_catalogue_word_overlap_is_rejected(self):
        # The catalogue contains "computing" in an unrelated NumPy title, but
        # that must not validate the unsupported compound topic "quantum computing".
        self.engine.respond(self.profile, "I am preparing for a Data Scientist role.")
        out = self.engine.respond(self.profile, "Suggest resources for Quantum Computing.")
        self.assertEqual(out["resources"], [])
        self.assertIn("quantum computing", out["text"].lower())
        self.assertNotIn("for the Data Scientist role", out["text"])

    def test_arbitrary_unsupported_topic_does_not_fall_back_to_saved_role(self):
        self.engine.respond(self.profile, "I am preparing for a Data Scientist role.")
        out = self.engine.respond(self.profile, "Suggest resources for cybersecurity.")
        self.assertEqual(out["resources"], [])
        self.assertIn("cybersecurity", out["text"])
        self.assertIn("haven't substituted unrelated resources", out["text"])

    def test_mixed_supported_and_unsupported_topics_are_not_silently_narrowed(self):
        out = self.engine.respond(self.profile, "Suggest resources for Python and blockchain.")
        self.assertEqual(out["resources"], [])
        self.assertIn("blockchain", out["text"])

    def test_generic_placement_request_is_not_treated_as_unsupported(self):
        out = self.engine.respond(self.profile, "Suggest aptitude resources for placements.")
        self.assertTrue(out["resources"])

    def test_aptitude_query_returns_aptitude_only(self):
        out = self.engine.respond(self.profile, "Suggest aptitude resources for placements.")
        self.assertTrue(out["resources"])
        self.assertTrue(all(x["category"] == "Aptitude" for x in out["resources"]))

    def test_multiple_explicit_categories_are_both_returned(self):
        out = self.engine.respond(self.profile, "Give me resources for logical reasoning and verbal ability.")
        cats = {x["category"] for x in out["resources"]}
        self.assertEqual(cats, {"Logical Reasoning", "Verbal Ability"})

    def test_explicit_role_overrides_saved_role(self):
        self.engine.respond(self.profile, "I'm preparing for an ML Engineer role.")
        out = self.engine.respond(self.profile, "Suggest practical projects for a Data Scientist role.")
        self.assertTrue(out["resources"])
        self.assertTrue(all(
            not x.get("target_roles") or "Data Scientist" in x.get("target_roles", [])
            for x in out["resources"]
        ))

    def test_project_intent_returns_hands_on_project_briefs(self):
        out = self.engine.respond(self.profile, "Suggest practical projects for a Data Scientist role.")
        self.assertTrue(out["resources"])
        self.assertTrue(all(x["category"] == "Projects" for x in out["resources"]))
        self.assertTrue(all(x.get("resource_type") == "Hands-on Project" for x in out["resources"]))

    def test_role_filter_excludes_unrelated_tagged_resources(self):
        out = self.engine.respond(self.profile, "I'm preparing for an ML Engineer role. Suggest some learning resources.")
        self.assertTrue(out["resources"])
        for item in out["resources"]:
            self.assertTrue(not item.get("target_roles") or "ML Engineer" in item["target_roles"])


    def test_data_scientist_role_is_not_misread_as_data_science_topic(self):
        from prepmate.chat_engine import requested_categories
        self.assertEqual(requested_categories("Suggest projects for a Data Scientist role."), ["Projects"])

    def test_saved_role_does_not_bias_explicit_topic_request(self):
        self.engine.respond(self.profile, "I'm preparing for an ML Engineer role.")
        out = self.engine.respond(self.profile, "Give me resources for logical reasoning and verbal ability.")
        self.assertNotIn("for the ML Engineer role", out["text"])
        self.assertEqual({x["category"] for x in out["resources"]}, {"Logical Reasoning", "Verbal Ability"})

    def test_aptitude_category_excludes_general_coding_and_placement_collections(self):
        out = self.engine.respond(self.profile, "Suggest aptitude resources for placements.")
        self.assertTrue(all(x["category"] == "Aptitude" for x in out["resources"]))
        self.assertNotIn("LeetCode Top Interview 150", [x["title"] for x in out["resources"]])
        self.assertNotIn("GeeksforGeeks Placement Preparation", [x["title"] for x in out["resources"]])

if __name__ == "__main__":
    unittest.main()
