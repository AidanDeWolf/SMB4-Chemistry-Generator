# Team Chemistry House-Rule Generator

A browser-based tool for generating team chemistry requirements for a
franchise house-rule playthrough.

Enter the team's current chemistry breakdown, set how sticky chemistry
should be, then generate either the next season's required breakdown
or a multi-season schedule.

The Python rules run client-side through
[PyScript](https://pyscript.net/).

GitHub Pages hosts the static website. No backend or database is required.

## Main Features

- Enter current levels for Competitive, Spirited, Disciplined,
  Scholarly, and Crafty.
- Generate the required chemistry breakdown for the next season.
- Generate a full schedule of up to 100 future seasons.
- Adjust chemistry stickiness with a 0–100% slider.
- Optionally enter a random seed to reproduce a generated result.
- Download the generated requirements as a CSV file.
- Keep simulation and result processing in the visitor's browser.

## How Stickiness Works

The slider modifies the original transition probabilities
in `simulation.py`.

- **0%:** Original transition probabilities are used without modification.
- **50%:** Each original probability of changing a level is cut in half.
- **100%:** Chemistry levels do not change.

For a level-2 category, the original 10% chance to move down
and 30% chance to move up are both scaled by the same factor.

This preserves the original 1:3 ratio between moving down
and moving up.

The five categories still roll independently.

If a complete set of five rolls is not one of the allowed
groupings, the whole set is rolled again, matching the
original program's rejection-sampling rule.

## Project Structure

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
