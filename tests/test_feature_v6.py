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
