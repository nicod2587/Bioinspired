# Forest fire CA

COM3524 group project. A fire spreads across the 50 x 50 km map from the brief, run in CAPyLE (the CA tool from the week 5 lab). Our model is in `firemodel/`.

## Setup

```
conda env create -f environment_COM3524.yml
conda activate COM3524
```

The environment includes `noise`, which the density map needs.

## Running

```
python main.py
```

You can also use `run.bat` or `run.sh`. On Windows, use `py main.py` if `python` opens the Microsoft Store.

1. File > Open and pick `ca_descriptions/forest_fire.py`.
2. Change the settings panel at the top left if you want to (see below).
3. Click "Apply configuration & run CA", wait for the progress bar, then press Play.

The run stops when the fire reaches any town cell, and the last frame shows how many hours and steps it took. One step is 5 minutes and one cell is 500 m, so the grid is 100 x 100. The generations box starts at 2880 steps (10 days).

## Settings panel

The defaults come from `firemodel/settings.py`.

| Setting | What it does | Default |
|---|---|---|
| ignition | power plant (top left corner) or incinerator (top right corner) | power plant |
| wind speed | in m/s, 0 for no wind | 8 |
| wind from deg | where the wind blows from: 0 = north, 90 = east | 0 |
| density | patchy vegetation density from a noise map | on |
| stop at village | stop the run when the fire reaches the town | on |
| water drop | drop the water you painted | on |
| water start hour | hour the first water lands | 1 |
| water cells per hour | cells dropped each hour after that | 2 |
| forest extension | add the forest you painted | on |

Cell size and step length are only in `settings.py`, because we calibrated the fire speed to them.

## Painting water and forest

Tick "Custom" under Initial grid and click Edit. The editor opens on the map. Pick a state on the left, click cells to paint them, then click "Save and close".

- **Water (Q3):** state 13, light blue, up to 50 cells (12.5 km²). The planes drop them in the order you painted them, starting at the water start hour. A wet cell can't burn until it dries out: it stays wet for an hour, then damp for 23 hours, and dries quicker next to the fire. Water on a burning cell puts it out for good. Water painted on a lake is ignored.
- **Forest (Q4):** state 1, dark green, up to 100 cells (25 km²). New forest can only go on chaparral (not the town) and has to join onto the existing forest, so cells that don't join are dropped. If you paint more than 100, the ones nearest the old forest are kept.

Don't paint over the ignition cell (top left for the power plant, top right for the incinerator). The paint replaces the fire, so nothing burns. Also leave "Background state" alone, because changing it fills the whole grid with that state.

Water is cleared after each run, so paint it again before the next one. Painted forest stays until you paint over it with state 0 or untick forest extension.

## Client questions

- **Q1:** keep wind from deg at 0 (north) and run once from each ignition.
- **Q2:** pick the incinerator and change wind from deg.
- **Q3:** pick the incinerator and paint water.
- **Q4:** paint forest and try both ignitions.

The fire is random, so one run can be lucky. The results in our slides are averages of 10 runs.

## The model

Every step, each burning neighbour gets its own chance to light a cell:

```
p = p_burn x heat x wind
```

- **p_burn** = P0 x vegetation x density, based on Freire & DaCamara (2019). P0 is 0.04. The vegetation factor is 1 for chaparral, 0.25 for dense forest, 25 for canyon scrub (so p_burn is 1, or 0.5 to 1 with density on) and 0 for lakes. Density is a noise map between 0.5 and 1.5 with a mean of about 1, or 1 everywhere when it's off.
- **heat** depends on the neighbour's burn stage: catching 0.3 (first step), flaming 1 (the next hour), then smouldering 0.05, and embers 0.01 once half the fuel has gone.
- **wind** = exp(V(c1 + c2(cos θ - 1))) from Alexandridis et al. (2008), where V is the wind speed and θ is the angle between the wind and the direction the fire is spreading. We use c1 = 0.15 and c2 = 0.2, because the paper's 0.045 and 0.131 barely changed anything on our grid.

A cell burns for 3 days in chaparral, 10 days in dense forest and 10 hours in canyon scrub (times the density), then goes grey.

## Code

`ca_descriptions/forest_fire.py` is the CAPyLE description, with the setup, the transition function and main. It uses the modules in `firemodel/`:

- `settings.py`: defaults for the settings panel, cell size and step length
- `terrain_map.py`: the map
- `burn.py`: p_burn and burn times
- `heat.py`: burn stages and their heat
- `spread.py`: the spread rule above
- `wind.py`: the wind factor
- `density.py`: the density noise map
- `water.py`: the water drop
- `forest.py`: the forest extension
- `states.py`: states and colours
- `label.py`: writes the time on the last frame

We changed these CAPyLE files:

- `capyle/guicomponents/settingsui.py` (new), `configframe.py` and `__init__.py`: the settings panel
- `capyle/guicomponents/initialgridwindow.py`: remembers the order you paint cells in, for the water drop
- `capyle/display.py` and `capyle/guicomponents/statecolorsui.py`: layout changes so the run button fits on a laptop screen
