"""Aerial water drop (Q3). 12.5 km2 of water = 50 cells at 0.5 km.

The cells painted in the editor are dropped in the order they were painted,
WATER_CELLS_PER_HOUR an hour from WATER_START_HOUR. Water on an unburnt cell
stops it burning, wet (blue) for an hour then damp (darker) until it dries.
It dries faster next to the fire. Water on a burning cell puts it out for good.
"""

import numpy as np

from . import terrain_map, states, heat
from .settings import MINUTES_PER_STEP, CELL_KM, WATER_START_HOUR, WATER_CELLS_PER_HOUR

MAX_CELLS = int(round(12.5 / CELL_KM ** 2))    # 50
HOUR = 60 // MINUTES_PER_STEP
WET_HOURS = 1
DAMP_HOURS = 23

# extra water lost per step for each unit of heat from a burning neighbour
FIRE_DRYING = 2


def add_to_cells(cells, plan, terrain):
    # plan = cells in the order they get dropped
    cells['water_plan'] = plan
    cells['unburnt_as'] = terrain_map.draw_states(terrain)
    cells['water_left'] = np.zeros(terrain.shape)
    cells['step'] = 0
    return cells


def update(grid, neighbourcounts, cells):
    # called once per step from the transition function
    if 'water_plan' not in cells:
        return grid
    cells['step'] += 1
    since = cells['step'] - WATER_START_HOUR * HOUR
    # the next few cells of the plan at the start of every hour
    if since >= 0 and since % HOUR == 0:
        done = since // HOUR * WATER_CELLS_PER_HOUR
        dropped = np.zeros(grid.shape, dtype=bool)
        for cell in cells['water_plan'][done:done + WATER_CELLS_PER_HOUR]:
            dropped[cell] = True
        # water on a burning cell puts it out, on an unburnt, wet or damp cell it soaks it
        put_out = dropped & states.is_burning(grid)
        damp = np.isin(grid, states.DAMP_STATE_OF_DRAW)
        soaked = dropped & (states.is_unburnt(grid) | (grid == states.WET) | damp)
        grid[put_out] = states.EXTINGUISHED
        grid[soaked] = states.WET
        cells['water_left'][soaked] = (WET_HOURS + DAMP_HOURS) * HOUR
    # wet and damp cells dry out, faster next to the fire
    left = cells['water_left']
    drying = left > 0
    loss = 1 + FIRE_DRYING * heat.neighbour_heat(neighbourcounts)
    left[drying] -= loss[drying]
    # wet -> damp once the first hour of water is used up
    to_damp = drying & (grid == states.WET) & (left <= DAMP_HOURS * HOUR)
    grid[to_damp] = states.DAMP_STATE_OF_DRAW[cells['unburnt_as'][to_damp]]
    # water all gone, back to the normal unburnt state
    dry = drying & (left <= 0)
    grid[dry] = cells['unburnt_as'][dry]
    return grid
