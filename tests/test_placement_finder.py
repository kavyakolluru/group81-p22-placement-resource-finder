"""Run the Phase I acceptance assertions with the real SQLite and FAISS backend."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.demo_scenarios import run_scenarios
from src.placement_resource_finder import PlacementResourceFinder


class PlacementFinderRegressionTest(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.app = PlacementResourceFinder(Path(scratch.name) / "test.sqlite3")

    def test_contracted_goal_is_saved_and_recalled(self):
        for contraction in ("I'm", "I’m"):
            with self.subTest(contraction=contraction):
                self.app.start_session()
                goal = f"{contraction} preparing for backend developer interviews with SQL."
                self.assertIn("Goal saved:", self.app.process_input(goal))
                self.assertIn(goal, self.app.process_input("What was my earlier goal?"))
                self.assertEqual(
                    self.app.memory.retrieve_user_goals(),
                    [(goal, "Backend Developer", "SQL")],
                )

    def test_recommendation_wording_uses_saved_goal(self):
        self.app.initialize_system()
        self.app.start_session()
        goal = "I want to become a backend developer and practice SQL."
        self.app.process_input(goal)

        for prompt in (
            "What resources do you recommend for me?",
            "What resources would you recommend?",
            "What resources would you recommend for me?",
            "What resources can you recommend?",
            "What resources can you recommend for me?",
        ):
            with self.subTest(prompt=prompt):
                response = self.app.process_input(prompt)
                self.assertIn(f"Using saved goal: {goal}", response)
                self.assertIn("1. SQL and Database Interview Questions", response)

        direct_search = self.app.process_input("Show me quantitative aptitude practice")
        self.assertIn("1. Quantitative Aptitude Practice", direct_search)
        self.assertNotIn("Using saved goal:", direct_search)

        self.app.start_session()
        self.assertEqual(
            "Tell me your placement goal or name a role or skill to search for.",
            self.app.process_input("What resources would you recommend?"),
        )

    def test_role_lookup_returns_matching_catalogue_rows(self):
        self.app._populate_sample_resources()
        matches = self.app.db.search_resources_by_role("Backend Developer")
        self.assertEqual([row[1] for row in matches], ["SQL and Database Interview Questions"])
        self.assertEqual(self.app.db.search_resources_by_role("Unknown Role"), [])


class PlacementFinderAcceptanceTest(unittest.TestCase):
    def test_five_functional_and_two_negative_scenarios(self):
        self.assertTrue(run_scenarios())


if __name__ == "__main__":
    unittest.main()
