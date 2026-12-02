# Team Chemistry Simulator

A browser-based version of the team chemistry simulation. The simulation engine remains Python and runs client-side through [PyScript](https://pyscript.net/). GitHub Pages hosts the static website; no server or database is required.

## Features

- Simulates the five chemistry types: Competitive, Spirited, Disciplined, Scholarly, and Crafty.
- Preserves the transition probabilities and valid groupings from the original Python model.
- Supports a randomly selected valid starting grouping or custom starting levels.
- Supports an optional random seed for reproducible runs.
- Displays grouping frequencies, level distributions, starting/ending states, and the last 10 simulated years.
- Exports every simulated year to CSV.
- Runs in each visitor's browser. Simulation data is not sent to a server.

## Files

```text
chemistry-simulator/
├── index.html
├── styles.css
├── main.py
├── simulation.py
├── pyscript.json
├── README.md
├── .gitignore
└── tests/
    └── test_simulation.py
```

## Run locally

You need Python 3 installed. Open a terminal in this project's root folder and run:

**Windows:**

```powershell
py -m http.server 8000
```

**macOS / Linux:**

```bash
python3 -m http.server 8000
```

Then open <http://localhost:8000> in your browser. Keep the terminal running while you use the site. Do not open `index.html` by double-clicking it; the page should be served over HTTP so PyScript can load the Python files.

The first load requires an internet connection because PyScript is loaded from its CDN.

## Deploy to GitHub Pages

1. Create a new repository on GitHub. A name such as `team-chemistry-simulator` works well. Set it to **Public** if you want anyone to be able to view it.
2. Download or clone the repository to your computer.
3. Copy the contents of this project folder into the repository's top-level folder. `index.html` must be at the top level, not inside another nested project folder.
4. Commit and push the files to the repository's `main` branch.
5. On GitHub, open the repository and select **Settings**.
6. In the left sidebar, select **Pages**.
7. Under **Build and deployment**, set **Source** to **Deploy from a branch**.
8. Set the branch to **main** and the folder to **/(root)**, then click **Save**.
9. Wait for the Pages deployment to finish. GitHub will show the published website address in the Pages settings. It will usually look like `https://YOUR-USERNAME.github.io/REPOSITORY-NAME/`.
10. Open that address and test a small run before trying a larger simulation.

Every time you push a new commit to the selected branch, GitHub Pages will publish the updated files.

## Run the tests

The simulation engine is separate from the browser interface, so its core rules can be tested with regular Python. From the project root, run:

```powershell
py -m unittest discover -s tests
```

On macOS or Linux, use `python3` instead of `py`.

## Simulation limits and behavior

- The website currently allows 1 to 500,000 simulated years per run. This is a practical browser limit, not a mathematical limit of the model. The original desktop script can run larger simulations; browser execution has more constrained memory and responsiveness.
- The yearly CSV stores the five category levels after each transition. Its first column is the simulated year number.
- The grouping-frequency chart sorts the five levels from highest to lowest, so it combines category-order permutations into the same grouping, matching the original `overallStates` counter.
- The Python engine retries a generated year until it reaches a valid grouping. The retry loop replaces the original recursive retry, but uses the same probability rules and acceptance behavior.

## PyScript version

The page pins PyScript to version `2026.7.3` rather than using an unpinned `latest` URL. PyScript's project currently describes itself as being in maintenance mode; the pinned version avoids silently changing the runtime version underneath this starter project. Review the [official PyScript documentation](https://docs.pyscript.net/) before making future runtime upgrades.
