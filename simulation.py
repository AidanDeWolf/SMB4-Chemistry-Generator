"""Core team-chemistry house-rule generation logic.

This module uses only the Python standard library, so it runs both in a
regular Python environment and in the browser through PyScript.
"""

import random

CHEM_TYPES = [
    "Competitive",
    "Spirited",
    "Disciplined",
    "Scholarly",
    "Crafty",
]

VALID_LEVEL_GROUPINGS = {
    (3, 3, 3, 1, 1),
    (3, 3, 1, 1, 1),
    (3, 3, 2, 1, 1),
    (3, 3, 2, 2, 1),
    (3, 2, 2, 1, 1),
    (3, 2, 2, 2, 1),
    (3, 2, 2, 2, 2),
    (2, 2, 2, 2, 2),
}


def check_if_valid(levels):
    """Return True if the levels form one of the allowed groupings."""
    return tuple(sorted(levels, reverse=True)) in VALID_LEVEL_GROUPINGS


def validate_stickiness(stickiness):
    """Validate the stickiness slider value, expressed as a percentage."""
    if not isinstance(stickiness, (int, float)) or not 0 <= stickiness <= 100:
        raise ValueError("Stickiness must be a number between 0 and 100.")


def get_new_chemistry_level(current_level, stickiness=0, rng=None):
    """Roll one chemistry level using the original odds plus stickiness.

    Stickiness scales down the original probability of changing level:
      * 0%: use the original transition probabilities unchanged.
      * 50%: each original probability of changing level is halved.
      * 100%: the level cannot change.

    When a level changes from 2, the original 1:3 ratio between moving down
    to level 1 and moving up to level 3 is preserved.
    """
    validate_stickiness(stickiness)

    if current_level not in (1, 2, 3):
        raise ValueError("Chemistry levels must be 1, 2, or 3.")

    rng = rng or random
    movement_factor = 1 - (stickiness / 100)
    roll = rng.random()

    if current_level == 1:
        # Original: 60% chance to move to 2.
        change_probability = 0.60 * movement_factor
        return 2 if roll < change_probability else 1

    if current_level == 2:
        # Original: 10% to move to 1, 60% to stay, 30% to move to 3.
        move_down = 0.10 * movement_factor
        move_up = 0.30 * movement_factor

        if roll < move_down:
            return 1
        if roll < 1 - move_up:
            return 2
        return 3

    # Original: 25% chance to move to 2.
    change_probability = 0.25 * movement_factor
    return 2 if roll < change_probability else 3


def generate_new_chemistry_levels(current_levels, stickiness=0, rng=None):
    """Generate one valid next-season chemistry breakdown.

    All five categories roll independently. If their combined levels do not
    form an allowed grouping, the complete set of five rolls is repeated,
    matching the rejection-sampling behavior of the original simulation.
    """
    if len(current_levels) != len(CHEM_TYPES):
        raise ValueError("A team must have exactly five chemistry levels.")

    if any(level not in (1, 2, 3) for level in current_levels):
        raise ValueError("Chemistry levels must be 1, 2, or 3.")

    if not check_if_valid(current_levels):
        raise ValueError("The starting chemistry must be a valid grouping.")

    validate_stickiness(stickiness)

    rng = rng or random

    while True:
        next_levels = [
            get_new_chemistry_level(level, stickiness, rng)
            for level in current_levels
        ]

        if check_if_valid(next_levels):
            return next_levels


def generate_schedule(starting_levels, seasons, stickiness=0, rng=None):
    """Generate one chemistry breakdown per future season.

    The starting breakdown is not included in the returned list.
    """
    if not isinstance(seasons, int) or seasons < 1:
        raise ValueError(
            "The number of future seasons must be a positive integer."
        )

    if len(starting_levels) != len(CHEM_TYPES) or not check_if_valid(starting_levels):
        raise ValueError("Enter a valid starting chemistry grouping.")

    validate_stickiness(stickiness)

    rng = rng or random
    current_levels = list(starting_levels)
    schedule = []

    for _ in range(seasons):
        current_levels = generate_new_chemistry_levels(
            current_levels,
            stickiness=stickiness,
            rng=rng,
        )

        schedule.append(list(current_levels))

    return schedule
