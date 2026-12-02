import random
import unittest

from simulation import (
    CHEM_TYPES,
    VALID_LEVEL_GROUPINGS,
    check_if_valid,
    generate_new_chemistry_levels,
    generate_schedule,
    get_new_chemistry_level,
)


class FixedRandom:
    """Minimal RNG stub that returns one chosen random value."""

    def __init__(self, value):
        self.value = value

    def random(self):
        return self.value


class ChemistryHouseRuleTests(unittest.TestCase):

    def setUp(self):
        self.starting_levels = [3, 2, 2, 1, 1]

    def test_all_allowed_groupings_are_valid(self):
        for grouping in VALID_LEVEL_GROUPINGS:
            self.assertTrue(check_if_valid(grouping))

    def test_invalid_grouping_is_rejected(self):
        self.assertFalse(check_if_valid([3, 3, 3, 3, 1]))

    def test_category_order_does_not_affect_validity(self):
        self.assertTrue(check_if_valid([1, 3, 1, 2, 3]))

    def test_original_level_one_probabilities_at_zero_stickiness(self):
        self.assertEqual(
            get_new_chemistry_level(1, 0, FixedRandom(0.599)),
            2,
        )

        self.assertEqual(
            get_new_chemistry_level(1, 0, FixedRandom(0.600)),
            1,
        )

    def test_original_level_two_probabilities_at_zero_stickiness(self):
        self.assertEqual(
            get_new_chemistry_level(2, 0, FixedRandom(0.099)),
            1,
        )

        self.assertEqual(
            get_new_chemistry_level(2, 0, FixedRandom(0.100)),
            2,
        )

        self.assertEqual(
            get_new_chemistry_level(2, 0, FixedRandom(0.699)),
            2,
        )

        self.assertEqual(
            get_new_chemistry_level(2, 0, FixedRandom(0.700)),
            3,
        )

    def test_original_level_three_probabilities_at_zero_stickiness(self):
        self.assertEqual(
            get_new_chemistry_level(3, 0, FixedRandom(0.249)),
            2,
        )

        self.assertEqual(
            get_new_chemistry_level(3, 0, FixedRandom(0.250)),
            3,
        )

    def test_100_percent_stickiness_never_changes_a_level(self):
        for level in (1, 2, 3):
            self.assertEqual(
                get_new_chemistry_level(
                    level, 100, FixedRandom(0.0)
                ),
                level,
            )

            self.assertEqual(
                get_new_chemistry_level(
                    level, 100, FixedRandom(0.999)
                ),
                level,
            )

    def test_50_percent_stickiness_halves_level_one_change_probability(self):
        self.assertEqual(
            get_new_chemistry_level(1, 50, FixedRandom(0.299)),
            2,
        )

        self.assertEqual(
            get_new_chemistry_level(1, 50, FixedRandom(0.300)),
            1,
        )

    def test_transition_rejects_invalid_stickiness(self):
        for value in (-1, 101, "50"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    get_new_chemistry_level(
                        2, value, FixedRandom(0.5)
                    )

    def test_invalid_starting_levels_are_rejected(self):
        with self.assertRaises(ValueError):
            generate_new_chemistry_levels(
                [3, 3, 3, 3, 1],
                rng=random.Random(1),
            )

    def test_generated_next_season_is_valid(self):
        result = generate_new_chemistry_levels(
            self.starting_levels,
            stickiness=25,
            rng=random.Random(27),
        )

        self.assertEqual(len(result), len(CHEM_TYPES))
        self.assertTrue(check_if_valid(result))

    def test_100_percent_stickiness_keeps_the_entire_breakdown(self):
        result = generate_new_chemistry_levels(
            self.starting_levels,
            stickiness=100,
            rng=random.Random(3),
        )

        self.assertEqual(result, self.starting_levels)

    def test_schedule_has_requested_number_of_future_seasons(self):
        schedule = generate_schedule(
            self.starting_levels,
            seasons=12,
            stickiness=20,
            rng=random.Random(27),
        )

        self.assertEqual(len(schedule), 12)

        self.assertTrue(
            all(check_if_valid(levels) for levels in schedule)
        )

    def test_schedule_is_reproducible_with_same_seed(self):
        first = generate_schedule(
            self.starting_levels,
            8,
            35,
            random.Random(1234),
        )

        second = generate_schedule(
            self.starting_levels,
            8,
            35,
            random.Random(1234),
        )

        self.assertEqual(first, second)

    def test_schedule_starts_from_entered_current_chemistry(self):
        schedule = generate_schedule(
            self.starting_levels,
            seasons=1,
            stickiness=100,
            rng=random.Random(7),
        )

        self.assertEqual(schedule, [self.starting_levels])

    def test_schedule_rejects_invalid_starting_grouping(self):
        with self.assertRaises(ValueError):
            generate_schedule(
                [3, 3, 3, 3, 1],
                5,
            )

    def test_schedule_requires_positive_integer_seasons(self):
        for count in (0, -1, 2.5):
            with self.subTest(count=count):
                with self.assertRaises(ValueError):
                    generate_schedule(
                        self.starting_levels,
                        count,
                    )


if __name__ == "__main__":
    unittest.main()
