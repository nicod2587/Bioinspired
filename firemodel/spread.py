"""Each neighbour has a p_burn * heat * wind chance of lighting the cell."""

import numpy as np

from . import heat, states, wind

# bearing of each neighbour, in capyle's neighbourstates order NW N NE W E SW S SE
BEARINGS = [315, 0, 45, 270, 90, 225, 180, 135]


def catches_fire(grid, neighbourstates, p_burn):
    chance_not_lit = np.ones(grid.shape)
    for neighbour, bearing in zip(neighbourstates, BEARINGS):
        p = np.clip(p_burn * heat.heat_of(neighbour) * wind.spread_chance(bearing), 0, 1)
        chance_not_lit *= 1 - p
    # chance_not_lit is the chance that none of the 8 neighbours light it.
    # one random number per cell: if it's above that, at least one did
    lit = np.random.random(grid.shape) > chance_not_lit
    return states.is_unburnt(grid) & lit
