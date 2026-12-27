"""One fixed collection for the benchmark and for interactive replay."""

from random import Random

from src.environment.grid import Grid
from src.environment.scenario_manager import ScenarioManager


FIXED = {
    "01_open": "open", "02_hidden": "hidden", "03_wall": "wall",
    "04_zigzag": "zigzag", "10_sealed": "sealed",
}

# Side length, obstacle probability, seed. Preserve the original benchmark.
RANDOM_MAPS = {
    "05_random": (12, 0.10, 42),
    "06_random": (15, 0.15, 71),
    "07_random": (15, 0.20, 101),
    "08_random": (20, 0.20, 123),
    "09_random": (20, 0.25, 2026),
}
MAP_IDS = tuple(sorted((*FIXED, *RANDOM_MAPS)))


def load_map(map_id):
    """Return a fresh (seed, grid) pair without sharing mutable cells."""
    if map_id in FIXED:
        return None, ScenarioManager.create(FIXED[map_id])
    if map_id not in RANDOM_MAPS:
        raise ValueError(f"Unknown benchmark map: {map_id}")
    size, density, seed = RANDOM_MAPS[map_id]
    grid = Grid(size, size)
    rng = Random(seed)
    for r in range(size):
        for c in range(size):
            if (r, c) not in (grid.start, grid.goal) and rng.random() < density:
                grid.set_obstacle((r, c))
    return seed, grid


def scenarios():
    for map_id in MAP_IDS:
        seed, grid = load_map(map_id)
        yield map_id, seed, grid
