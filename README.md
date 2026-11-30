# Forest fire CA

COM3524 group project. Forest fire model for the 50 x 50 km map in the brief, built on CAPyLE (the CA tool from the week 5 lab).

## Setup

```
conda env create -f environment_COM3524.yml
conda activate COM3524
```

The env includes `noise`, the density map needs it.

## Running

```
python main.py
```

or `run.bat` / `run.sh`. On Windows use `py main.py` if `python` opens the Microsoft Store.

1. File > Open, pick `ca_descriptions/forest_fire.py`.
2. Change the settings panel (top left) if you want.
3. Click "Apply configuration & run CA", wait for the progress bar, then Play.

The run stops when the fire reaches the town and the last frame shows the time in hours and steps. 1 step = 5 min and 1 cell = 500 m, so the grid is 100 x 100. Generations starts at 2880 (10 days).

## Settings panel

Defaults are in `firemodel/settings.py`.

| Setting | What it does | Default |
|---|---|---|
| ignition | power plant (top left) or incinerator (top right) | power plant |
| wind speed | m/s, 0 = no wind | 8 |
| wind from deg | direction it blows from, 0 = N, 90 = E | 0 |
| density | patchy vegetation density from a noise map | on |
| stop at village | stop when the fire reaches the town | on |
| water drop | drop the water you painted | on |
| water start hour | hour the first water lands | 1 |
| water cells per hour | cells dropped each hour after that | 2 |
| forest extension | add the forest you painted | on |

Cell size and step length are only in `settings.py`. The fire speed is calibrated to them.

## Painting water and forest

Tick "Custom" under Initial grid and click Edit. Pick a state on the left, click cells to paint, then "Save and close".

- Water (Q3) - state 13 (light blue), up to 50 cells = 12.5 km2. Planes drop them in the order you painted them, from the water start hour. Water on a lake is ignored.
- Forest (Q4) - state 1 (dark green), up to 100 cells = 25 km2. Only goes on chaparral (not the town) and has to join onto the existing forest, cells that don't join get dropped. Paint more than 100 and the ones nearest the old forest are kept.

Don't paint over the ignition cell (top left for the power plant, top right for the incinerator), the paint replaces the fire and nothing burns. Leave "Background state" alone too, it fills the whole grid.

Water is cleared after each run, paint it again for the next one. Painted forest stays until you paint it back to state 0 or untick forest extension.

## Client questions

- Q1 - wind from deg 0 (north), one run from each ignition
- Q2 - incinerator, change wind from deg
- Q3 - incinerator, paint water
- Q4 - paint forest, try both ignitions

The fire is random and one run can be lucky. The numbers in our slides are averages over 10 runs.
