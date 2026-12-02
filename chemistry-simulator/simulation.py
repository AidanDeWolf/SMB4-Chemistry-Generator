"""Core team-chemistry simulation logic.

This module intentionally uses only the Python standard library so it can run
both in a regular Python environment and in the browser through PyScript.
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


def get_new_chemistry_level(current_level, rng=None):
    """Return one new level using the original transition probabilities."""
    rng = rng or random
    roll = rng.random()

    if current_level == 1:
        # 40% chance to stay at 1; 60% chance to move to 2.
        return 1 if roll < 0.40 else 2

    if current_level == 2:
        # 10% chance to move to 1; 60% chance to stay at 2; 30% chance to move to 3.
        if roll < 0.10:
            return 1
        if roll < 0.70:
            return 2
        return 3

    if current_level == 3:
        # 25% chance to move to 2; 75% chance to stay at 3.
        return 2 if roll < 0.25 else 3

    raise ValueError("Chemistry levels must be 1, 2, or 3.")


def check_if_valid(levels):
    """Return True when the five levels form an allowed grouping."""
    return tuple(sorted(levels, reverse=True)) in VALID_LEVEL_GROUPINGS


def generate_new_chemistry_levels(team_chem_levels, rng=None):
    """Generate the next valid year, retrying the entire year if invalid.

    This uses a loop instead of recursive calls. The probability rules and
    rejection-sampling behavior are the same as in the original script.
    """
    if len(team_chem_levels) != len(CHEM_TYPES):
        raise ValueError("A team must have exactly five chemistry levels.")
    if any(level not in (1, 2, 3) for level in team_chem_levels):
        raise ValueError("Chemistry levels must be 1, 2, or 3.")

    rng = rng or random
    while True:
        new_levels = [
            get_new_chemistry_level(level, rng)
            for level in team_chem_levels
        ]
        if check_if_valid(new_levels):
            return new_levels


def create_initial_grouping(rng=None, custom_levels=None):
    """Create a random valid start or validate and return a custom start."""
    rng = rng or random

    if custom_levels is not None:
        levels = list(custom_levels)
        if len(levels) != len(CHEM_TYPES):
            raise ValueError("Enter exactly five starting chemistry levels.")
        if not check_if_valid(levels):
            raise ValueError(
                "That starting combination is not a valid grouping. "
                "Choose a different set of levels."
            )
        return levels

    grouping = list(rng.choice(sorted(VALID_LEVEL_GROUPINGS)))
    rng.shuffle(grouping)
    return grouping
