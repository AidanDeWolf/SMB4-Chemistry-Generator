
"""Core team-chemistry house-rule generation logic."""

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

MAX_FUTURE_YEARS = 1000



def check_if_valid(levels):
    """Return True if the levels form an allowed grouping."""
    levels = sorted(levels, reverse=True)
    if tuple(levels) in VALID_LEVEL_GROUPINGS:
        return True
    else:        
        return False


def generate_random_starting_levels(rng=None):
    """Choose a valid grouping uniformly, then randomly assign levels to categories.

    This follows the original random-start behavior:
    1. Randomly choose one of the eight valid groupings.
    2. Shuffle its five levels across the chemistry categories.
    """
    rng = rng if rng is not None else random

    grouping = list(rng.choice(sorted(VALID_LEVEL_GROUPINGS)))
    rng.shuffle(grouping)

    return grouping



def get_new_chemistry_level(current_level, rng=None):
    """Generate one new chemistry level using the original probabilities."""

    if current_level not in (1, 2, 3):
        raise ValueError("Chemistry levels must be 1, 2, or 3.")

    rng = rng if rng is not None else random
    roll = rng.random()

    if current_level == 1:
        # 40% stay at 1, 60% move to 2.
        if roll < 0.40:
            return 1
        else:
            return 2
        
    elif current_level == 2:
        # 10% move to 1, 60% stay at 2, 30% move to 3.
        if roll < 0.10:
            return 1
        if roll < 0.70:
            return 2
        else:
            return 3
    
    elif current_level == 3:
        # 25% move to 2, 75% stay at 3.
        if roll < 0.25:
            return 2
        else: 
            return 3


def generate_new_chemistry_levels(current_levels, rng=None):
    """Generate one valid next-season chemistry breakdown.

    All five categories roll independently. If their combined result
    is not one of the allowed groupings, all five are rolled again.
    """
    if len(current_levels) != len(CHEM_TYPES):
        raise ValueError("A team must have exactly five chemistry levels.")

    if any(level not in (1, 2, 3) for level in current_levels):
        raise ValueError("Chemistry levels must be 1, 2, or 3.")

    if not check_if_valid(current_levels):
        raise ValueError("The starting chemistry must be a valid grouping.")

    rng = rng if rng is not None else random

    while True:
        next_levels = [
            get_new_chemistry_level(
                level,
                rng=rng,
            )
            for level in current_levels
        ]

        if check_if_valid(next_levels):
            return next_levels


def generate_schedule(starting_levels, seasons, rng=None):
    """Generate one chemistry breakdown per future season.

    The starting breakdown is not included in the returned list.
    """
    if type(seasons) is not int or seasons < 1 or seasons > MAX_FUTURE_YEARS:
        raise ValueError(
            "The number of future seasons must be a positive integer between 1 and {MAX_FUTURE_YEARS}."
        )

    if len(starting_levels) != len(CHEM_TYPES):
        raise ValueError("A team must have exactly five chemistry levels.")

    if not check_if_valid(starting_levels):
        raise ValueError("The starting chemistry must be a valid grouping.")


    rng = rng if rng is not None else random
    current_levels = list(starting_levels)
    schedule = []

    for _ in range(seasons):
        current_levels = generate_new_chemistry_levels(
            current_levels,
            rng=rng,
        )

        schedule.append(list(current_levels))

    return schedule