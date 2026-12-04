
import random
import unittest

from simulation import (
    CHEM_TYPES,
    MAX_FUTURE_YEARS,
    VALID_LEVEL_GROUPINGS,
    check_if_valid,
    generate_new_chemistry_levels,
    generate_random_starting_levels,
    generate_schedule,
    get_new_chemistry_level,
)


class FixedRandom:
    """Return a predetermined random value for probability testing."""

    def __init__(self, value):
        self.value = value

    def random(self):
        return self.value


class ChemistryTests(unittest.TestCase):

    def setUp(self):
        self.starting_levels = [1, 3, 3, 1, 3]

    def test_all_allowed_groupings_are_valid(self):
        for grouping in VALID_LEVEL_GROUPINGS:
            self.assertTrue(check_if_valid(grouping))

    def test_exactly_eight_valid_groupings_exist(self):
        self.assertEqual(len(VALID_LEVEL_GROUPINGS), 8)

    def test_invalid_grouping_is_rejected(self):
        self.assertFalse(check_if_valid([3, 3, 3, 3, 1]))

    def test_category_order_does_not_affect_validity(self):
        self.assertTrue(check_if_valid([1, 3, 1, 2, 3]))

    def test_level_one_original_probabilities(self):
        self.assertEqual(
            get_new_chemistry_level(1, FixedRandom(0.399)),
            1,
        )

        self.assertEqual(
            get_new_chemistry_level(1, FixedRandom(0.400)),
            2,
        )

    def test_level_two_original_probabilities(self):
        self.assertEqual(
            get_new_chemistry_level(2, FixedRandom(0.099)),
            1,
        )

        self.assertEqual(
            get_new_chemistry_level(2, FixedRandom(0.100)),
            2,
        )

        self.assertEqual(
            get_new_chemistry_level(2, FixedRandom(0.699)),
            2,
        )

        self.assertEqual(
            get_new_chemistry_level(2, FixedRandom(0.700)),
            3,
        )

    def test_level_three_original_probabilities(self):
        self.assertEqual(
            get_new_chemistry_level(3, FixedRandom(0.249)),
            2,
        )

        self.assertEqual(
            get_new_chemistry_level(3, FixedRandom(0.250)),
            3,
        )

    def test_invalid_chemistry_level_is_rejected(self):
        with self.assertRaises(ValueError):
            get_new_chemistry_level(4, FixedRandom(0.5))

    def test_random_start_has_five_levels(self):
        result = generate_random_starting_levels(random.Random(7))

        self.assertEqual(len(result), len(CHEM_TYPES))
        self.assertTrue(all(level in (1, 2, 3) for level in result))

    def test_random_start_is_valid(self):
        for seed in range(100):
            result = generate_random_starting_levels(random.Random(seed))
            self.assertTrue(check_if_valid(result))

    def test_random_start_is_reproducible_with_seed(self):
        first = generate_random_starting_levels(random.Random(123))
        second = generate_random_starting_levels(random.Random(123))

        self.assertEqual(first, second)

    def test_random_start_uses_an_allowed_grouping(self):
        result = generate_random_starting_levels(random.Random(7))

        self.assertIn(
            tuple(sorted(result, reverse=True)),
            VALID_LEVEL_GROUPINGS,
        )

    def test_generated_next_season_is_valid(self):
        result = generate_new_chemistry_levels(
            self.starting_levels,
            rng=random.Random(27),
        )

        self.assertEqual(len(result), len(CHEM_TYPES))
        self.assertTrue(check_if_valid(result))

    def test_invalid_starting_levels_are_rejected(self):
        with self.assertRaises(ValueError):
            generate_new_chemistry_levels(
                [3, 3, 3, 3, 1],
                rng=random.Random(1),
            )

    def test_schedule_has_requested_number_of_future_seasons(self):
        schedule = generate_schedule(
            self.starting_levels,
            seasons=12,
            rng=random.Random(27),
        )

        self.assertEqual(len(schedule), 12)

        self.assertTrue(
            all(check_if_valid(levels) for levels in schedule)
        )

    def test_schedule_supports_1000_future_seasons(self):
        schedule = generate_schedule(
            self.starting_levels,
            seasons=1000,
            rng=random.Random(27),
        )

        self.assertEqual(len(schedule), 1000)

    def test_schedule_is_reproducible_with_same_seed(self):
        first = generate_schedule(
            self.starting_levels,
            seasons=8,
            rng=random.Random(1234),
        )

        second = generate_schedule(
            self.starting_levels,
            seasons=8,
            rng=random.Random(1234),
        )

        self.assertEqual(first, second)

    def test_schedule_requires_valid_season_count(self):
        for seasons in (0, -1, 1001, 2.5, "10"):
            with self.subTest(seasons=seasons):
                with self.assertRaises(ValueError):
                    generate_schedule(
                        self.starting_levels,
                        seasons=seasons,
                    )

    def test_schedule_rejects_invalid_starting_grouping(self):
        with self.assertRaises(ValueError):
            generate_schedule(
                [3, 3, 3, 3, 1],
                seasons=5,
            )


if __name__ == "__main__":
    unittest.main()
