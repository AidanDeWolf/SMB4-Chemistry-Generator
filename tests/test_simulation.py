
import random
import unittest

from simulation import (
    CHEM_TYPES,
    VALID_LEVEL_GROUPINGS,
    STICKINESS_OPTIONS,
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

    def test_five_stickiness_options_exist(self):
        self.assertEqual(len(STICKINESS_OPTIONS), 5)

    def test_original_is_middle_option(self):
        self.assertEqual(STICKINESS_OPTIONS[3][0], "Original")
        self.assertEqual(STICKINESS_OPTIONS[3][1], 1.0)

    def test_far_left_has_most_changes(self):
        self.assertEqual(STICKINESS_OPTIONS[1][1], 2.0)

    def test_far_right_has_no_changes(self):
        self.assertEqual(STICKINESS_OPTIONS[5][1], 0.0)

    def test_all_allowed_groupings_are_valid(self):
        for grouping in VALID_LEVEL_GROUPINGS:
            self.assertTrue(check_if_valid(grouping))

    def test_invalid_grouping_is_rejected(self):
        self.assertFalse(check_if_valid([3, 3, 3, 3, 1]))

    def test_category_order_does_not_affect_validity(self):
        self.assertTrue(check_if_valid([1, 3, 1, 2, 3]))

    def test_original_level_one_probabilities(self):
        self.assertEqual(
            get_new_chemistry_level(1, 3, FixedRandom(0.599)),
            2,
        )

        self.assertEqual(
            get_new_chemistry_level(1, 3, FixedRandom(0.600)),
            1,
        )

    def test_original_level_two_probabilities(self):
        self.assertEqual(
            get_new_chemistry_level(2, 3, FixedRandom(0.099)),
            1,
        )

        self.assertEqual(
            get_new_chemistry_level(2, 3, FixedRandom(0.100)),
            2,
        )

        self.assertEqual(
            get_new_chemistry_level(2, 3, FixedRandom(0.699)),
            2,
        )

        self.assertEqual(
            get_new_chemistry_level(2, 3, FixedRandom(0.700)),
            3,
        )

    def test_original_level_three_probabilities(self):
        self.assertEqual(
            get_new_chemistry_level(3, 3, FixedRandom(0.249)),
            2,
        )

        self.assertEqual(
            get_new_chemistry_level(3, 3, FixedRandom(0.250)),
            3,
        )

    def test_tons_of_changes_level_one(self):
        # Original 60% becomes 120%, capped at 100%.
        for roll in (0.0, 0.5, 0.999):
            self.assertEqual(
                get_new_chemistry_level(1, 1, FixedRandom(roll)),
                2,
            )

    def test_tons_of_changes_level_two(self):
        # 20% down, 20% stay, 60% up.
        self.assertEqual(
            get_new_chemistry_level(2, 1, FixedRandom(0.199)),
            1,
        )

        self.assertEqual(
            get_new_chemistry_level(2, 1, FixedRandom(0.200)),
            2,
        )

        self.assertEqual(
            get_new_chemistry_level(2, 1, FixedRandom(0.399)),
            2,
        )

        self.assertEqual(
            get_new_chemistry_level(2, 1, FixedRandom(0.400)),
            3,
        )

    def test_tons_of_changes_level_three(self):
        self.assertEqual(
            get_new_chemistry_level(3, 1, FixedRandom(0.499)),
            2,
        )

        self.assertEqual(
            get_new_chemistry_level(3, 1, FixedRandom(0.500)),
            3,
        )

    def test_more_changes_level_one(self):
        # Original 60% becomes 90%.
        self.assertEqual(
            get_new_chemistry_level(1, 2, FixedRandom(0.899)),
            2,
        )

        self.assertEqual(
            get_new_chemistry_level(1, 2, FixedRandom(0.900)),
            1,
        )

    def test_fewer_changes_level_one(self):
        # Original 60% becomes 30%.
        self.assertEqual(
            get_new_chemistry_level(1, 4, FixedRandom(0.299)),
            2,
        )

        self.assertEqual(
            get_new_chemistry_level(1, 4, FixedRandom(0.300)),
            1,
        )

    def test_fewer_changes_level_two(self):
        # Original 10% down and 30% up become 5% down and 15% up.
        self.assertEqual(
            get_new_chemistry_level(2, 4, FixedRandom(0.049)),
            1,
        )

        self.assertEqual(
            get_new_chemistry_level(2, 4, FixedRandom(0.050)),
            2,
        )

        self.assertEqual(
            get_new_chemistry_level(2, 4, FixedRandom(0.850)),
            2,
        )

        self.assertEqual(
            get_new_chemistry_level(2, 4, FixedRandom(0.8501)),
            3,
        )

    def test_no_changes_preserves_every_level(self):
        for level in (1, 2, 3):
            for roll in (0.0, 0.5, 0.999):
                self.assertEqual(
                    get_new_chemistry_level(
                        level, 5, FixedRandom(roll)
                    ),
                    level,
                )

    def test_invalid_stickiness_is_rejected(self):
        for value in (0, 6, -1, 2.5, "3"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    get_new_chemistry_level(
                        2, value, FixedRandom(0.5)
                    )

    def test_invalid_chemistry_level_is_rejected(self):
        with self.assertRaises(ValueError):
            get_new_chemistry_level(4, 3, FixedRandom(0.5))

    def test_invalid_starting_levels_are_rejected(self):
        with self.assertRaises(ValueError):
            generate_new_chemistry_levels(
                [3, 3, 3, 3, 1],
                rng=random.Random(1),
            )

    def test_generated_next_season_is_valid(self):
        result = generate_new_chemistry_levels(
            self.starting_levels,
            stickiness=3,
            rng=random.Random(27),
        )

        self.assertEqual(len(result), len(CHEM_TYPES))
        self.assertTrue(check_if_valid(result))

    def test_no_changes_preserves_entire_breakdown(self):
        result = generate_new_chemistry_levels(
            self.starting_levels,
            stickiness=5,
            rng=random.Random(3),
        )

        self.assertEqual(result, self.starting_levels)

    def test_schedule_has_requested_number_of_future_seasons(self):
        schedule = generate_schedule(
            self.starting_levels,
            seasons=12,
            stickiness=2,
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
            3,
            random.Random(1234),
        )

        second = generate_schedule(
            self.starting_levels,
            8,
            3,
            random.Random(1234),
        )

        self.assertEqual(first, second)

    def test_no_change_schedule_repeats_starting_chemistry(self):
        schedule = generate_schedule(
            self.starting_levels,
            seasons=5,
            stickiness=5,
            rng=random.Random(7),
        )

        self.assertEqual(
            schedule,
            [self.starting_levels] * 5,
        )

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
