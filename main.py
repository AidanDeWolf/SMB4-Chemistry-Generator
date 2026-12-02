"""PyScript browser interface for the SMB4 Chemistry Guidelines Generator."""

import csv
import io
import random

from pyscript import ffi, web, when, window

from simulation import (
    CHEM_TYPES,
    check_if_valid,
    generate_new_chemistry_levels,
    generate_schedule,
)

MAX_FUTURE_SEASONS = 100
LATEST_CSV = None

CHEMISTRY_CSS_CLASSES = [
    "chemistry-type--competitive",
    "chemistry-type--spirited",
    "chemistry-type--disciplined",
    "chemistry-type--scholarly",
    "chemistry-type--crafty",
]


def element(element_id):
    """Return a page element by its HTML id."""
    return web.page[element_id]


def set_status(message):
    element("engine-status").innerText = message


def show_error(message):
    error_box = element("error-message")
    error_box.innerText = message
    error_box.hidden = False


def hide_error():
    element("error-message").innerText = ""
    element("error-message").hidden = True


def read_inputs():
    """Read and validate the current chemistry and shared settings."""
    current_levels = [
        int(element("level-competitive").value),
        int(element("level-spirited").value),
        int(element("level-disciplined").value),
        int(element("level-scholarly").value),
        int(element("level-crafty").value),
    ]

    if not check_if_valid(current_levels):
        raise ValueError(
            "That chemistry breakdown is not allowed. The five levels, when "
            "sorted from highest to lowest, must match one of the eight valid groupings."
        )

    stickiness = int(element("stickiness").value)

    seed_text = element("seed").value.strip()

    if seed_text:
        try:
            seed = int(seed_text)
        except ValueError:
            raise ValueError("The random seed must be a whole number.")
    else:
        seed = None

    return current_levels, stickiness, seed


def render_level_cards(levels):
    """Create the five next-season chemistry cards."""
    cards = []

    for name, level, css_class in zip(
        CHEM_TYPES,
        levels,
        CHEMISTRY_CSS_CLASSES,
    ):
        cards.append(
            f"<div class='chemistry-card {css_class}'>"
            f"<span class='chemistry-name'>{name}</span>"
            f"<strong>{level}</strong>"
            "</div>"
        )

    return "".join(cards)


def render_schedule_rows(starting_levels, future_levels):
    """Create the season-by-season schedule table."""
    rows = []

    all_rows = [("Current season", starting_levels)]

    all_rows.extend(
        (f"Season {season_number}", levels)
        for season_number, levels in enumerate(future_levels, start=1)
    )

    for season_label, levels in all_rows:

        cells = "".join(
            f"<td class='chemistry-cell {css_class}'>{level}</td>"
            for css_class, level in zip(
                CHEMISTRY_CSS_CLASSES,
                levels,
            )
        )

        row_class = (
            "current-season-row"
            if season_label == "Current season"
            else ""
        )

        rows.append(
            f"<tr class='{row_class}'>"
            f"<th scope='row'>{season_label}</th>{cells}</tr>"
        )

    return "".join(rows)


def make_csv(starting_levels, future_levels):
    """Create a CSV containing the current season and future seasons."""
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(["Season", *CHEM_TYPES])
    writer.writerow(["Current season", *starting_levels])

    for season_number, levels in enumerate(future_levels, start=1):
        writer.writerow([f"Season {season_number}", *levels])

    return output.getvalue()


def download_csv(filename, content):
    """Create a CSV download in the user's browser."""
    blob_options = ffi.to_js({"type": "text/csv;charset=utf-8"})

    blob = window.Blob.new([content], blob_options)

    file_url = window.URL.createObjectURL(blob)

    link = window.document.createElement("a")
    link.href = file_url
    link.download = filename
    link.click()

    window.setTimeout(
        ffi.create_proxy(lambda: window.URL.revokeObjectURL(file_url)),
        1000,
    )


def display_results(starting_levels, future_levels, mode_label):
    """Display the generated next-season requirement and schedule."""
    global LATEST_CSV

    next_levels = future_levels[0]

    element("next-season-cards").innerHTML = render_level_cards(next_levels)

    element("schedule-rows").innerHTML = render_schedule_rows(
        starting_levels,
        future_levels,
    )

    element("results-title").innerText = mode_label
    element("schedule-caption").innerText = mode_label

    element("results-description").innerText = (
        "The current season is shown for reference. Each following row is the "
        "chemistry breakdown required for that future season."
    )

    LATEST_CSV = make_csv(starting_levels, future_levels)

    element("empty-state").hidden = True
    element("results-content").hidden = False
    element("download-button").disabled = False

    set_status("Requirements generated.")


def get_rng(seed):
    """Return a seeded or unseeded random number generator."""
    return random.Random(seed)


@when("input", "#stickiness")
def update_stickiness_label(event):
    """Update the slider's displayed value and explanation."""
    value = int(element("stickiness").value)

    element("stickiness-value").innerText = f"{value}%"

    if value == 0:
        description = "Original transition probabilities"

    elif value == 100:
        description = "Chemistry levels will not change"

    else:
        movement = 100 - value
        description = f"{movement}% of the original change probability"

    element("stickiness-description").innerText = description


@when("click", "#next-button")
def generate_next_season(event):
    """Generate the next season's required chemistry."""
    hide_error()

    try:
        starting_levels, stickiness, seed = read_inputs()

        rng = get_rng(seed)

        next_levels = generate_new_chemistry_levels(
            starting_levels,
            stickiness=stickiness,
            rng=rng,
        )

        display_results(
            starting_levels,
            [next_levels],
            "Next season requirement",
        )

    except ValueError as error:
        show_error(str(error))

    except Exception as error:
        show_error(f"Could not generate the next season: {error}")


@when("click", "#schedule-button")
def generate_full_schedule(event):
    """Generate the requested number of future seasons."""
    hide_error()

    try:
        starting_levels, stickiness, seed = read_inputs()

        try:
            seasons = int(element("season-count").value)
        except (TypeError, ValueError):
            raise ValueError("Enter a whole number of future seasons.")

        if not 1 <= seasons <= MAX_FUTURE_SEASONS:
            raise ValueError(
                f"The schedule must contain between 1 and "
                f"{MAX_FUTURE_SEASONS} future seasons."
            )

        future_levels = generate_schedule(
            starting_levels,
            seasons,
            stickiness=stickiness,
            rng=get_rng(seed),
        )

        display_results(
            starting_levels,
            future_levels,
            f"{seasons}-season chemistry schedule",
        )

    except ValueError as error:
        show_error(str(error))

    except Exception as error:
        show_error(f"Could not generate the schedule: {error}")


@when("click", "#download-button")
def download_results(event):
    """Download the most recently generated schedule as a CSV."""
    if LATEST_CSV is None:
        show_error(
            "Generate a next-season requirement or full schedule first."
        )
        return

    download_csv(
        "team-chemistry-house-rules.csv",
        LATEST_CSV,
    )


# Initial browser state.
element("stickiness-value").innerText = (
    f"{element('stickiness').value}%"
)

element("stickiness-description").innerText = (
    "Original transition probabilities"
)

element("next-button").disabled = False
element("schedule-button").disabled = False

set_status("Python engine ready. Enter your current chemistry to begin.")
