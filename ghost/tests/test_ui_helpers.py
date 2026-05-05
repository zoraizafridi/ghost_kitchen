import unittest

import pandas as pd

from ui_helpers import build_option_map


class TestBuildOptionMap(unittest.TestCase):
    def test_duplicate_labels_are_disambiguated_with_context(self):
        rows = pd.DataFrame(
            [
                {"brand_id": 1, "name": "Burger House", "branch": "Clifton", "kitchen": "Karachi Central"},
                {"brand_id": 10, "name": "Burger House", "branch": "Boat Basin", "kitchen": "Islamabad Hub"},
            ]
        )

        options = build_option_map(
            rows,
            "name",
            "brand_id",
            include_all_label="All",
            context_keys=("branch", "kitchen"),
        )

        self.assertEqual(options["All"], None)
        self.assertEqual(options["Burger House (Clifton - Karachi Central)"], 1)
        self.assertEqual(options["Burger House (Boat Basin - Islamabad Hub)"], 10)

    def test_unique_labels_stay_clean(self):
        rows = pd.DataFrame(
            [
                {"brand_id": 2, "name": "Pizza Planet", "branch": "Saddar", "kitchen": "Karachi Central"},
            ]
        )

        options = build_option_map(rows, "name", "brand_id", context_keys=("branch", "kitchen"))

        self.assertEqual(options, {"Pizza Planet": 2})


if __name__ == "__main__":
    unittest.main()
