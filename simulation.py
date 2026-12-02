"""Core team-chemistry generation logic."""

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

# Slider position: (display label, change-probability multiplier)
STICKINESS_OPTIONS = {
    1: ("Tons of changes", 2.0),
    2: ("More changes", 1.5),
    3: ("Original", 1.0),
    4: ("Fewer changes", 0.5),
    5: ("No changes", 0.0),
}


def check_if_valid(levels):
    """Return True if the levels form an allowed grouping."""
    return tuple(sorted(levels, reverse=True)) in VALID_LEVEL_GROUPINGS


def validate_stickiness(stickiness):
    """Validate the five-position stickiness setting."""
    if type(stickiness) is not int or stickiness not in STICKINESS_OPTIONS:
        raise ValueError("Stickiness must be an integer from 1 to 5.")


def get_new_chemistry_level(current_level, stickiness=3, rng=None):
    """Generate one chemistry level using the selected stickiness setting.

    Original transition probabilities:

    Level 1:
        40% stay at 1
        60% move to 2

    Level 2:
        10% move to 1
        60% stay at 2
        30% move to 3

    Level 3:
        25% move to 2
        75% stay at 3

    Stickiness multiplies the original probability of changing levels.
    The relative probabilities of moving up and down from level 2
    remain unchanged.

    Position 1 uses 2x the original change probability.
    Position 2 uses 1.5x the original change probability.
    Position 3 uses the original probabilities.
    Position 4 uses 0.5x the original change probability.
    Position 5 prevents all changes.
    """
    validate_stickiness(stickiness)

    if current_level not in (1, 2, 3):
        raise ValueError("Chemistry levels must be 1, 2, or 3.")

    rng = rng or random
    multiplier = STICKINESS_OPTIONS[stickiness][1]
    roll = rng.random()

    if current_level == 1:
        # Original: 60% chance to move to 2.
        change_probability = min(1.0, 0.60 * multiplier)

        if roll < change_probability:
            return 2

        return 1

    elif current_level == 2:
        # Original: 10% down and 30% up.
        move_down = 0.10 * multiplier
        move_up = 0.30 * multiplier

        if roll < move_down:
            return 1

        elif roll < 1.0 - move_up:
            return 2

        else:
            return 3

    else:
        # Original: 25% chance to move to 2.
        change_probability = min(1.0, 0.25 * multiplier)

        if roll < change_probability:
            return 2

        return 3


def generate_new_chemistry_levels(current_levels, stickiness=3, rng=None):
    """Generate one valid next-season chemistry breakdown.

    Each category rolls independently. If the resulting grouping is
    invalid, all five levels are rolled again.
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
            get_new_chemistry_level(
                level,
                stickiness=stickiness,
                rng=rng,
            )
            for level in current_levels
        ]

        if check_if_valid(next_levels):
            return next_levels


def generate_schedule(starting_levels, seasons, stickiness=3, rng=None):
    """Generate one chemistry breakdown per future season.

    The starting breakdown is not included in the returned list.
    """
    if type(seasons) is not int or seasons < 1:
        raise ValueError(
            "The number of future seasons must be a positive integer."
        )

    if len(starting_levels) != len(CHEM_TYPES):
        raise ValueError("A team must have exactly five chemistry levels.")

    if not check_if_valid(starting_levels):
        raise ValueError("The starting chemistry must be a valid grouping.")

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
