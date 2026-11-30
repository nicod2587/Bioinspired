"""Burn stages and their heat. Mostly the flaming stage spreads the fire"""

import numpy as np

from . import states
from .settings import MINUTES_PER_STEP


# catching 1 step, flaming 1h, smouldering, embers after half the fuel
CATCH_STEPS = 1
FLAME_STEPS = 60 // MINUTES_PER_STEP
EMBERS_AT = 0.5

# heat of each stage, multiplies p_burn. our own guesses for now
CATCHING_HEAT = 0.3
FLAMING_HEAT = 1
SMOULDERING_HEAT = 0.05
EMBERS_HEAT = 0.01


def heat_of(state_grid):
    # unburnt cells give no heat
    heat = np.zeros(state_grid.shape)
    heat[state_grid == states.CATCHING] = CATCHING_HEAT
    heat[state_grid == states.FLAMING] = FLAMING_HEAT
    heat[state_grid == states.SMOULDERING] = SMOULDERING_HEAT
    heat[state_grid == states.EMBERS] = EMBERS_HEAT
    return heat


def neighbour_heat(neighbourcounts):
    # total heat of the 8 neighbours
    return (CATCHING_HEAT * neighbourcounts[states.CATCHING]
            + FLAMING_HEAT * neighbourcounts[states.FLAMING]
            + SMOULDERING_HEAT * neighbourcounts[states.SMOULDERING]
            + EMBERS_HEAT * neighbourcounts[states.EMBERS])


def update(grid, burning, fuel, fuel_start):
    # moves burning cells to the next stage based on how long they've burnt
    steps_burnt = fuel_start - fuel
    used = steps_burnt / np.maximum(fuel_start, 1)
    flame_over = steps_burnt >= CATCH_STEPS + FLAME_STEPS
    grid[burning & (steps_burnt >= CATCH_STEPS)] = states.FLAMING
    grid[burning & flame_over] = states.SMOULDERING
    grid[burning & flame_over & (used >= EMBERS_AT)] = states.EMBERS
