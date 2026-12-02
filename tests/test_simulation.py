import random
import unittest

from simulation import (
    CHEM_TYPES,
    VALID_LEVEL_GROUPINGS,
    check_if_valid,
    create_initial_grouping,
    generate_new_chemistry_levels,
    get_new_chemistry_level,
)


class ChemistrySimulationTests(unittest.TestCase):
    def test_all_allowed_groupings_are_valid(self):
        for grouping in VALID_LEVEL_GROUPINGS:
            self.assertTrue(check_if_valid(grouping))

    def test_invalid_grouping_is_rejected(self):
        self.assertFalse(check_if_valid([3, 3, 3, 3, 1]))

    def test_initial_grouping_has_five_valid_levels(self):
        rng = random.Random(12)
        grouping = create_initial_grouping(rng)
        self.assertEqual(len(grouping), len(CHEM_TYPES))
        self.assertTrue(check_if_valid(grouping))

    def test_custom_initial_grouping_is_preserved(self):
        levels = [3, 2, 2, 1, 1]
        self.assertEqual(create_initial_grouping(custom_levels=levels), levels)

    def test_invalid_custom_grouping_raises_error(self):
        with self.assertRaises(ValueError):
            create_initial_grouping(custom_levels=[3, 3, 3, 3, 1])

    def test_generated_levels_are_valid(self):
        rng = random.Random(27)
        current = [3, 2, 2, 1, 1]
        for _ in range(500):
            current = generate_new_chemistry_levels(current, rng)
            self.assertTrue(check_if_valid(current))

    def test_transition_function_only_returns_allowed_neighbors(self):
        rng = random.Random(99)
        for current_level, allowed in ((1, {1, 2}), (2, {1, 2, 3}), (3, {2, 3})):
            for _ in range(500):
                self.assertIn(get_new_chemistry_level(current_level, rng), allowed)


if __name__ == "__main__":
    unittest.main()
