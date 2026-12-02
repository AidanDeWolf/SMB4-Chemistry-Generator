"""Browser interface for the Team Chemistry Simulator."""

import asyncio
import csv
import io
import random
from collections import Counter

from pyscript import ffi, web, when, window

from simulation import (
    CHEM_TYPES,
    VALID_LEVEL_GROUPINGS,
    check_if_valid,
    create_initial_grouping,
    generate_new_chemistry_levels,
)

MAX_YEARS = 500_000
CHUNK_SIZE = 2_500
LATEST_CSV = None


def element(element_id):
    """Short helper for retrieving an element by its HTML id."""
    return web.page[element_id]


def set_engine_status(message):
    element("engine-status").innerText = message


def show_error(message):
    error_box = element("error-message")
    error_box.innerText = message
    error_box.hidden = False


def hide_error():
    element("error-message").innerText = ""
    element("error-message").hidden = True


def render_trait_cards(levels):
    cards = []
    for name, level in zip(CHEM_TYPES, levels):
        cards.append(
            "<div class='trait'>"
            f"<strong>{level}</strong>"
            f"<span>{name}</span>"
            "</div>"
        )
    return "".join(cards)


def render_summary(years, grouping_counts):
    unique_groupings = len(grouping_counts)
    most_common_grouping, most_common_count = grouping_counts.most_common(1)[0]
    most_common_percent = most_common_count / years * 100
    return (
        "<article class='summary-card'>"
        "<span class='summary-label'>Years simulated</span>"
        f"<strong class='summary-value'>{years:,}</strong>"
        "<span class='summary-detail'>Completed transitions</span>"
        "</article>"
        "<article class='summary-card'>"
        "<span class='summary-label'>Groupings observed</span>"
        f"<strong class='summary-value'>{unique_groupings} / 8</strong>"
        "<span class='summary-detail'>Valid unordered groupings</span>"
        "</article>"
        "<article class='summary-card'>"
        "<span class='summary-label'>Most common grouping</span>"
        f"<strong class='summary-value'>{'–'.join(map(str, most_common_grouping))}</strong>"
        f"<span class='summary-detail'>{most_common_count:,} years · {most_common_percent:.2f}%</span>"
        "</article>"
    )


def render_grouping_chart(grouping_counts, years):
    rows = []
    for grouping in sorted(VALID_LEVEL_GROUPINGS, reverse=True):
        count = grouping_counts.get(grouping, 0)
        percent = count / years * 100
        width = percent
        label = "–".join(map(str, grouping))
        rows.append(
            "<div class='bar-row'>"
            f"<span class='bar-label'>{label}</span>"
            "<div class='bar-track'>"
            f"<div class='bar-fill' style='width: {width:.4f}%'></div>"
            "</div>"
            f"<span class='bar-value'>{percent:.2f}%</span>"
            "</div>"
        )
    return "".join(rows)


def render_category_chart(level_counts, years):
    rows = []
    for name in CHEM_TYPES:
        counts = level_counts[name]
        segments = []
        for level, class_name in (
            (1, "level-one"),
            (2, "level-two"),
            (3, "level-three"),
        ):
            percent = counts[level] / years * 100
            segments.append(
                f"<div class='stacked-segment {class_name}' "
                f"style='width: {percent:.4f}%' title='Level {level}: {percent:.2f}%'></div>"
            )
        rows.append(
            "<div class='category-row'>"
            f"<span class='category-name'>{name}</span>"
            f"<div class='stacked-bar'>{''.join(segments)}</div>"
            "</div>"
        )
    return "".join(rows)


def render_recent_rows(recent_rows):
    rows = []
    for year, levels in recent_rows:
        cells = "".join(f"<td>{level}</td>" for level in levels)
        rows.append(f"<tr><td>{year:,}</td>{cells}</tr>")
    return "".join(rows)


def download_csv(filename, content):
    """Trigger a browser download using a Blob URL."""
    blob_options = ffi.to_js({"type": "text/csv;charset=utf-8"})
    blob = window.Blob.new([content], blob_options)
    file_url = window.URL.createObjectURL(blob)
    link = window.document.createElement("a")
    link.href = file_url
    link.download = filename
    link.click()
    # Revoke the URL after the browser has started the download.
    window.setTimeout(lambda: window.URL.revokeObjectURL(file_url), 1000)


def read_settings():
    try:
        years = int(element("years").value)
    except (TypeError, ValueError):
        raise ValueError("Enter a whole number of years to simulate.")

    if not 1 <= years <= MAX_YEARS:
        raise ValueError(f"Years must be between 1 and {MAX_YEARS:,}.")

    seed_text = element("seed").value.strip()
    if seed_text:
        try:
            seed = int(seed_text)
        except ValueError:
            raise ValueError("The random seed must be a whole number.")
    else:
        seed = None

    custom_levels = None
    if element("use-custom").checked:
        custom_levels = [
            int(element("level-competitive").value),
            int(element("level-spirited").value),
            int(element("level-disciplined").value),
            int(element("level-scholarly").value),
            int(element("level-crafty").value),
        ]
        if not check_if_valid(custom_levels):
            raise ValueError(
                "Your custom starting levels do not form a valid grouping. "
                "The sorted levels must match one of the eight allowed groupings."
            )

    return years, seed, custom_levels


@when("change", "#use-custom")
def toggle_custom_levels(event):
    element("custom-levels").hidden = not element("use-custom").checked


@when("click", "#run-button")
async def run_simulation(event):
    global LATEST_CSV

    hide_error()
    try:
        years, seed, custom_levels = read_settings()
    except ValueError as error:
        show_error(str(error))
        return

    run_button = element("run-button")
    download_button = element("download-button")
    progress_area = element("progress-area")
    progress_bar = element("progress-bar")
    progress_label = element("progress-label")
    progress_percent = element("progress-percent")

    run_button.disabled = True
    download_button.disabled = True
    progress_area.hidden = False
    progress_bar.value = 0
    progress_percent.innerText = "0%"
    set_engine_status("Simulation running…")

    try:
        rng = random.Random(seed)
        current_levels = create_initial_grouping(rng, custom_levels)
        initial_levels = list(current_levels)

        grouping_counts = Counter()
        level_counts = {
            name: Counter({1: 0, 2: 0, 3: 0})
            for name in CHEM_TYPES
        }
        recent_rows = []

        csv_buffer = io.StringIO()
        csv_writer = csv.writer(csv_buffer)
        csv_writer.writerow(["Year", *CHEM_TYPES])

        for year in range(1, years + 1):
            current_levels = generate_new_chemistry_levels(current_levels, rng)
            grouping_counts[tuple(sorted(current_levels, reverse=True))] += 1

            for name, level in zip(CHEM_TYPES, current_levels):
                level_counts[name][level] += 1

            csv_writer.writerow([year, *current_levels])
            recent_rows.append((year, list(current_levels)))
            if len(recent_rows) > 10:
                recent_rows.pop(0)

            if year % CHUNK_SIZE == 0 or year == years:
                percent = year / years * 100
                progress_bar.value = percent
                progress_percent.innerText = f"{percent:.0f}%"
                progress_label.innerText = f"Simulated {year:,} of {years:,} years"
                # Yield to the browser so the progress bar and page can repaint.
                await asyncio.sleep(0)

        LATEST_CSV = csv_buffer.getvalue()
        summary_html = render_summary(years, grouping_counts)
        profile_html = (
            "<div class='profile-card'>"
            "<h4>Starting chemistry</h4>"
            f"<div class='trait-grid'>{render_trait_cards(initial_levels)}</div>"
            "</div>"
            "<div class='profile-card'>"
            "<h4>Ending chemistry</h4>"
            f"<div class='trait-grid'>{render_trait_cards(current_levels)}</div>"
            "</div>"
        )

        element("summary-cards").innerHTML = summary_html
        element("profile-comparison").innerHTML = profile_html
        element("grouping-chart").innerHTML = render_grouping_chart(grouping_counts, years)
        element("category-chart").innerHTML = render_category_chart(level_counts, years)
        element("recent-rows").innerHTML = render_recent_rows(recent_rows)

        element("empty-state").hidden = True
        element("results-content").hidden = False
        download_button.disabled = False
        set_engine_status("Simulation complete.")
        progress_label.innerText = "Simulation complete"
        progress_percent.innerText = "100%"
        progress_bar.value = 100

    except Exception as error:
        show_error(f"The simulation could not be completed: {error}")
        set_engine_status("Simulation stopped.")
    finally:
        run_button.disabled = False


@when("click", "#download-button")
def download_results(event):
    if LATEST_CSV is None:
        show_error("Run a simulation before downloading results.")
        return
    download_csv("chemistry-simulation-results.csv", LATEST_CSV)


# Hide custom inputs unless the checkbox is selected.
element("custom-levels").hidden = True
set_engine_status("Python engine ready. Configure a run to begin.")
element("run-button").disabled = False
